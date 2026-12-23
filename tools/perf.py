"""Time the first Career race from a saved state. Meaningful only while nothing else uses the machine.

Three runs of the same input: 1x with an empty vector-program cache, 1x with that
cache filled, 2x with it filled. Drawing is uncapped and goes to SDL's dummy
video driver, so the figures leave out presenting to a real screen.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import disc


ROOT = Path(__file__).resolve().parents[1]


def measure(rows, skip):
    """rows: frame number, wall ms, ..., vector programs run by the interpreter."""
    rows = rows[skip:]
    ms = sorted(float(r[1]) for r in rows)
    total = sum(ms)
    slowest = ms[-max(1, len(ms) // 100):]
    clock, last_slow, second, frames = 0.0, 0.0, 0.0, 0
    for r in rows:  # end of the last stretch of a second or more below 60 frames a second
        clock += float(r[1]); second += float(r[1]); frames += 1
        if second >= 1000:
            if frames * 1000 / second < 59.94:
                last_slow = clock
            second, frames = 0.0, 0
    return {"frames": len(ms), "average_fps": round(len(ms) * 1000 / total, 1),
            "one_percent_low_fps": round(len(slowest) * 1000 / sum(slowest), 1),
            "worst_ms": ms[-1], "over_16.7_ms": sum(m > 16.7 for m in ms), "over_100_ms": sum(m > 100 for m in ms),
            "last_second_below_60_ended_at_s": round(last_slow / 1000, 1),
            "interpreted_vector_calls": sum(int(r[6]) for r in rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--disc", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True, help="saved just before the race loads or starts")
    parser.add_argument("--first", type=int, required=True, help="frame the state was saved at")
    parser.add_argument("--frames", type=int, default=1800)
    parser.add_argument("--press", action="append", default=[])
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    args = parser.parse_args()
    work = args.work.resolve()
    image, state = args.disc.resolve(strict=True), args.state.resolve(strict=True)
    program, _ = disc.boot_program(disc.Iso(image))
    out = work / "perf"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    vu = out / "vu"
    vu.mkdir()
    end, results = args.first + args.frames, {}
    for name, scale in (("cold-1x", 1), ("warm-1x", 1), ("warm-2x", 2)):
        folder = out / name
        folder.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
        env.update(PS2_EE_LIVE="0", PS2_NO_LOG_COPY="1", PS2_VU_CXX="clang++-18", PS2_VU_LIVE=str(vu),
                   PS2_VU_LIVE_DRAIN="1", PS2_SCALE=str(scale), PS2_AUTO_SCALE="0", PS2_NO_LIMIT="1",
                   PS2_FRAME_LOG="frames.txt", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        command = [work / "build/ps2run", work / "game" / program, "--disc", image, disc.EDITIONS[program],
                   "--load-state", state, "--frames", str(end), "--window", "--game-dir", folder,
                   "--quick-dir", folder, "--no-record", "--misses", "misses.txt"]
        for press in args.press:
            command += ["--press", press]
        with (folder / "run.log").open("wb") as log:
            subprocess.run(command, cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=240)
        text = (folder / "run.log").read_text(errors="replace")
        if f"stopped after {end} frames" not in text or "frame limit reached" not in text \
                or "WebGPU unavailable" in text or (folder / "misses.txt").exists():
            raise RuntimeError(f"Incomplete run or no GPU: {folder / 'run.log'}")
        rows = [line.split() for line in (folder / "frames.txt").read_text().splitlines()[1:]]
        # Loading a state takes part of the first frames.
        results[name] = measure(rows, 5)
        gpu = [line for line in text.splitlines() if line.startswith("[gpu] ") and "API" in line][:1]
        print(name, json.dumps(results[name]), *gpu, flush=True)
    results["load_average"] = os.getloadavg()
    (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"perf: {error}")
