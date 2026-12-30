"""Checks of the disc reader and the player's options with made-up images. No game data."""
import argparse
import ast
import contextlib
import io
import json
import os
import re
from pathlib import Path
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


if __name__ == "__main__":
    unittest.main()
