"""Run the game for a fixed number of frames, capture pictures and check how the run ended."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import disc


ROOT = Path(__file__).resolve().parents[1]


def summary(folder, frames, reference=None):
    log = (folder / "boot.log").read_bytes()
    stop = re.search(rb"\[ee\] stopped after (\d+) frames, (\d+) cycles: ([^\r\n]+)", log)
    hashes, previous, changes = [], None, 0
    for path in sorted(folder.glob("frame_*.ppm")):
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        changes += digest != previous
        previous = digest
        hashes.append(f"{digest}  {path.name}\n")
    (folder / "SHA256SUMS").write_text("".join(hashes))
    print(f"stop: {b' '.join(stop.groups()).decode() if stop else 'NO NORMAL STOP'}")
    print(f"{len(hashes)} captures, {changes} differ from the one before")
    if (folder / "misses.txt").exists():
        print("MISSES:", " ".join((folder / "misses.txt").read_text().split()[:40]))
    ok = bool(stop) and int(stop[1]) == frames and stop[3] == b"frame limit reached"
    ok &= not (folder / "misses.txt").exists()
    if reference:
        expected = reference.read_text().splitlines()
        same = expected == [line.rstrip() for line in hashes]
        print(f"reference {reference.name}: {'all equal' if same else 'DIFFERENT'}")
        ok &= same
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="folder below local/runs, replaced if it exists")
    parser.add_argument("--disc", type=Path, required=True)
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--every", type=int, default=60)
    parser.add_argument("--press", action="append", default=[], metavar="FRAME:BUTTON:DURATION")
    parser.add_argument("--axis", action="append", default=[])
    parser.add_argument("--route", type=Path, help="text file with one press per line; # starts a comment")
    parser.add_argument("--resume", type=Path, help="continue from a saved state")
    parser.add_argument("--save", type=int, help="save checkpoint.state at this frame, before --frames")
    parser.add_argument("--card", type=Path, help="start from a copy of this memory card")
    parser.add_argument("--new-card", action="store_true", help="give the game an empty memory card")
    parser.add_argument("--gpu", action="store_true", help="draw on the GPU instead of the reference renderer")
    parser.add_argument("--vu-cache", type=Path, help="compile VU programs into this folder")
    parser.add_argument("--audio", action="store_true", help="write the guest's sound to chip.wav")
    parser.add_argument("--env", action="append", default=[], metavar="NAME=VALUE")
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--runner", type=lambda p: Path(p).resolve(strict=True), help="another build of ps2run")
    parser.add_argument("--rtc", type=int, default=1798070400, help="the console's clock at power-on, in seconds since 1970; the game takes its random numbers from it")
    parser.add_argument("--timeout", type=int, default=3000)
    args = parser.parse_args()
    if args.save and args.save >= args.frames:
        parser.error("Save a state at least one frame before the end")
    work = args.work.resolve()
    image = args.disc.resolve(strict=True)
    program, _ = disc.boot_program(disc.Iso(image))
    if not re.fullmatch(r"[\w.-]+", args.name):
        parser.error("Use a plain folder name")
    folder = work / "runs" / args.name
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    presses = list(args.press)
    if args.route:
        lines = (line.split("#")[0].strip() for line in args.route.read_text().splitlines())
        presses = [line for line in lines if line] + presses
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    env.update(PS2_EE_LIVE="0", PS2_NO_LOG_COPY="1", PS2_PREWARM_STANDARD="0", PS2_VU_CXX="clang++-18",
               SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy")
    if not args.gpu:
        env["PS2_GS"] = "cpu"
    if args.vu_cache:
        env.update(PS2_VU_LIVE=str(args.vu_cache.resolve()), PS2_VU_LIVE_DRAIN="1")
    else:
        env["PS2_VU_LIVE"] = "0"
    if args.audio:
        env["PS2_DUMP_AUDIO"] = "chip.wav"
    env.update(item.split("=", 1) for item in args.env)
    command = [args.runner or work / "build/ps2run", work / "game" / program, "--disc", image, disc.EDITIONS[program],
               "--frames", str(args.frames), "--frame-every", str(args.every), "--frames-dir", ".",
               "--misses", "misses.txt", "--game-dir", folder, "--quick-dir", folder, "--no-record"]
    for press in presses:
        command += ["--press", press]
    for axis in args.axis:
        command += ["--axis", axis]
    if args.resume:
        command += ["--load-state", args.resume.resolve(strict=True)]
    if args.save:
        command += ["--save-state", f"{args.save}:checkpoint.state"]
    if args.card or args.new_card:
        if args.card:
            shutil.copyfile(args.card, folder / "card.ps2")
        command += ["--memcard", "card.ps2"]
    command += ["--rtc", str(args.rtc)]
    with (folder / "boot.log").open("wb") as log:
        code = subprocess.run(command, cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT,
                              timeout=args.timeout).returncode
    print(f"{folder}: exit code {code}")
    sys.exit(0 if summary(folder, args.frames, args.reference) and not code else 1)


if __name__ == "__main__":
    main()
