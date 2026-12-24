"""Time racing from a saved state, for one or more builds. Frame times count only while nothing else uses the machine.

For every build: 1x and 2x, each with the picture drawn by SDL and with that step left out
(PS2_NO_SDL_PICTURE=1). A test machine without a screen draws pictures with SDL's software renderer;
players get them through WebGPU, so the runs without the step are closer to what they see.
All vector programs are compiled first in a run that is not reported.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import disc


ROOT = Path(__file__).resolve().parents[1]
SKIP = 10           # loading a state takes part of the first frames
RACING = 20000      # shapes per frame; loading screens and menus stay far below


def threads(pid):
    """CPU milliseconds used so far by thread name."""
    used, tick = {}, 1000 / os.sysconf("SC_CLK_TCK")
    try:
        for task in os.listdir(f"/proc/{pid}/task"):
            name, rest = Path(f"/proc/{pid}/task/{task}/stat").read_text().split("(", 1)[1].rsplit(")", 1)
            fields = rest.split()
            used[name] = used.get(name, 0) + (int(fields[11]) + int(fields[12])) * tick
    except (OSError, IndexError):
        pass  # the program or one of its threads has just ended
    return used


def frames_done(path):
    try:
        return max(0, path.read_bytes().count(b"\n") - 1)
    except OSError:
        return 0


def summary(rows, start, end):
    rows = rows[SKIP:]
    slow = [r[0] for r in rows if int(r[5]) < RACING]
    if len(slow) > len(rows) // 100:
        raise RuntimeError(f"{len(slow)} of {len(rows)} frames draw too little for a race, the first is {slow[0]}: "
                           "choose a state and range without loading screens")
    ms = sorted(float(r[1]) for r in rows)
    low = ms[-max(1, len(ms) // 100):]
    out = {"frames": len(ms), "average_fps": round(len(ms) * 1000 / sum(ms), 1),
           "one_percent_low_fps": round(len(low) * 1000 / sum(low), 1), "worst_ms": ms[-1],
           "over_16.7_ms": sum(m > 16.7 for m in ms), "interpreted_vector_calls": sum(int(r[6]) for r in rows),
           "cpu_ms_per_frame": round(sum(float(r[2]) for r in rows) / len(rows), 1)}
    if start and end and end[0] > start[0]:
        n = end[0] - start[0]
        out["cpu_ms_by_thread"] = {k: round((v - start[1].get(k, 0)) / n, 1) for k, v in
                                   sorted(end[1].items(), key=lambda x: -x[1]) if (v - start[1].get(k, 0)) / n >= 0.5}
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--disc", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True, help="saved after the start signal of a race")
    parser.add_argument("--first", type=int, required=True, help="frame the state was saved at")
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--press", action="append", default=[])
    parser.add_argument("--runner", action="append", type=Path, default=[], help="repeat to compare builds")
    parser.add_argument("--scales", default="1,2")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--out", default="perf")
    args = parser.parse_args()
    work = args.work.resolve()
    image, state = args.disc.resolve(strict=True), args.state.resolve(strict=True)
    program, _ = disc.boot_program(disc.Iso(image))
    out = work / args.out
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    end, results = args.first + args.frames, {}

    def run(runner, label, scale, picture, report=True):
        folder, vu = out / label, out / ("vu-" + label.split(".")[0])
        folder.mkdir()
        vu.mkdir(exist_ok=True)
        env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
        env.update(PS2_EE_LIVE="0", PS2_NO_LOG_COPY="1", PS2_VU_CXX="clang++-18", PS2_VU_LIVE=str(vu),
                   PS2_VU_LIVE_DRAIN="1", PS2_SCALE=str(scale), PS2_AUTO_SCALE="0", PS2_NO_LIMIT="1",
                   PS2_FRAME_LOG="frames.txt", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        if not picture:
            env["PS2_NO_SDL_PICTURE"] = "1"
        command = [runner, work / "game" / program, "--disc", image, disc.EDITIONS[program],
                   "--load-state", state, "--frames", str(end), "--window", "--game-dir", folder,
                   "--quick-dir", folder, "--no-record", "--misses", "misses.txt"]
        for press in args.press:
            command += ["--press", press]
        start, last, seen = None, None, 0
        with (folder / "run.log").open("wb") as log:
            process = subprocess.Popen(command, cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT)
            limit = time.monotonic() + 240
            while process.poll() is None:
                if time.monotonic() > limit:
                    process.kill()
                    raise RuntimeError(f"No end after 240 s: {folder / 'run.log'}")
                # The log arrives in blocks, so a sample counts only at the moment it has grown.
                done = frames_done(folder / "frames.txt")
                if done > max(seen, SKIP) and (used := threads(process.pid)):
                    start, last = start or (done, used), (done, used)
                seen = done
                time.sleep(0.02)
        text = (folder / "run.log").read_text(errors="replace")
        if process.returncode or f"stopped after {end} frames" not in text or "frame limit reached" not in text \
                or "WebGPU unavailable" in text or (folder / "misses.txt").exists():
            raise RuntimeError(f"Incomplete run or no GPU: {folder / 'run.log'}")
        if report:
            rows = [line.split() for line in (folder / "frames.txt").read_text().splitlines()[1:]]
            results[label] = summary(rows, start, last)
            print(label, json.dumps(results[label]), flush=True)

    runners = [r.resolve(strict=True) for r in args.runner] or [work / "build/ps2run"]
    for runner in runners:
        run(runner, runner.parent.name + ".prepare", 1, True, report=False)
    for turn in range(args.repeat):
        for scale in args.scales.split(","):
            for runner in runners:
                for picture in (True, False):
                    name = f"{runner.parent.name}.{scale}x.{'sdl-picture' if picture else 'no-picture'}"
                    run(runner, name + (f".{turn + 1}" if args.repeat > 1 else ""), scale, picture)
    results["load_average"] = os.getloadavg()
    (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"perf: {error}")
