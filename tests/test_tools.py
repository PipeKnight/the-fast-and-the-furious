"""Checks of the disc reader and the player's options with made-up images. No game data."""
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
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
        with self.assertRaisesRegex(ValueError, "Not a plain"):
            disc.Iso(self.path)


class Player(unittest.TestCase):
    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_icons_are_complete(self):
        import icons
        ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("ico", "icns"))
        self.assertEqual([size for size, _ in icons.read_ico(ico)], list(icons.ICO))
        self.assertEqual(icons.read_icns(icns), icons.ICNS)
        self.assertLess(len(ico), icons.ICO_LIMIT, "Python could not open the Windows program as an archive; see tools/icons.py")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08")):
            with self.assertRaises(ValueError):
                icons.read_icns(damaged)

    def test_packaged_scripts_start_with_the_portable_python(self):
        """The Python that Windows players get does not look for modules beside a script; -I does the same here.
        --help must work without other programs and change nothing."""
        import package
        icons = [(ROOT / f"packaging/icon.{kind}").stat().st_mtime_ns for kind in ("ico", "icns")]
        for name in ("tools/icons.py", *(n for n in package.TOOLS if n.endswith(".py"))):
            with self.subTest(name):
                result = subprocess.run([sys.executable, "-I", "-B", ROOT / name, "--help"], capture_output=True, text=True, env=dict(os.environ, PATH=""))
                self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(icons, [(ROOT / f"packaging/icon.{kind}").stat().st_mtime_ns for kind in ("ico", "icns")])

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


if __name__ == "__main__":
    unittest.main()
