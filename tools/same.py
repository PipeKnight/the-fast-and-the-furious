"""Repeat finished probe runs with another build and compare pictures, the saved machine and the sound byte for byte."""
import argparse
import filecmp
from pathlib import Path
import shlex
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--vu-cache", required=True, help="folder for this build; compiled programs differ between builds")
    parser.add_argument("--list", type=Path, required=True, help="lines of: reference run, then the probe.py options it was made with")
    args = parser.parse_args()
    runs, bad = ROOT / "local/runs", 0
    for line in args.list.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, *options = shlex.split(line)
        new = f"same-{name}"
        done = subprocess.run([sys.executable, "-B", ROOT / "tools/probe.py", new, *options, "--runner", args.runner,
                               "--vu-cache", args.vu_cache], cwd=ROOT, stdout=subprocess.DEVNULL)
        files = sorted(p.name for p in (runs / name).iterdir() if p.suffix == ".ppm" or p.name in ("checkpoint.state", "chip.wav"))
        differ = [f for f in files if not (runs / new / f).is_file() or not filecmp.cmp(runs / name / f, runs / new / f, shallow=False)]
        end = [[l for l in (runs / n / "boot.log").read_text(errors="replace").splitlines() if "stopped after" in l][-1:] for n in (name, new)]
        ok = done.returncode == 0 and not differ and end[0] == end[1] and "checkpoint.state" in files
        bad += not ok
        print(name, "IDENTICAL" if ok else "DIFFERENT", f"{len(files) - len(differ)} of {len(files)} files", *(end[1] or ["no end"]),
              *(differ[:3]), flush=True)
    return bad


if __name__ == "__main__":
    sys.exit(main())
