"""Build The Fast and the Furious from the player's own disc image and play it: window, controllers, memory card.

The first start (or --prepare) translates and compiles the game, then plays the first race unseen so that every vector program is
compiled before the player needs it. Later starts verify the files and go straight to the game."""
import argparse
from contextlib import contextmanager, suppress
import hashlib
import json
import os
import platform
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))  # an isolated Python does not add it
import backend
from build import EXE, ROOT
import disc as discs
import linux_tools
import tidy
import together
import vectors

TITLE = "The Fast and the Furious"
DATA = "FAST_FURIOUS_DATA"
CARD = "FastFurious.ps2"
LIB = ".dll" if os.name == "nt" else ".dylib" if sys.platform == "darwin" else ".so"
# From power-on with a blank card through the first Career race to its saved result.
ROUTES = {"prepare": 9700}
RUNNER = "build/ps2run" + EXE
PAD_LIST = ROOT / "third_party/gamecontrollerdb/gamecontrollerdb.txt"  # button layouts of controllers that SDL does not know


QUIET = 5  # seconds without news before the setup reports the next step that is done
NEED_TOOLS = 8  # exit code for the Windows program: bring back the tools that tidy.py took away, then start me again


class WrongDisc(ValueError):
    pass


class ToolsGone(Exception):
    pass


def progress(part, text):
    """RecompLauncher shows these lines during its setup step."""
    print(f"progress {part:.2f} {text}", flush=True)


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as file:
        while block := file.read(1 << 20):
            value.update(block)
    return value.hexdigest()


@contextmanager
def locked(folder):
    """One setup at a time; a second start waits for the first."""
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "setup.lock").open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            deadline = time.monotonic() + 1800
            while True:
                try:
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if time.monotonic() > deadline:
                        raise RuntimeError("Another setup is still running")
                    time.sleep(0.5)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        yield


class Log:
    """What the setup prints also goes to a file: a launcher may show only that it failed."""
    def __init__(self, path):
        self.path, self.screen = path, sys.stdout

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.path.open("w", encoding="utf-8", errors="replace")
        self.file.write(f"{TITLE} {version()}, setup, {time.strftime('%Y-%m-%d %H:%M:%S')}\n{system()}\n")
        sys.stdout = self
        return self

    def write(self, text):
        self.file.write(text)
        self.file.flush()
        return self.screen.write(text)

    def flush(self):
        self.screen.flush()

    def __exit__(self, kind, error, trace):
        sys.stdout = self.screen
        if isinstance(error, ToolsGone):
            self.file.close()
            self.path.unlink()  # nothing failed; the setup begins once more
            return
        if error:
            self.file.write(f"Error: {error}\n")
        self.file.close()
        if error:
            print(f"Setup log: {self.path}", flush=True)


def version():
    file = ROOT / "VERSION"
    return file.read_text().strip() if file.is_file() else "source"


def system():
    """The system, processor count and memory, for the setup log. Nothing that names the player."""
    try:
        name = re.search(r'^PRETTY_NAME="?([^"\n]*)', Path("/etc/os-release").read_text(), re.M)[1]
    except (OSError, TypeError):
        name = platform.platform()
    free = available_memory()
    return f"{name}, {platform.machine()}, {os.cpu_count()} processors" + (f", {free >> 20} MB of memory free" if free else "")


def available_memory():
    try:
        return int(re.search(r"^MemAvailable:\s*(\d+) kB", Path("/proc/meminfo").read_text(), re.M)[1]) << 10
    except (OSError, TypeError):
        return None


