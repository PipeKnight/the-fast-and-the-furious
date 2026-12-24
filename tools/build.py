"""Translate and build the runner locally from a disc image. Nothing here belongs in Git."""
import argparse
import hashlib
import os
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import backend
import disc


ROOT = Path(__file__).resolve().parents[1]


def translate(tool, elf, entries, output):
    fresh = output.with_name(output.name + ".new")
    shutil.rmtree(fresh, ignore_errors=True)
    command = [tool, elf, "--out", fresh, "--stats"]
    if entries.is_file() and entries.stat().st_size:
        command += ["--entries", entries]
    report = subprocess.check_output(command, text=True)
    (output.parent / "translation.txt").write_text(report)
    print(report[:3000], flush=True)
    stops = sum(p.read_bytes().count(b"stop(") for p in fresh.glob("unit_*.cpp"))
    print(f"units {len(list(fresh.glob('unit_*.cpp')))}, unsupported-instruction stops {stops}")
    if not re.search(r"rejected seeds 0\b", report):
        print("WARNING: some entry seeds were rejected")
    # Keep the modification time of unchanged units so that Ninja reuses their objects.
    output.mkdir(exist_ok=True)
    names = {p.name for p in fresh.iterdir()}
    for old in output.iterdir():
        if old.name not in names:
            old.unlink()
    for item in fresh.iterdir():
        target = output / item.name
        if not target.is_file() or target.read_bytes() != item.read_bytes():
            item.replace(target)
    shutil.rmtree(fresh)


def simd_flags(cxx, choice):
    """Vector instructions for the runner and, through it, for the vector programs it compiles while playing.

    auto asks the compiler about this PC, as the backend's own scripts do: the game is built where it is played.
    Without fused multiply-add every level gives the same results bit for bit.
    """
    known = {"avx2": ["-mavx2"], "sse4.1": ["-msse4.1"], "sse2": []}
    if choice == "auto":
        macros = subprocess.run([cxx, "-march=native", "-dM", "-E", "-x", "c++", os.devnull],
                                capture_output=True, text=True).stdout
        choice = next((name for name, macro in (("avx2", "__AVX2__"), ("sse4.1", "__SSE4_1__"))
                       if re.search(rf"^#define {macro} 1$", macros, re.M)), "sse2")
    print(f"Vector instructions: {choice}", flush=True)
    return " ".join([*known[choice], "-ffp-contract=off"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--simd", choices=("auto", "avx2", "sse4.1", "sse2"), default="auto",
                        help="auto takes the best this PC has (sse2 also stands for other processors)")
    parser.add_argument("--build", default="build", help="build folder below --work")
    parser.add_argument("--disc", type=Path, required=True)
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--downloads", type=Path, default=ROOT / "local/downloads")
    parser.add_argument("--cxx", default="clang++-18")
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    work = args.work.resolve()
    game = work / "game"
    subprocess.run([sys.executable, "-B", ROOT / "tools/disc.py", args.disc, "--extract", game], check=True)
    program, _ = disc.boot_program(disc.Iso(args.disc))
    source = work / "src"
    backend.prepare(source, args.downloads)
    build = work / args.build
    configure = ["cmake", "-S", source, "-B", build, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
                 f"-DCMAKE_CXX_COMPILER={args.cxx}", f"-DCMAKE_CXX_FLAGS={simd_flags(args.cxx, args.simd)}",
                 "-DCMAKE_REQUIRE_FIND_PACKAGE_SDL2=ON"]
    make = ["cmake", "--build", build, "-j", str(args.jobs), "--target"]
    subprocess.run([*configure, "-DPS2_GENERATED="], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([*make, "eerecomp"], check=True)
    # Entries that only running the game reveals (found by tools/probe.py) are addresses, not game code.
    seeds = ROOT / "config" / (program + ".entries.txt")
    translate(build / "eerecomp", game / program, seeds, game / "generated")
    subprocess.run([*configure, f"-DPS2_GENERATED={game / 'generated'}"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([*make, "ps2run"], check=True)
    runner = build / "ps2run"
    print(f"{runner}: SHA-256 {hashlib.sha256(runner.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
