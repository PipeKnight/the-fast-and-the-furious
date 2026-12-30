"""Translate the game program and build the runner. Everything made here stays out of Git."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the portable Python does not add it
import backend

ROOT = Path(__file__).resolve().parents[1]
EXE = ".exe" if os.name == "nt" else ""
# Never without -ffp-contract=off: with it, every level gives the same results bit for bit.
FLAGS = {"avx2": "-mavx2 -ffp-contract=off", "sse4.1": "-msse4.1 -ffp-contract=off", "sse2": "-ffp-contract=off"}


def run(*command):
    subprocess.run([str(c) for c in command], check=True)


def best_simd(compiler):
    """What the compiler reports for this computer; sse2 also stands for other processors."""
    macros = subprocess.run([compiler, "-march=native", "-dM", "-E", "-x", "c++", os.devnull],
                            stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout
    return next((name for name, macro in (("avx2", "__AVX2__"), ("sse4.1", "__SSE4_1__"))
                 if re.search(rf"^#define {macro} 1$", macros, re.M)), "sse2")


def sync(source, target):
    """Make target equal to source, rewriting only files whose contents differ, so that Ninja rebuilds exactly those."""
    wanted = {f.relative_to(source) for f in source.rglob("*") if f.is_file()}
    for name in wanted:
        old = target / name
        if not old.is_file() or old.read_bytes() != (source / name).read_bytes():
            old.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(source / name, old)  # new modification time
    for old in [f for f in target.rglob("*") if f.is_file()]:
        if old.relative_to(target) not in wanted:
            old.unlink()


def forget_old_places(build, source):
    """Go on with a build folder only if it was made from the same sources by the CMake that runs now, because its files name both. The CMake can be another
    one: with square brackets in the path every start of the Windows program runs a copy of its own, and a package manager moves CMake with every version.
    Finished objects stay where that is possible. (From my Rumble Racing port, 559d0dd; the idea is from my WRC 3 port.)"""
    cache, ninja = build / "CMakeCache.txt", build / "build.ninja"
    said = cache.read_text(encoding="utf-8", errors="replace") if cache.is_file() else ""
    if said and f"CMAKE_HOME_DIRECTORY:INTERNAL={source.as_posix()}\n" not in said:
        shutil.rmtree(build)  # made from other sources: CMake refuses to go on with it
        return
    used, now = re.search(r"^CMAKE_COMMAND:INTERNAL=(.+)$", said, re.M), shutil.which("cmake")
    try:
        same = not used or not now or os.path.samefile(used[1], now)
    except OSError:
        same = False  # it is gone
    if not same:  # also if it is still there: the copy of a start that was closed by force may lack files by now
        ninja.unlink(missing_ok=True)
    if said and not ninja.is_file():
        cache.unlink()  # also left by a failed compiler check


def translate(tool, elf, output):
    fresh = output.with_name(output.name + ".new")
    shutil.rmtree(fresh, ignore_errors=True)
    report = subprocess.run([tool, elf, "--out", fresh, "--stats"], text=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (output.parent / "translation.txt").write_text(report.stdout)
    print(report.stdout[-1500:], flush=True)
    report.check_returncode()
    stops = sum(p.read_bytes().count(b"stop(") for p in fresh.glob("unit_*.cpp"))
    print(f"units {len(list(fresh.glob('unit_*.cpp')))}, unsupported-instruction stops {stops}")
    if not re.search(r"rejected seeds 0\b", report.stdout):
        print("WARNING: some entry seeds were rejected")
    sync(fresh, output)
    shutil.rmtree(fresh)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disc", type=Path, help="disc image; without it the game folder below --work must be prepared")
    parser.add_argument("--simd", "--cpu", choices=("auto", *FLAGS), default="auto",
                        help="vector instructions; auto takes the best this computer has (sse2 also stands for other processors)")
    parser.add_argument("--build", default="build", help="build folder below --work")
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--downloads", type=Path, default=ROOT / "local/downloads")
    parser.add_argument("--cxx", default=os.environ.get("CXX") or shutil.which("clang++-18") or "clang++")
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    work = args.work.resolve()
    game = work / "game"
    if args.disc:
        run(sys.executable, "-X", "utf8", "-B", ROOT / "tools/disc.py", args.disc, "--extract", game)
    program = json.loads((game / "disc.json").read_text())["program"]
    simd = best_simd(args.cxx) if args.simd == "auto" else args.simd
    print(f"Vector instructions: {simd}", flush=True)
    prepared = work / ("src-" + backend.revision()[:12])
    backend.prepare(prepared, args.downloads.resolve())
    source, build, generated = work / "src", work / args.build, work / "generated"
    sync(prepared, source)
    cache = build / "CMakeCache.txt"
    forget_old_places(build, source)
    configure = ["cmake", "-S", source, "-B", build, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_CXX_COMPILER={args.cxx}",
                 f"-DCMAKE_CXX_FLAGS={FLAGS[simd]}", "-DCMAKE_REQUIRE_FIND_PACKAGE_SDL2=ON"]
    make = ["cmake", "--build", build, "-j", args.jobs, "--target"]
    if not cache.exists():
        run(*configure, "-DPS2_GENERATED=")
    run(*make, "eerecomp")
    translate(build / ("eerecomp" + EXE), game / program, generated)
    run(*configure, f"-DPS2_GENERATED={generated}")
    run(*make, "ps2run")
    if os.name == "nt":  # the program starts from any folder
        for dll in (Path(shutil.which(args.cxx)).parent / "libwinpthread-1.dll", source / "third_party/sdl2/bin/SDL2.dll",
                    *sorted((source / "third_party/dxc").glob("*.dll"))):
            shutil.copyfile(dll, build / dll.name)
    runner = build / ("ps2run" + EXE)
    print(f"{runner}: SHA-256 {hashlib.sha256(runner.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"Stopped: {Path(error.cmd[0]).name} ended with code {error.returncode}")