def compile_jobs():
    """Six at most. The largest compiler process seen took 350 MB, so each gets 512 MB of the free memory."""
    free = available_memory()
    return max(1, min(6, os.cpu_count() or 1, free // (512 << 20) if free else 6))


def installed(slot):
    try:
        receipt = json.loads((slot / "ready.json").read_text())
        return RUNNER in receipt and all(digest(slot / name) == value for name, value in receipt.items())
    except (OSError, ValueError, AttributeError):
        return False


def environment(slot, compiler, api="auto"):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PS2_")}
    env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(slot / "vu"), PS2_VU_LIVE_DRAIN="1", PS2_VU_CXX=str(compiler),
               PS2_WHEEL_FFB="off", PS2_WINDOW_TITLE=TITLE, PS2_NO_LOG_COPY="1")
    if api == "software":
        env["PS2_GS"] = "cpu"
    elif api != "auto":
        env["PS2_GPU_BACKEND"] = api
    return env


# Vector routines that the game loads behind its main vector program as it needs them: address in the boot program and number of
# instructions. The game builds this table itself when it starts. AntAir267 found it and what it is for; the first race uses only five.
ROUTINES = ((0x4e6430, 84), (0x4e66d0, 188), (0x4e6cb0, 142), (0x4e7120, 144), (0x4e75a0, 146), (0x4e7a30, 20), (0x4e7ad0, 16),
            (0x4e7b50, 24), (0x4e7c10, 198), (0x4e85d0, 102), (0x4e8240, 114), (0x4e8900, 74), (0x4e8b50, 272))
ROUTINE_START = 0x2a88  # the first of two places in the vector unit; a compiled routine works at both


def routine_images(program):
    """The code memory of the vector unit with each routine alone in it, cut from the player's boot program."""
    count, table = struct.unpack_from("<H", program, 44)[0], struct.unpack_from("<I", program, 28)[0]
    parts = [struct.unpack_from("<8I", program, table + 32 * i) for i in range(count)]
    for address, size in ROUTINES:
        size *= 8
        offset = next(p[1] + address - p[2] for p in parts if p[0] == 1 and p[2] <= address and address + size <= p[2] + p[4])
        image = bytearray(16384)
        image[ROUTINE_START:ROUTINE_START + size] = program[offset:offset + size]
        yield f"{address:x}_{ROUTINE_START:04X}.bin", bytes(image)


def watch(command, env, stream, look, timeout=3600):
    """together.run() that calls look() once a second while the program runs. A slow computer may take as long as it needs: only `timeout` seconds
    without any sign of life, which is a new answer of look() or a new line in the log, end the program."""
    with together.started(command, env=env, stdout=stream, stderr=subprocess.STDOUT) as part:
        seen, since = None, time.monotonic()
        while True:
            try:
                status = part.wait(1)
                break
            except subprocess.TimeoutExpired:
                pass
            now = look(), os.fstat(stream.fileno()).st_size
            if now != seen:
                seen, since = now, time.monotonic()
            elif time.monotonic() - since > timeout:
                raise subprocess.TimeoutExpired(command, timeout)
    if status:
        raise subprocess.CalledProcessError(status, command[0])


def picture_reached(folder):
    """How far an unseen race is: the number of the last picture that the game wrote. The ones before it are deleted."""
    done = sorted((int(re.sub(r"\D", "", file.stem)), file) for file in folder.glob("*.ppm"))
    for _, file in done[:-1]:  # the last one can still be open
        with suppress(OSError):
            file.unlink()
    return done[-1][0] if done else 0


def programs_made(vu, text, known):
    """Vector programs finished so far: those of the finished libraries, which the log names, and those in the files compiled for the next one.
    known keeps what was counted: each file is opened once only, because Windows cannot delete a file that somebody reads."""
    made = sum(int(n) for n in re.findall(r" new vector programs compiled in [\d.]+ s \((\d+) with", text))
    for file in vu.glob("work-*/src/vu1_*.o"):
        try:
            if file not in known:
                known[file] = file.with_suffix(".cpp").read_text(errors="replace").count("(Vu0Regs &r, std::uint8_t *mem) {\n")
            made += known[file]
        except OSError:  # the library is finished and its folder just goes away
            pass
    return made


def warm(slot, command, compiler, program):
    """Compile the vector programs. The software renderer draws only now and then, so no graphics card is needed."""
    (slot / "vu").mkdir(exist_ok=True)
    env = environment(slot, compiler, "software")
    env.update(PS2_TEST_DRAW_EVERY="1000", PS2_VU_LIVE_PRIORITY="normal", PS2_VU_LIVE_JOBS=str(min(4, max(2, compile_jobs() - 1))))
    asked = programs = before = shown = total = reached = 0
    known, news = {}, time.monotonic()
    for part, name, frames in ((0.75, "prepare", ROUTES["prepare"]), (0.98, "reload", 1)):
        progress(part, "Checking the vector programs" if name == "reload" else "Preparing the vector programs")
        presses = []
        if name in ROUTES:
            for line in (ROOT / f"tests/{name}.route").read_text().splitlines():
                if line.split("#")[0].strip():
                    presses += ["--press", line.split("#")[0].strip()]
        with tempfile.TemporaryDirectory(dir=slot) as temp:
            if name == "prepare":
                env["PS2_VU_PREPARE"] = str(Path(temp) / "routines")
                Path(env["PS2_VU_PREPARE"]).mkdir()
                game = program.read_bytes()
                for total, (file, image) in enumerate((*vectors.images(game), *routine_images(game)), 1):
                    (Path(temp) / "routines" / file).write_bytes(image)
            else:
                env.pop("PS2_VU_PREPARE", None)
            log = slot / f"warm-{name}.log"

            def look():  # minutes pass here on a slow computer; without a sign of life they look like a hang, to the player and to watch()
                nonlocal shown, reached, news
                if name not in ROUTES:
                    return 0
                text = log.read_text(errors="replace")
                old = re.search(r"\] loaded (\d+) compiled vector programs from ", text)  # of an interrupted setup
                made = max(shown, min(programs_made(slot / "vu", text, known) + (int(old[1]) if old else 0), total))  # a library is uncounted for a moment
                picture = max(reached, picture_reached(Path(temp)))
                if made > shown or picture > reached and time.monotonic() - news >= QUIET:  # the race goes on when all programs are ready
                    progress(0.75 + 0.11 * made / max(total, 1) + 0.11 * picture / frames,
                             f"Preparing the vector programs, {made} of {total}" if made > shown else f"Playing the first race unseen, picture {picture} of {frames}")
                    news = time.monotonic()
                shown, reached = made, picture
                return made, picture
            with log.open("wb") as stream:
                watch([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt",
                       "--memcard", str(Path(temp) / "card.ps2"), "--rtc", "1798070400",  # one fixed clock for every setup
                       "--frames", str(frames), *(["--frames-dir", temp, "--frame-every", "100"] if name in ROUTES else []), *presses], env, stream, look)
            missed = (Path(temp) / "misses.txt").exists()
        text = log.read_text(errors="replace")
        if missed or f"stopped after {frames} frames" not in text or "frame limit reached" not in text:
            raise RuntimeError(f"The game stopped early while preparing; see {log}")
        if "did not finish compiling" in text or "building failed" in text:
            raise RuntimeError(f"A vector program could not be compiled; see {log}")
        found = re.search(r"\] loaded (\d+) compiled vector programs from ", text)
        if name == "prepare" and found:
            before = int(found[1])
        for places, made in re.findall(r"\] (\d+) new vector programs compiled in [\d.]+ s \((\d+) with", text):
            asked += int(places)
            programs += int(made)
    left = asked - programs
    programs += before
    if not programs or not found or int(found[1]) != programs:
        raise RuntimeError(f"{programs} vector programs were compiled, but the next start loaded {found[1] if found else 'none'}")
    left = f"; {left} places left out, because the generator compiles no program there" if left else ""
    print(f"{programs} vector programs ready{left}", flush=True)


def starts(slot, command, compiler):
    """Whether the built game runs at all: one picture with the software renderer."""
    log = slot / "warm-start.log"
    try:
        with tempfile.TemporaryDirectory(dir=slot, ignore_cleanup_errors=True) as temp, log.open("wb") as stream:
            together.run([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--frames", "1"],
                         env=environment(slot, compiler, "software"), stdout=stream, stderr=subprocess.STDOUT, timeout=600)
    except (OSError, subprocess.SubprocessError):
        return False
    return "stopped after 1 frames" in log.read_text(errors="replace")


def warm_or_say(slot, command, compiler, program):
    """A slow or busy computer may not finish the vector programs. The game compiles what is missing while it runs, so the setup goes on and says so.
    Only a game that does not start at all stops it. What was finished stays: a library gets its name when it is complete."""
    try:
        warm(slot, command, compiler, program)
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        if not starts(slot, command, compiler):
            raise
        why = "nothing moved for an hour" if isinstance(error, subprocess.TimeoutExpired) else error
        print(f"The vector programs were not all prepared: {why}. The game compiles the rest while you play and can stutter then", flush=True)


def warm_card(slot, command, compiler, api="auto"):
    """Let the graphics driver compile the game's shaders now. Otherwise it does so at the first start, behind a black window. The driver keeps them
    for later starts, if it has a cache; NVIDIA's on Linux keeps them apart by DISPLAY, so the environment stays as it is. Never a reason to fail."""
    progress(0.99, "Preparing the graphics card")
    env = environment(slot, compiler, api)
    env.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PS2_NO_SDL_PICTURE="1",  # no window, but the card draws
               PS2_PREWARM_STANDARD="1")  # every resolution now; the game itself builds only the chosen one before its first picture
    if sys.platform == "darwin":
        env["PS2_SDL_RENDERER"] = "1"  # SDL has no Metal window without a screen; the card's programs are made all the same
    log = slot / "warm-card.log"
    try:
        with tempfile.TemporaryDirectory(dir=slot, ignore_cleanup_errors=True) as temp, log.open("wb") as stream:
            together.run([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--window",
                          "--frames", "2"], env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=600)
        text = log.read_text(errors="replace")
        if "using the software renderer" in text:
            print(f"No graphics card with {'Metal' if sys.platform == 'darwin' else 'Direct3D 12 or Vulkan' if os.name == 'nt' else 'Vulkan'} could be used. The processor will draw the picture, which is too slow to play", flush=True)
            return
        ready = "stopped after 2 frames" in text and re.search(r"^\[gpu\] .* on (Vulkan|Direct3D 12|Metal)$", text, re.M) and "FAILED" not in text
    except (OSError, subprocess.SubprocessError):
        ready = False
    print("Graphics card ready" if ready else f"The graphics card was not prepared, so the first start can take longer; see {log}", flush=True)


def clean(args, slot, command, compiler):
    """Once for every finished setup. The game is ready already and stays so, whatever happens here."""
    note = slot / "tidied.txt"
    if note.exists():
        return
    print("Deleting what only the setup needed", flush=True)
    for old in slot.glob("tmp*"):  # an earlier clean-up was ended by force; whoever comes here holds the lock, so nobody uses them
        shutil.rmtree(old, ignore_errors=True)
    gone = tidy.build_files(slot, backend.revision(), lambda: starts(slot, command, compiler))
    if not gone:
        print("The files of the build stay, because the game did not start without them", flush=True)
    portable = args.data_dir / "cache/portable"
    if os.name == "nt" and Path(compiler).resolve().is_relative_to(portable):  # the tools of the start program, not a compiler of the system
        tidy.tools(portable, args.setup_dir / "downloads")
    try:
        note.write_text("done\n" if gone else "the files of the build are needed\n")
    except OSError:
        pass  # a full disk; the next start tries again


def runner_command(slot, info, image):
    return [str(slot / RUNNER), str(slot / "game" / info["program"]), "--disc", str(image), info["video"]]


def slot_for(base, elf):
    """The folder of the build that belongs to this game, this version and this compiler; None without a compiler."""
    compiler = shutil.which(os.environ.get("CXX", "clang++"))
    if not compiler:
        return None, None
    key = hashlib.sha256(elf)
    key.update(backend.revision().encode())
    said = subprocess.check_output([compiler, "--version"], stdin=subprocess.DEVNULL)
    # without the lines that name the compiler's own folder: moved together with it, a finished build stays valid
    key.update(b"\n".join(line.strip() for line in said.splitlines() if not line.startswith((b"InstalledDir:", b"Configuration file:"))))
    for name in ("build.py", "disc.py", "desktop.py", "linux_tools.py"):
        key.update((ROOT / "tools" / name).read_bytes())
    return base / key.hexdigest()[:20], compiler


def setup(args):
    base = args.setup_dir
    try:
        source = discs.Iso(args.disc)
        serial, program, elf = discs.identify(source)
    except ValueError as error:
        raise WrongDisc(error)
    if sys.platform == "linux":
        linux_tools.use(base)
    slot, compiler = slot_for(base, elf)
    info = {"program": program, "video": discs.EDITIONS[program]}
    image = args.disc
    if slot and installed(slot):
        print("Using the verified build", flush=True)
        if not args.direct:
            clean(args, slot, runner_command(slot, info, image), compiler)
        return slot, info, image, compiler
    if args.direct:
        raise RuntimeError("The game is not prepared yet, or its files changed; run --prepare")
    if os.environ.get("FAST_FURIOUS_TOOLS") == "tidied":
        raise ToolsGone
    if sys.platform == "linux":
        linux_tools.provide(base, lambda part, text: progress(0.01 + 0.02 * part, text))
        slot, compiler = slot_for(base, elf)
    elif missing := [name for name, tool in (("Clang (clang++)", compiler), ("CMake", shutil.which("cmake")), ("Ninja", shutil.which("ninja"))) if not tool]:
        raise RuntimeError(f"This system lacks {', '.join(missing)}. The setup needs them to compile the game; the README says how to install them")
    progress(0.03, f"Reading {TITLE} {serial}")
    discs.prepare(source, slot / "game")
    (slot / "ready.json").unlink(missing_ok=True)
    (slot / "tidied.txt").unlink(missing_ok=True)
    for rest in ("spare", "spent"):
        shutil.rmtree(slot / rest, ignore_errors=True)
    progress(0.04, "Translating the game")
    with together.started([sys.executable, "-I", "-X", "utf8", "-B", ROOT / "tools/build.py", "--work", slot, "--downloads", base / "downloads", "--jobs", str(args.jobs),
                           "--cxx", compiler, "--cpu", args.cpu], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace") as build:
        shown = 0.0
        for line in build.stdout:
            step = re.match(r"\[(\d+)/(\d+)\] ", line)
            if not step:
                print(line, end="", flush=True)
            elif int(step[2]) > 80 and int(step[1]) / int(step[2]) >= shown + 0.01:  # the runner, not the small translator
                shown = int(step[1]) / int(step[2])
                progress(0.05 + 0.68 * shown, f"Compiling the game, {step[1]} of {step[2]}")
    if build.returncode:
        raise RuntimeError("The game could not be built; the messages above say why")
    for rest in (slot / "vu").glob("*"):  # finished libraries of an interrupted setup stay; the runner moves each into place when it is whole
        if rest.is_dir():
            shutil.rmtree(rest, ignore_errors=True)
        elif rest.suffix != LIB:
            rest.unlink(missing_ok=True)
    warm_or_say(slot, runner_command(slot, info, image), compiler, slot / "game" / program)
    if args.api != "software":
        warm_card(slot, runner_command(slot, info, image), compiler, args.api)
    files = [slot / RUNNER, slot / "game" / program, *(slot / "build").glob("*.dll"), *(slot / "vu").glob("*" + LIB)]
    part = slot / "ready.part"
    part.write_text(json.dumps({f.relative_to(slot).as_posix(): digest(f) for f in files}, indent=2))
    part.replace(slot / "ready.json")
    for old in base.glob("*/ready.json"):  # an update leaves the former build unused
        if old.parent != slot and re.fullmatch("[0-9a-f]{20}", old.parent.name):
            shutil.rmtree(old.parent, ignore_errors=True)
    clean(args, slot, runner_command(slot, info, image), compiler)
    return slot, info, image, compiler


def play(args, slot, info, image, compiler):
    data = args.data_dir
    (data / "logs").mkdir(parents=True, exist_ok=True)
    env = environment(slot, compiler, args.api)
    env.update(PS2_KEYS=str(data / "keys.ini"), PS2_PAD_PROFILE=args.controls, PS2_PAD_LIST=str(PAD_LIST))
    if args.size:
        env["PS2_WINDOW_SIZE"] = args.size
    if args.presentation == "sdl":
        env["PS2_SDL_RENDERER"] = "1"
    if args.vsync:
        env.update(PS2_PRESENT_MODE="fifo" if args.vsync == "on" else "immediate", SDL_RENDER_VSYNC="1" if args.vsync == "on" else "0")
    if args.scale == "low-spec":
        env.update(PS2_AUTO_SCALE="0", PS2_SCALE="1", PS2_NO_VU_THREAD="1", PS2_HW_CHECK_THREADS="0", PS2_VU_LIVE_JOBS="1")
    elif args.scale:
        env.update(PS2_SCALE="2" if args.scale == "auto" else args.scale, PS2_AUTO_SCALE="1" if args.scale == "auto" else "0")
    command = [*runner_command(slot, info, image), "--game-dir", str(data), "--quick-dir", str(data),
               "--fullscreen" if args.fullscreen else "--window"]
    if not args.no_card:
        command += ["--memcard", str(data / CARD)]
    if args.frames:
        command += ["--frames", str(args.frames), "--no-record"]
    log = data / "logs" / (time.strftime("%Y%m%d-%H%M%S") + f"-{os.getpid()}.log")
    print(f"Session log: {log}", flush=True)
    with log.open("wb") as stream:
        code = subprocess.run(command, env=env, cwd=data, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT).returncode
    if code:
        raise RuntimeError(f"The game ended with an error ({code}); see {log}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--disc", type=Path, required=True, help="your disc image (.iso)")
    p.add_argument("--data-dir", type=Path, default=Path(os.environ.get(DATA, ROOT / "local/player")), help="memory card, keys, quick saves, logs")
    p.add_argument("--setup-dir", type=Path, help="the compiled game; default: cache/setup in the data folder")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--inspect-disc", action="store_true", help="only check the disc image")
    mode.add_argument("--prepare", action="store_true", help="set the game up without starting it")
    mode.add_argument("--direct", action="store_true", help="start a prepared game; never build")
    p.add_argument("--jobs", type=int, default=compile_jobs(), help="compile jobs at the same time")
    p.add_argument("--cpu", choices=("auto", "avx2", "sse4.1", "sse2"), default="auto")
    p.add_argument("--api", choices=("auto", "vulkan", "dx12", "software"), default="auto")
    p.add_argument("--presentation", choices=("standard", "sdl"), default="standard")
    p.add_argument("--controls", choices=("classic", "racing-triggers", "wheel"), default="classic")
    p.add_argument("--scale", choices=("auto", "1", "2", "3", "4", "low-spec"), help="default: the choice in the F1 menu")
    p.add_argument("--size", metavar="WIDTHxHEIGHT")
    p.add_argument("--fullscreen", action="store_true")
    p.add_argument("--vsync", choices=("on", "off"))
    p.add_argument("--no-card", action="store_true")
    p.add_argument("--frames", type=int, help="stop after this many frames")
    args = p.parse_args()
    size = re.fullmatch(r"(\d{3,4})x(\d{3,4})", args.size) if args.size else None
    if args.size and not (size and 320 <= int(size[1]) <= 7680 and 240 <= int(size[2]) <= 4320):
        p.error("--size takes a window size such as 1280x960")
    if args.jobs < 1 or (args.frames is not None and args.frames < 1):
        p.error("--jobs and --frames take positive numbers")
    args.disc = args.disc.resolve(strict=True)
    if args.inspect_disc:
        print(discs.identify(discs.Iso(args.disc))[0])
        return
    args.data_dir = args.data_dir.resolve()
    args.setup_dir = (args.setup_dir or args.data_dir / "cache/setup").resolve()
    if os.name != "nt" and DATA in os.environ and "--data-dir" not in sys.argv:  # on Windows the start program has said it
        print(f"The game's files are in {args.data_dir}", flush=True)
    with locked(args.setup_dir):
        if args.direct:
            ready = setup(args)
        else:
            with Log(args.data_dir / "logs" / time.strftime("setup-%Y%m%d-%H%M%S.log")):
                ready = setup(args)
        if not args.prepare:
            play(args, *ready)


if __name__ == "__main__":
    try:
        main()
    except ToolsGone:
        sys.exit(NEED_TOOLS)
    except WrongDisc as error:
        if "--prepare" in sys.argv:
            print(f"wrong-input game {error}", flush=True)
        sys.exit(f"{TITLE}: Error: {error}")
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"{TITLE}: Error: {error}")
