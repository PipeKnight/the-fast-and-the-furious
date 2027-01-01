"""Checks of the disc reader and the player's options with made-up images. No game data."""
import argparse
import ast
import contextlib
import io
import json
import os
import re
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import desktop
import disc
import tidy
import vectors
from package import made_up_disc


class Discs(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="images [test] ")
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "image.iso"

    def refused(self, message):
        iso = disc.Iso(self.path)
        self.addCleanup(iso.file.close)
        with self.assertRaisesRegex(ValueError, message):
            disc.identify(iso)

    def test_other_games_and_changed_programs_are_refused(self):
        made_up_disc(self.path, b"SLES_000.01")
        self.refused("found SLES_000.01")
        made_up_disc(self.path)
        self.refused("not a little-endian MIPS")

    def test_damaged_images_are_refused(self):
        made_up_disc(self.path)
        self.path.write_bytes(self.path.read_bytes()[:-2048])
        self.refused("incomplete")
        self.path.write_bytes(bytes(20 * 2048))
        with self.assertRaisesRegex(ValueError, "not a plain .iso disc image"):
            disc.Iso(self.path)


@contextlib.contextmanager
def unusable_input():
    """Windows: the standard input is a number that cannot be copied, as a launcher without a console can leave it. Error 50 if this process
    has a handle of a kind that Windows refuses to copy, otherwise error 6 with a number that belongs to nothing."""
    import _winapi
    import ctypes
    from ctypes import wintypes
    kernel, me, name = ctypes.WinDLL("kernel32"), _winapi.GetCurrentProcess(), wintypes.DWORD(-10)
    kernel.SetStdHandle.argtypes = [wintypes.DWORD, wintypes.HANDLE]
    kernel.GetStdHandle.argtypes = [wintypes.DWORD]
    kernel.GetStdHandle.restype = wintypes.HANDLE

    def refusal(handle):
        try:
            _winapi.CloseHandle(_winapi.DuplicateHandle(me, handle, me, 0, True, _winapi.DUPLICATE_SAME_ACCESS))
        except OSError as error:
            return error.winerror
    handle = next((h for h in range(4, 4000, 4) if refusal(h) == 50), 0x7FFFFFF0)
    before = kernel.GetStdHandle(name)
    kernel.SetStdHandle(name, handle)
    try:
        yield refusal(handle)
    finally:
        kernel.SetStdHandle(name, before)


class Input(unittest.TestCase):
    @unittest.skipUnless(os.name == "nt", "only Windows copies the input for a new program")
    def test_an_unusable_input_stops_neither_the_setup_nor_the_game(self):
        import build
        import together
        with tempfile.TemporaryDirectory() as temp:
            slot = Path(temp)
            (slot / "game").mkdir()
            (slot / "game/TEST.ELF").write_bytes(b"made up")
            args = argparse.Namespace(data_dir=slot / "data", api="auto", controls="classic", size=None, presentation="standard", vsync=None,
                                      scale=None, fullscreen=False, no_card=True, frames=None)
            game = [sys.executable, "-I", "-c", "print('the game runs')"]

            def play():
                with unittest.mock.patch.object(desktop, "runner_command", return_value=game):
                    desktop.play(args, slot, {"program": "TEST.ELF"}, "disc.iso", sys.executable)
                self.assertIn("the game runs", next((args.data_dir / "logs").iterdir()).read_text())

            def part():
                with (slot / "part.log").open("wb") as log:
                    together.run(game, stdout=log)
            for name, start in (("version of the compiler", lambda: desktop.slot_for(slot, b"made up")), ("start of the game", play),
                                ("part of the setup", part), ("choice of the processor", lambda: build.best_simd(sys.executable))):
                with self.subTest(name), unittest.mock.patch.dict(os.environ, CXX=sys.executable), contextlib.redirect_stdout(io.StringIO()):
                    with unusable_input() as code:
                        self.assertIn(code, (6, 50))
                        start()

    def test_every_start_with_its_output_elsewhere_names_its_input(self):
        import package
        for name in package.TOOLS:
            if not name.endswith(".py"):
                continue
            for call in ast.walk(ast.parse((ROOT / name).read_text(encoding="utf-8"))):
                if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and getattr(call.func.value, "id", "") == "subprocess":
                    options = {option.arg for option in call.keywords}
                    if call.func.attr == "check_output" or options & {"stdout", "stderr", "capture_output"}:
                        self.assertTrue(options & {"stdin", "input"}, f"{name}, line {call.lineno}")


