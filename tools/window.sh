#!/bin/bash
# The first Career race for an exclusive window: three builds, 1x and 2x, all allowed cores and two of them (default 12,13), twice each,
# then 2x with 16-pixel tiles. Without SDL's software picture. Results: local/window/results.json and local/window-tile16/results.json.
# tools/window.sh DISC [TWO_CORES]
cd "$(dirname "$0")/.." || exit 1
two=${2:-12,13}
race=(--disc "$1" --state local/runs/c10/checkpoint.state --first 6619 --press 6625:cross:390 --frames 400 --picture none --cores all --cores "$two")
python3 -B tools/perf.py "${race[@]}" --runner local/build/ps2run --runner local/build-sse41/ps2run --runner local/build-avx2/ps2run --repeat 2 --out window &&
python3 -B tools/perf.py "${race[@]}" --runner local/build-avx2/ps2run --scales 2 --env PS2_TILE=16 --out window-tile16
