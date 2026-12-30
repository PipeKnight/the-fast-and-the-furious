"""Windows: set up again from a folder whose name has square brackets, with the finished EXE, its own tool installer and the real tools.

An installation lies beside the program in "New place [2]", and tools/tidy.py has deleted from it what only a setup needs. The EXE has to notice that the
game needs a new build, bring the tools back, and start the build so that CMake works. The build is that of the packaged runtime with a made-up program
(tools/check_package.py), since there is no disc here. A small program in the place of python.exe hands it over to the real Python.

CMake finds no compiler if its own folder has "[" in its path. A project without a language does not notice that, and neither does one that is only configured
from another CMake, so this test takes the way of a player. From my Racing Battle port. TOOLS is used up: the folder moves into the installation."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import tidy  # noqa: E402
from package import made_up_disc  # noqa: E402

CSC = Path(os.environ.get("SystemRoot", "C:/Windows")) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
STAND_IN = r"""using System; using System.Diagnostics; using System.IO;
class StandIn {
    static int Main(string[] args) {
        if (args.Length > 0 && args[args.Length - 1] == "--version")  /* the installer asks with -I before it */ { Console.WriteLine("Python, a stand-in"); return 0; }
        bool tidied = Environment.GetEnvironmentVariable("FAST_FURIOUS_TOOLS") == "tidied";
        File.AppendAllText(Environment.GetEnvironmentVariable("TEST_CALLS"), (tidied ? "tidied" : "all") + "|" + Environment.GetEnvironmentVariable("PATH").Split(';')[0] + "\n");
        if (tidied) return 8;  // NEED_TOOLS in tools/desktop.py
        using (var run = Process.Start(new ProcessStartInfo(Environment.GetEnvironmentVariable("TEST_PYTHON"), Environment.GetEnvironmentVariable("TEST_ARGUMENTS")) {UseShellExecute = false})) {
            run.WaitForExit();
            return run.ExitCode;
        }
    }
}"""


def check(what, right, seen=""):
    print(("ok      " if right else "WRONG   ") + what + ("" if right else f": {seen}"), flush=True)
    if not right:
        sys.exit(1)


def broken_off(program, disc, home, support):
    """Every start runs a copy of CMake that is gone at its end. A build that was broken off has to go on all the same, and to keep what it has compiled.
    From my Rumble Racing port."""
    work, seen, half = home / "broken off", {}, None
    build = work / "build"
    for name, objects, expected in (("a build is broken off", 2, 77), ("it goes on after its CMake is gone", 5, 77), ("it goes on with its CMake only half there", 0, 0)):
        command = subprocess.list2cmdline(["-X", "utf8", "-B", str(ROOT / "tests/broken_off.py"), str(support), str(work), str(objects)])
        code = subprocess.run([program, "--prepare", "--disc", disc], stdin=subprocess.DEVNULL, timeout=1200,
                              env=dict(os.environ, TEST_CALLS=str(home / "calls.txt"), TEST_PYTHON=str(home / "python/python.exe"), TEST_ARGUMENTS=command)).returncode
        check(name, code == expected, f"exit {code}")
        kept = [file for file, when in seen.items() if file.is_file() and file.stat().st_mtime_ns == when]
        check(f"finished objects stay, {len(kept)} of {len(seen)}", len(kept) == len(seen))
        used = Path(re.search(r"^CMAKE_COMMAND:INTERNAL=(.+)$", (build / "CMakeCache.txt").read_text(encoding="utf-8"), re.M)[1])
        check("its CMake was a copy that is gone now", "[" not in str(used) and not used.exists(), used)
        log = (build / ".ninja_log").read_text(encoding="utf-8").splitlines()[1:]  # only what Ninja has finished
        seen = {file: file.stat().st_mtime_ns for file in (build / line.split("\t")[3] for line in log) if file.suffix == ".obj" and file.is_file()}
        if objects == 5:  # as after a start that was closed by force, when something has cleared up the temporary files since
            used.parent.mkdir(parents=True)
            shutil.copyfile(home / "FastFuriousRecomp/cache/portable/cmake/bin/cmake.exe", used)
            half = used.parents[2]
    shutil.rmtree(half)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("program", type=Path, help="the finished EXE")
    p.add_argument("tools", type=Path, help="the build tools as its installer left them")
    p.add_argument("support", type=Path, help="the unpacked support files of the EXE")
    p.add_argument("place", type=Path, help="a folder on the same drive as TOOLS for the test's own folder")
    args = p.parse_args()
    home = args.place.resolve() / "New place [2]"
    home.mkdir()
    data = home / "FastFuriousRecomp"
    portable, downloads, support = data / "cache/portable", data / "cache/setup/downloads", data / "cache/support"
    portable.parent.mkdir(parents=True)
    args.tools.resolve().rename(portable)
    program = Path(shutil.copy(args.program, home))
    shutil.copytree(args.support, support)
    shutil.copytree(args.support.parent / "downloads", downloads)  # those of tools/check_package.py, which ran before
    tidy.tools(portable, downloads)
    left = [n for n in ("cmake", "ninja", "llvm-mingw/bin/clangd.exe", "llvm-mingw/i686-w64-mingw32") if (portable / n).exists()]
    check("the clean-up knows the real tools and downloads", not left and not downloads.exists() and (portable / "tidied.txt").is_file(), (left, downloads.exists()))
    shutil.copytree(portable / "python", home / "python")
    (home / "StandIn.cs").write_text(STAND_IN)
    subprocess.run([CSC, "/nologo", f"/out:{portable / 'python/python.exe'}", home / "StandIn.cs"], check=True)
    disc, calls = home / "made up.iso", home / "calls.txt"
    made_up_disc(disc)
    arguments = subprocess.list2cmdline(["-X", "utf8", "-B", str(ROOT / "tools/check_package.py"), str(support)])
    code = subprocess.run([program, "--prepare", "--disc", disc], stdin=subprocess.DEVNULL, timeout=1500,
                          env=dict(os.environ, TEST_CALLS=str(calls), TEST_PYTHON=str(home / "python/python.exe"), TEST_ARGUMENTS=arguments)).returncode
    seen = [line.split("|") for line in calls.read_text(encoding="utf-8-sig").splitlines()] if calls.is_file() else []
    print(f"exit {code}, {seen}", flush=True)
    check("the EXE looks after the tools for playing first, then brings all of them back", [s[0] for s in seen] == ["tidied", "all"], seen)
    check("CMake runs from a folder without brackets", "[" not in seen[1][1], seen[1][1])
    check("the game's own CMake project builds from the folder with brackets, and the program runs", code == 0, code)
    check("the tools are back", all((portable / n).is_file() for n in ("cmake/bin/cmake.exe", "ninja/ninja.exe")) and not (portable / "tidied.txt").exists())
    check("no temporary files are left", not (data / "cache/temp").exists() or not os.listdir(data / "cache/temp"))
    broken_off(program, disc, home, support)


if __name__ == "__main__":
    main()