class Player(unittest.TestCase):
    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_every_choice_of_the_start_window_is_an_option(self):
        import shlex
        lists = re.findall(r"new StartWindow\.Setting\((.*?)\)[,)]", (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"), re.S)
        self.assertEqual(len(lists), 5)
        for setting in lists:
            choices = [(c + "|").split("|")[:2] for c in re.findall(r'"([^"]*)"', setting)[2:]]
            self.assertEqual([options for _, options in choices].count(""), 1, setting)
            self.assertEqual(choices[0][1], "", "the first choice is the one of a new player")
            for name, options in choices:
                with unittest.mock.patch.object(sys, "argv", ["desktop.py", "--inspect-disc", "--disc", "nothing.iso", *shlex.split(options)]), contextlib.redirect_stderr(io.StringIO()) as said:
                    try:  # a wrong option ends with 2, a missing image does not
                        code = desktop.main()
                    except SystemExit as end:
                        code = end.code
                    except OSError:
                        code = 1
                self.assertNotEqual(code, 2, f"{name}: {said.getvalue()}")

    def test_icons_are_whole_and_alike(self):
        import icons
        png, ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("png", "ico", "icns"))
        self.assertEqual(icons.check(png, ico, icns)["png"], [512])
        self.assertIn("MIT", (ROOT / "packaging/ICON.md").read_text(encoding="utf-8"))
        other = icns.replace(icons.read_icns(icns)[0][1], icons.read_icns(icns)[0][1][:-1] + b"\0")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08"), other):
            with self.assertRaises(ValueError):
                icons.check(png, ico, damaged)

        def plain(size):  # a grey picture instead of the real one
            chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
            return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) +
                    chunk(b"IDAT", zlib.compress((b"\0" + b"\x80" * 3 * size) * size)) + chunk(b"IEND", b""))
        with self.assertRaisesRegex(ValueError, "another picture"):
            icons.check(plain(512), ico, icns)

    def test_support_files_are_found_before_a_large_icon(self):
        import launcher_zip
        inner, outer = io.BytesIO(), io.BytesIO()
        with zipfile.ZipFile(inner, "w") as archive:
            archive.writestr("CMakeLists.txt", "inner")
        with zipfile.ZipFile(outer, "w") as archive:
            archive.writestr("VERSION", "1")
            archive.writestr("runtime.zip", inner.getvalue())
        with tempfile.TemporaryDirectory() as temp:
            program = Path(temp) / "program.exe"
            program.write_bytes(b"MZ" + bytes(5000) + outer.getvalue() + (ROOT / "packaging/icon.ico").read_bytes() + bytes(500))
            with launcher_zip.open_zip(program) as archive:
                self.assertEqual(archive.namelist(), ["VERSION", "runtime.zip"])
                self.assertEqual(archive.read("runtime.zip"), inner.getvalue())

    def test_packaged_scripts_start_with_the_portable_python(self):
        """The Python that Windows players get does not look for modules beside a script; -I does the same here.
        --help must work without other programs and change nothing."""
        import package
        for name in ("tools/icons.py", *(n for n in package.TOOLS if n.endswith(".py"))):
            with self.subTest(name):
                result = subprocess.run([sys.executable, "-I", "-B", ROOT / name, "--help"], capture_output=True, text=True, env=dict(os.environ, PATH=""))
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_version_stands_in_one_place(self):
        import package
        for name in ("Launcher.cs", "appdata.xml"):
            source, result = (ROOT / "packaging" / name).read_text(encoding="utf-8"), package.stamped(name).decode()
            self.assertTrue("@NUMBER@" in source and package.NEXT not in source, f"{name} has a version of its own")
            self.assertFalse(re.findall("@[A-Z]+@", result), name)
        self.assertTrue((ROOT / f"docs/RELEASE-{package.NEXT}.md").is_file())

        def version(wanted):
            code = "import sys; sys.path.insert(0, 'tools'); import package; print(package.VERSION)"
            return subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=dict(os.environ, RELEASE_VERSION=wanted), capture_output=True, text=True)
        self.assertEqual(version("").stdout.strip(), package.NEXT + "-dev")
        self.assertEqual(version(package.NEXT).stdout.strip(), package.NEXT)
        self.assertNotEqual(version("9.9.9").returncode, 0)


class Package(unittest.TestCase):
    def test_a_clean_up_deletes_what_an_earlier_one_left(self):
        with tempfile.TemporaryDirectory() as temp:
            slot = Path(temp) / "slot"
            (slot / "tmplz5xp7ww").mkdir(parents=True)  # of a clean-up that was ended by force
            (slot / "tmplz5xp7ww/misses.txt").write_text("")
            args = argparse.Namespace(data_dir=Path(temp), setup_dir=Path(temp) / "setup")
            with unittest.mock.patch.object(desktop.tidy, "build_files", return_value=True), contextlib.redirect_stdout(io.StringIO()):
                desktop.clean(args, slot, [], sys.executable)
            self.assertEqual([f.name for f in slot.iterdir()], ["tidied.txt"])

    def test_a_package_is_compared_with_what_it_was_made_from(self):
        import package
        with tempfile.TemporaryDirectory() as temp:
            one, two = Path(temp) / "one", Path(temp) / "two"
            for folder in (one, two):
                (folder / "usr/share").mkdir(parents=True)
                for name in ("AppRun", "usr/share/a.txt", "usr/share/b.txt"):
                    (folder / name).write_text(name)
                if os.name != "nt":  # Windows asks for a special right to make a link
                    (folder / "link").symlink_to("usr/share/a.txt")
            self.assertEqual(package.different(one, two), [])
            (one / "usr/share/b.txt").write_text("other")
            (two / "usr/more").write_text("")
            expected = ["usr/more", "usr/share/b.txt"]
            if os.name != "nt":
                (one / "link").unlink()
                (one / "link").write_text("AppRun")  # a file in the place of a link
                (two / "AppRun").chmod(0o755)
                expected = ["AppRun", "link", *expected]
            self.assertEqual(package.different(one, two), expected)

    def test_every_file_that_the_workflow_names_is_in_git(self):
        named = set()
        for file in (ROOT / ".github/workflows").glob("*.yml"):
            named |= set(re.findall(r"(?<![\w./\\-])(?:(?:tests|tools|packaging|patches|docs)/[\w./-]*\.\w+|recomplauncher\.json|LICENSE)\b", file.read_text(encoding="utf-8")))
        self.assertTrue({"tools/package.py", "recomplauncher.json"} <= named)
        try:
            known = subprocess.run(["git", "-C", ROOT, "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("not a checkout")
        self.assertEqual(sorted(named - set(known)), [])

    def test_an_interrupted_build_goes_on_with_another_cmake(self):
        import build
        with tempfile.TemporaryDirectory(prefix="build [2] ") as temp:
            temp = Path(temp).resolve()
            folder, source, old, now = temp / "build", temp / "src", temp / "old/cmake", temp / "now/cmake"
            for file in (old, now):
                file.parent.mkdir()
                file.write_text("")

            def left(used, made_from=source, names=("CMakeCache.txt", "a.obj", "build.ninja")):
                shutil.rmtree(folder, ignore_errors=True)
                folder.mkdir()
                for name in names:
                    (folder / name).write_text(f"CMAKE_COMMAND:INTERNAL={used.as_posix()}\nCMAKE_HOME_DIRECTORY:INTERNAL={made_from.as_posix()}\n")
                with unittest.mock.patch.object(build.shutil, "which", return_value=str(now)):
                    build.forget_old_places(folder, source)
                return sorted(f.name for f in folder.iterdir()) if folder.exists() else None
            whole = ["CMakeCache.txt", "a.obj", "build.ninja"]
            self.assertEqual(left(now), whole)
            self.assertEqual(left(now.parent / "../now/cmake"), whole)  # another name for the same file
            self.assertEqual(left(old), ["a.obj"])  # still there, but not the one that runs now
            old.unlink()
            self.assertEqual(left(old), ["a.obj"])
            self.assertEqual(left(now, names=whole[:2]), ["a.obj"])  # a compiler check that failed
            self.assertEqual(left(now, names=whole[1:]), ["a.obj", "build.ninja"])
            self.assertIsNone(left(now, temp / "another"))
            build.forget_old_places(folder, source)  # nothing there yet

    def test_the_builds_own_files_go_only_if_the_game_runs_without_them(self):
        with tempfile.TemporaryDirectory() as temp:
            slot, revision = Path(temp), "0123456789abcdef"
            built = [slot / n for n in ("generated/a.cpp", "src/runtime/a.cpp", "src-0123456789ab/a.cpp", "build/CMakeFiles/a.o", "build/libps2game.a", "build/.ninja_deps")]
            stay = [slot / n for n in (desktop.RUNNER, "build/SDL2.dll", "build/shaders-dx12/a.bin", "build/mine.cpp", "src-ffff/mine.txt", "vu/a.dll", "game/SLUS_214.49")]
            for file in (*built, *stay):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(file.name)

            def cut():
                raise KeyboardInterrupt  # ended by force in the middle

            def full():
                raise OSError("no space")
            for runs, after in ((lambda: False, built), (full, built), (cut, []), (lambda: not any(f.exists() for f in built), [])):
                with contextlib.suppress(KeyboardInterrupt):
                    self.assertEqual(tidy.build_files(slot, revision, runs), not after)
                self.assertEqual([f for f in built if f.exists()], after)
                self.assertEqual([f for f in stay if not f.exists() or f.read_text() != f.name], [])
            self.assertFalse((slot / "spare").exists() or (slot / "spent").exists())

    def test_only_downloaded_parts_of_the_tools_go(self):
        lines = [line.split("\t") for line in tidy.LIST.read_text().splitlines()]
        names = [line[1] for line in lines if line[0] == "part"]
        self.assertTrue({"cmake", "ninja", "llvm-mingw/bin/clangd.exe", "llvm-mingw/i686-w64-mingw32"} <= set(names))
        for needed in ("clang++.exe", "clang-23.exe", "ld.lld.exe", "libLLVM-23.dll", "libclang-cpp.dll", "x86_64-w64-mingw32-clang++.exe"):
            self.assertNotIn("llvm-mingw/bin/" + needed, names)
        self.assertFalse([n for n in names if "x86_64" in n or "*" in n or ".." in n or n.startswith("/")])

        def tree(root):
            files = {"llvm-mingw/bin/clang++.exe": "keep", "llvm-mingw/bin/clangd.exe": "tool", "llvm-mingw/bin/mine.exe": "keep", "llvm-mingw/python/a.py": "tool", "cmake/bin/cmake.exe": "tool",
                     "cmake/share/a.txt": "tool", "ninja/ninja.exe": "tool", "python/python.exe": "keep"}
            for name, text in files.items():
                (root / "portable" / name).parent.mkdir(parents=True, exist_ok=True)
                (root / "portable" / name).write_text(text)
            for name in ("llvm-mingw", "cmake", "ninja"):
                (root / "portable" / name / ".installed").write_text(name[0] * 64 + "\r\n")
            (root / "downloads").mkdir()
            (root / "downloads/a.zip").write_text("tool")
            return files
        with tempfile.TemporaryDirectory() as temp:
            made = Path(temp) / "list.txt"
            made.write_text("\n".join(["tool\tllvm-mingw\t" + "l" * 64, "part\tllvm-mingw/bin/clangd.exe\t4", "part\tllvm-mingw/python\t1\t" + tidy.listing([("a.py", 4)]),
                                       "tool\tcmake\t" + "c" * 64, "part\tcmake\t2\t" + tidy.listing([("bin/cmake.exe", 4), ("share/a.txt", 4)]),
                                       "tool\tninja\t" + "n" * 64, "part\tninja\t1\t" + tidy.listing([("ninja.exe", 4)]), "download\ta.zip\t4"]) + "\n")

            def go(name, change):
                root = Path(temp) / name
                files = tree(root)
                change(root)
                with unittest.mock.patch.object(tidy, "LIST", made):
                    tidy.tools(root / "portable", root / "downloads")
                self.assertFalse((root / "portable/.tidy").exists())
                self.assertEqual([n for n, t in files.items() if t == "keep" and not (root / "portable" / n).exists()], [])
                return root, {n for n, t in files.items() if t == "tool" and (root / "portable" / n).exists()}
            root, left = go("plain", lambda root: None)
            self.assertEqual(left, set())
            self.assertTrue((root / "portable/tidied.txt").is_file() and not (root / "downloads").exists())
            # one file of the player in a folder keeps the folder; another version of a tool is left alone; so is a download of another size
            root, left = go("mine", lambda root: ((root / "portable/cmake/share/mine.txt").write_text("x"), (root / "portable/llvm-mingw/python/mine.py").write_text("x"),
                                                  (root / "portable/ninja/.installed").write_text("other"), (root / "downloads/a.zip").write_text("longer")))
            self.assertEqual(left, {"llvm-mingw/python/a.py", "cmake/bin/cmake.exe", "cmake/share/a.txt", "ninja/ninja.exe"})
            self.assertTrue((root / "downloads/a.zip").exists() and (root / "portable/cmake/share/mine.txt").exists() and not (root / "portable/tidied.txt").exists())

    def test_a_finished_build_moves_with_its_compiler(self):
        said = "clang version {}\nTarget: x86_64-w64-windows-gnu\nInstalledDir: {}/bin\nConfiguration file: {}/bin/x86_64-w64-windows-gnu.cfg\n"

        def slot(number, folder):
            with unittest.mock.patch.object(desktop.shutil, "which", return_value=folder + "/bin/clang++"), \
                    unittest.mock.patch.object(desktop.subprocess, "check_output", return_value=said.format(number, folder, folder).replace("\n", "\r\n").encode()):
                return desktop.slot_for(Path("base"), b"made up")[0]
        self.assertEqual(slot("23.1.1", "C:/old place"), slot("23.1.1", "D:/new place"))
        self.assertNotEqual(slot("23.1.1", "C:/old place"), slot("23.1.2", "C:/old place"))

    def test_little_memory_means_fewer_compile_jobs(self):
        real = desktop.available_memory, desktop.os.cpu_count
        try:
            desktop.os.cpu_count = lambda: 16
            for free, jobs in ((None, 6), (12 << 30, 6), (2 << 30, 4), (100 << 20, 1)):
                desktop.available_memory = lambda: free
                self.assertEqual(desktop.compile_jobs(), jobs)
        finally:
            desktop.available_memory, desktop.os.cpu_count = real

    def test_a_failed_setup_leaves_a_log(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "logs/setup.log"
            with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(RuntimeError):
                with desktop.Log(path):
                    print("a step")
                    raise RuntimeError("a reason")
            text = path.read_text(encoding="utf-8")
            self.assertTrue("a step" in text and "Error: a reason" in text and str(path) in out.getvalue(), text)
            self.assertNotIn(str(Path.home()), text)

    def test_a_card_that_cannot_be_prepared_does_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"], [sys.executable, "-c", "print('no card')"]):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    desktop.warm_card(Path(temp), command, "clang++")
                self.assertIn("was not prepared", out.getvalue())

    def test_the_setup_prepares_every_resolution(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            desktop.warm_card(Path(temp), [sys.executable, "-c", "import os; print('resolutions', os.environ.get('PS2_PREWARM_STANDARD'))"], "clang++")
            self.assertIn("resolutions 1", (Path(temp) / "warm-card.log").read_text())

    def test_vector_programs_that_cannot_be_prepared_do_not_stop_the_setup(self):
        # A stand-in for the runner: it fails in every long run and passes the short one, or fails there too.
        for short, passes in (("print('[ee] stopped after 1 frames, 1 cycles: frame limit reached')", True), ("raise SystemExit(1)", False)):
            with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, unittest.mock.patch.object(desktop, "routine_images", lambda program: ()):
                program = Path(temp) / "program"
                program.write_bytes(b"")
                command = [sys.executable, "-c", f"import sys\nif sys.argv[sys.argv.index('--frames') + 1] == '1': {short}\nelse: raise SystemExit(1)"]
                if passes:
                    desktop.warm_or_say(Path(temp), command, "clang++", program)
                    self.assertIn("were not all prepared", said.getvalue())
                else:
                    with self.assertRaises(subprocess.CalledProcessError):
                        desktop.warm_or_say(Path(temp), command, "clang++", program)

    def test_the_setup_counts_the_vector_programs_that_were_made(self):
        # The runner names the places it was asked for and, in brackets, the programs made: the generator leaves some places to the interpreter.
        runner = ("import sys; n = sys.argv[sys.argv.index('--frames') + 1]; "
                  "print('[vu-live +0.0s] loaded %d compiled vector programs from 2 files in vu' if n == '1' else "
                  "'[vu-live +9.1s] 24 new vector programs compiled in 9.0 s (22 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in\\n"
                  "[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in'); "
                  "print(f'[ee] stopped after {n} frames, 1 cycles: frame limit reached')")
        for loaded, right in ((24, True), (26, False), (22, False)):
            with self.subTest(loaded), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, unittest.mock.patch.object(desktop, "routine_images", lambda program: ()):
                program = Path(temp) / "program"
                program.write_bytes(b"")
                command = [sys.executable, "-c", runner % loaded]
                if right:
                    desktop.warm(Path(temp), command, "clang++", program)
                    self.assertIn("24 vector programs ready; 2 places left out", said.getvalue())
                else:
                    with self.assertRaisesRegex(RuntimeError, f"24 vector programs were compiled, but the next start loaded {loaded}"):
                        desktop.warm(Path(temp), command, "clang++", program)

    def test_libraries_of_an_interrupted_setup_count(self):
        runner = ("import sys; n = sys.argv[sys.argv.index('--frames') + 1]; "
                  "print(f'[vu-live +0.0s] loaded {46 if n == chr(49) else 40} compiled vector programs from 2 files in vu'); "
                  "n != '1' and %d and print('[vu-live +9.1s] 6 new vector programs compiled in 9.0 s (6 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in'); "
                  "print(f'[ee] stopped after {n} frames, 1 cycles: frame limit reached')")
        for made in (1, 0):  # nothing made: then the next start must not find more than before
            with self.subTest(made), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, unittest.mock.patch.object(desktop, "routine_images", lambda program: ()):
                program = Path(temp) / "program"
                program.write_bytes(b"")
                if made:
                    desktop.warm(Path(temp), [sys.executable, "-c", runner % made], "clang++", program)
                    self.assertIn("46 vector programs ready", said.getvalue())
                else:
                    with self.assertRaisesRegex(RuntimeError, "40 vector programs were compiled, but the next start loaded 46"):
                        desktop.warm(Path(temp), [sys.executable, "-c", runner % made], "clang++", program)

    def test_no_part_of_the_setup_outlives_it(self):
        part = "import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)']);print('up',flush=True);time.sleep(60)"
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together;together.run([sys.executable,'-c',{part!r}])"
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()  # nothing in the setup can answer to this
            start = time.monotonic()
            process.stdout.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\nwith together.started([sys.executable,'-c','raise SystemExit(5)']) as p: p.wait()\nsys.exit(p.returncode+2)"
        self.assertEqual(subprocess.run([sys.executable, "-c", setup]).returncode, 7)

    def test_the_package_takes_sources_and_misses_no_include(self):
        import package
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)
            (source / "runtime").mkdir()
            (source / "tests").mkdir()
            for name, content in (("CMakeLists.txt", ""), ("LICENSE", ""), ("README.md", ""), ("runtime/a.cpp", '#include "b.h"\n#include "far.h"\n'), ("runtime/b.h", ""),
                                  ("runtime/NOTICE", ""), ("runtime/notes.txt", ""), ("tests/check.py", "")):
                (source / name).write_text(content)
            names = [f.relative_to(source).as_posix() for f in package.runtime_files(source)]
            self.assertEqual(names, ["CMakeLists.txt", "LICENSE", "runtime/NOTICE", "runtime/a.cpp", "runtime/b.h"])
            self.assertFalse(any(map(package.wanted, ("tests/check.py", "runtime/../a.cpp", "other/a.cpp", "a.cpp"))))
            (source / "runtime/c.hpp").write_text('#include "table.tab"\n')
            (source / "runtime/table.tab").write_text("")
            with self.assertRaisesRegex(RuntimeError, "runtime/table.tab"):
                package.runtime_files(source)


class Routines(unittest.TestCase):
    def test_cut_from_program(self):
        import desktop
        base, size = 0x460000, 0x90000
        body = bytes(range(256)) * (size // 256)
        head = bytearray(84)
        struct.pack_into("<I", head, 28, 52)
        struct.pack_into("<H", head, 44, 1)
        struct.pack_into("<8I", head, 52, 1, 84, base, base, size, size, 7, 16)
        images = list(desktop.routine_images(bytes(head) + body))
        self.assertEqual(len({name for name, _ in images}), 13)
        for (name, image), (address, count) in zip(images, desktop.ROUTINES):
            self.assertEqual(name, f"{address:x}_2A88.bin")
            self.assertEqual(len(image), 16384)
            self.assertEqual(image[0x2a88:0x2a88 + count * 8], body[address - base:address - base + count * 8])
            self.assertFalse(any(image[:0x2a88]) or any(image[0x2a88 + count * 8:]))

    def test_vector_programs_are_found_in_the_boot_program(self):
        idle, end, jump, call, back, branch = (struct.pack("<II", low, 0x2FF | up) for low, up in (
            (0x8000033C, 0), (0x8000033C, 1 << 30), (0x20 << 25, 0), (0x21 << 25, 0), (0x24 << 25, 0), (0x28 << 25, 0)))
        number = struct.pack("<II", 0x21 << 25, 0x2FF | 1 << 31)  # the lower half is a number, not a call
        code = bytearray(idle * 300)
        for place, one in ((2, end), (10, jump), (20, call), (30, back), (40, branch), (50, number), (299, end)):
            code[place * 8:place * 8 + 8] = one
        first = struct.pack("<I", 0x4A000000) + code[:2048] + bytes(4)  # 256 instructions at most in one command
        second = struct.pack("<I", 0x4A000000 | 44 << 16 | 256) + code[2048:]
        noise = struct.pack("<I", 0x4A000000 | 4 << 16) + bytes(range(1, 33))  # looks like a command, but holds no code
        program = bytes(4) + first + second + bytes(4) + noise + bytes(64)
        self.assertEqual(list(vectors.modules(program)), [(0, bytes(code))])
        found = dict(vectors.images(program))
        self.assertEqual(sorted(found), [f"0_{place * 8:04X}.bin" for place in (
            0, 4, 10, 11, 12, 20, 22, 30, 32, 40)])  # behind each end, jump and call the next pair and the next busy one; 11 is where the jump goes
        self.assertEqual(set(found.values()), {bytes(code).ljust(16384, b"\0")})
        self.assertEqual(list(vectors.images(b"")), [])

    def test_a_program_behind_empty_pairs_is_found(self):
        idle, end = (struct.pack("<II", 0x8000033C, 0x2FF | up) for up in (0, 1 << 30))
        work = struct.pack("<II", 0x082F000D, 0x2FF)
        # a stop, the pair that still runs, nine empty ones, the program with its own stop; then a stop with nothing but empty pairs behind it
        code = end + idle * 10 + work + end + idle + work * 2 + end + idle * 5
        self.assertEqual(vectors.starts(0x3B0, code), [0x3B0, 0x3B0 + 2 * 8, 0x3B0 + 11 * 8, 0x3B0 + 14 * 8, 0x3B0 + 18 * 8])

    def test_the_start_of_a_loop_is_found(self):
        idle = struct.pack("<II", 0x8000033C, 0x2FF)
        jump = lambda by: struct.pack("<II", 0x20 << 25 | by & 0x7FF, 0x2FF)
        code = idle * 20 + jump(-9) + idle * 9 + jump(-40) + idle * 9 + jump(100)  # to 12; before and behind the module
        self.assertEqual(vectors.starts(0, code), [place * 8 for place in (0, 12, 22, 30, 32, 40)])

    def test_calls_by_hand_are_found_and_data_swallows_no_module(self):
        idle, end = (struct.pack("<II", 0x8000033C, 0x2FF | up) for up in (0, 1 << 30))
        number = lambda place, up=0, other=0: struct.pack("<II", 8 << 25 | 15 << 16 | other << 11 | place, 0x2FF | up)
        code = bytearray(idle * 60)
        for place, one in ((10, number(13)), (20, number(19)), (22, number(40)), (30, number(33, 1 << 31)), (40, number(43, other=2)), (55, number(62)), (58, end)):
            code[place * 8:place * 8 + 8] = one
        self.assertEqual(vectors.starts(0, bytes(code)), [0, 13 * 8])  # behind it, too far, no instruction, added to a register, outside
        load = struct.pack("<I", 0x4A000000 | len(code) // 8 << 16) + code
        for before in (4, 12, 100):  # data before it that looks like a command for 256 instructions
            data = bytes(4) + struct.pack("<I", 0x4A000000 | 0x2FF) + bytes(before // 8 * 8)
            self.assertEqual(list(vectors.modules(data + bytes(4) + load + bytes(3000))), [(0, bytes(code))])


class SlowSetup(unittest.TestCase):
    """The unseen race on a made-up computer: one picture every 100 seconds, and no clock that really runs."""

    def prepare(self, pictures):
        clock = [0.0]

        class Part:
            def __init__(self, command, stream):
                self.stream, self.returncode, self.seconds, self.began = stream, None, 0, clock[0]
                self.folder = Path(command[command.index("--frames-dir") + 1]) if "--frames-dir" in command else None
                self.race = "--frames" in command and command[command.index("--frames") + 1] != "1"
                self.end = desktop.ROUTES["prepare"] // 100 * 100 if self.race else 1

            def poll(self):
                return self.returncode

            def wait(self, timeout=None):
                until = clock[0] + (timeout or 1e9)
                while self.returncode is None:
                    if clock[0] >= until:
                        raise subprocess.TimeoutExpired("game", timeout)
                    clock[0] += 1
                    self.seconds += 1
                    if self.race and self.folder and self.seconds % 100 == 0 and self.seconds // 100 <= pictures:
                        (self.folder / f"frame_{self.seconds:06}.ppm").write_bytes(b"P6")
                    if self.seconds >= self.end and (pictures * 100 >= self.end or not self.race):
                        said = "2 new vector programs compiled in 1.0 s (2 with" if self.race else "loaded 2 compiled vector programs from x"
                        frames = desktop.ROUTES["prepare"] if self.race else 1
                        self.stream.write(f"[vu] {said}\nstopped after {frames} frames\nframe limit reached\n".encode())
                        self.stream.flush()
                        self.returncode = 0
                return self.returncode

        @contextlib.contextmanager
        def started(command, **options):
            yield Part(command, options["stdout"])

        said = io.StringIO()
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(said), \
                unittest.mock.patch.object(desktop.together, "started", started), \
                unittest.mock.patch.object(desktop.time, "monotonic", lambda: clock[0]), \
                unittest.mock.patch.object(desktop, "environment", lambda *_: {}), \
                unittest.mock.patch.object(desktop, "routine_images", lambda _: [("b.bin", b"2")]), \
                unittest.mock.patch.object(desktop.vectors, "images", lambda _: [("a.bin", b"1")]):
            slot = Path(folder)
            (slot / "game").write_bytes(b"made up")
            try:
                desktop.warm(slot, ["game"], "clang", slot / "game")
                ended = True
            except subprocess.TimeoutExpired:
                ended = False
        return ended, clock[0], said.getvalue()

    def test_pictures_count_as_progress(self):
        ended, seconds, said = self.prepare(pictures=97)
        self.assertTrue(ended)
        self.assertGreater(seconds, 2 * 3600)
        self.assertIn("2 vector programs ready", said)
        self.assertIn("picture 9000 of 9700", said)

    def test_a_game_that_stands_still_ends_an_hour_after_its_last_picture(self):
        ended, seconds, _ = self.prepare(pictures=50)
        self.assertFalse(ended)
        self.assertTrue(5000 + 3600 <= seconds <= 5000 + 3610, seconds)

    def test_programs_and_log_lines_count_as_progress(self):
        for sign in ("log", "program"):
            clock, left = [0.0], [4]

            class Part:
                returncode = None

                def poll(self):
                    return self.returncode

                def wait(self, timeout=None):
                    clock[0] += timeout
                    if clock[0] >= left[0] * 3000:
                        self.returncode = 0
                        return 0
                    raise subprocess.TimeoutExpired("game", timeout)

            with tempfile.TemporaryFile() as stream, unittest.mock.patch.object(desktop.time, "monotonic", lambda: clock[0]), \
                    unittest.mock.patch.object(desktop.together, "started", lambda *_, **__: contextlib.nullcontext(Part())):
                def look():
                    step = int(clock[0] // 3000)
                    if sign == "log":
                        stream.truncate(step)
                    return step if sign == "program" else 0
                desktop.watch(["game"], {}, stream, look)
            self.assertEqual(clock[0], 12000)

    def test_finished_programs_are_counted(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder) / "work-1/src"
            work.mkdir(parents=True)
            for name, count in (("vu1_0", 3), ("vu1_1", 2)):
                (work / f"{name}.cpp").write_text("void x(Vu0Regs &r, std::uint8_t *mem) {\n" * count)
            (work / "vu1_0.o").write_bytes(b"")  # the second file is still being compiled
            self.assertEqual(desktop.programs_made(Path(folder), "[vu] 9 new vector programs compiled in 1.0 s (7 with", {}), 10)


if __name__ == "__main__":
    unittest.main()
