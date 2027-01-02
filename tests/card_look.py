"""A look at the game on a real graphics card, without questions and without anybody at the keyboard: films, an old quick save and a drive in a window, the
pause menu, Auto while programs are compiled; with --all a saved profile, a slow disc and Vulkan too. Nothing of it is part of a package.

  card_look.py both  DATA --disc ISO --exe EXE --state OLD.state --card CARD.ps2 --out NEW_FOLDER --until 10:54   setup, look, then the new folder DATA is deleted
  card_look.py setup DATA --disc ISO --exe FastFurious-Windows-x64.exe [--wrong FILE ...]   the finished Windows program sets the game up in the new folder DATA
  card_look.py look  DATA --disc ISO --state OLD.state --card CARD.ps2 --out NEW_FOLDER     about five minutes

It stops by itself at --until and when the drive has less than --free-gb left. Everything that is written goes into DATA and the new folder. The window comes to the front when a part starts; no key or mouse is used, but what somebody types
or presses on a controller meanwhile reaches the game and spoils the run. The sound is off without --sound. Every 250th picture is read back from the card, which
makes that one picture longer. The presses are given to the game by the number of the picture. A part that runs too long is ended, and every part ends with this program. Only pictures of the
game's own window are taken. result.txt says what was seen; the pictures have to be looked at by somebody."""
import argparse
import contextlib
import ctypes
import datetime
import os
from pathlib import Path
import re
import shutil
import statistics
import struct
import subprocess
import sys
import threading
import time
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import desktop  # noqa: E402
import together  # noqa: E402

WINDOWS = os.name == "nt"
LOW = {"creationflags": 0x4000} if WINDOWS else {}  # below normal: whoever uses the computer goes first
PARTS = ("films", "drive", "auto", "profile", "slow-disc", "vulkan")
HOLD = ["6760:cross:1700", "7000:r1:240", "7700:left:20", "7790:right:20"]  # a quick save of picture 6737, in the first race
DRIVE = [*HOLD, "8020:square:100", "8180:start:8", "8300:start:8"]  # before the finish at about 8640: gas, nitrous, steering, brake, pause menu and out of it


def seconds_until(clock, now=None):
    now = now or datetime.datetime.now()
    hour, minute = map(int, clock.split(":"))
    return (now.replace(hour=hour, minute=minute, second=0, microsecond=0) - now).total_seconds()


def reason_to_stop(args):
    if time.monotonic() >= args.end:
        return "the time is used up"
    free = shutil.disk_usage(args.data if args.data.exists() else args.data.parent).free / 2 ** 30
    return f"only {free:.1f} GB are free" if free < args.free_gb else None


@contextlib.contextmanager
def guarded(args, part):
    """Ends the program PART when there is a reason to stop. Gives a list that then holds the reason."""
    why, over = [], threading.Event()

    def watch():
        while not over.wait(2):
            if part.poll() is None and (reason := reason_to_stop(args)):
                why.append(reason)
                part.kill()
                return
    thread = threading.Thread(target=watch, daemon=True)
    thread.start()
    try:
        yield why
    finally:
        over.set()
        thread.join()


def png(path, width, height, rgb):
    def part(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
    rows = b"".join(b"\0" + rgb[y * width * 3:(y + 1) * width * 3] for y in range(height))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(rows, 6)) + part(b"IEND", b""))


def channels(width, height, data, size, order):
    """Every pixel's three colours out of SIZE bytes, ORDER says where red, green and blue are."""
    rgb = bytearray(width * height * 3)
    for to, at in enumerate(order):
        rgb[to::3] = data[at::size]
    return bytes(rgb)


def small(width, height, rgb, by):
    w, h = width // by, height // by
    out = bytearray()
    for y in range(h):
        row, line = rgb[y * by * width * 3:(y * by + 1) * width * 3], bytearray(w * 3)
        for c in range(3):
            line[c::3] = row[c::3 * by][:w]
        out += line
    return w, h, bytes(out)


def sheet(path, pictures, across=6):
    if not pictures:
        return
    w, h = max(p[0] for p in pictures), max(p[1] for p in pictures)
    rows = []
    for first in range(0, len(pictures), across):
        line = pictures[first:first + across]
        for y in range(h):
            rows.append(b"".join((p[2][y * p[0] * 3:(y + 1) * p[0] * 3] if y < p[1] else b"").ljust(w * 3, b"\0") + b"\xff" * 12 for p in line).ljust((w + 4) * 3 * across, b"\xff"))
        rows.append(b"\xff" * (w + 4) * 3 * across)
    png(path, (w + 4) * across, len(rows), b"".join(rows))


def read_ppm(path):
    head = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", data := path.read_bytes())
    return int(head[1]), int(head[2]), data[head.end():]


def window_picture(pid):
    """What the window of this program shows, also when something lies over it. None without a window."""
    user, gdi, found = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32"), []
    handle = ctypes.c_void_p
    each = ctypes.WINFUNCTYPE(ctypes.c_bool, handle, handle)
    for function in (user.GetDC, gdi.CreateCompatibleDC, gdi.CreateCompatibleBitmap, gdi.SelectObject):
        function.restype = handle

    def look(window, _):
        owner = ctypes.c_uint32()
        user.GetWindowThreadProcessId(handle(window), ctypes.byref(owner))
        if owner.value == pid and user.IsWindowVisible(handle(window)):
            found.append(window)
        return True
    user.EnumWindows(each(look), None)
    if not found:
        return None
    size = (ctypes.c_long * 4)()
    user.GetClientRect(handle(found[0]), size)
    width, height = size[2], size[3]
    if width < 16 or height < 16:
        return None
    screen = user.GetDC(None)
    paper, bitmap = gdi.CreateCompatibleDC(handle(screen)), gdi.CreateCompatibleBitmap(handle(screen), width, height)
    before = gdi.SelectObject(handle(paper), handle(bitmap))
    user.PrintWindow(handle(found[0]), handle(paper), 3)  # PW_CLIENTONLY | PW_RENDERFULLCONTENT
    gdi.SelectObject(handle(paper), handle(before))
    data, head = ctypes.create_string_buffer(width * height * 4), struct.pack("<IiiHHIIiiII", 40, width, -height, 1, 32, 0, 0, 0, 0, 0, 0)
    gdi.GetDIBits(handle(paper), handle(bitmap), 0, height, data, ctypes.create_string_buffer(head, len(head) + 16), 0)
    gdi.DeleteObject(handle(bitmap))
    gdi.DeleteDC(handle(paper))
    user.ReleaseDC(None, handle(screen))
    return width, height, channels(width, height, data.raw, 4, (2, 1, 0))


def setup(args):
    """The finished program with the real disc: known, others refused, whole setup."""
    args.data.mkdir(parents=True)
    temp = args.data / "temp"
    temp.mkdir()
    env = {**os.environ, "TEMP": str(temp), "TMP": str(temp)}
    log = args.data / "card-look-setup.txt"
    with log.open("w", encoding="utf-8") as out:
        def say(text):
            print(text, flush=True)
            print(text, file=out, flush=True)

        def run(*options, limit=600):
            return subprocess.run([args.exe, *map(str, options)], env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=limit, **LOW)
        known = run("--inspect-disc", "--disc", args.disc)
        say(f"{'ok    ' if known.stdout.strip() == 'SLUS-21449' else 'FAILED'} the program knows the disc: {known.stdout.strip()}")
        for wrong in args.wrong:
            done = run("--inspect-disc", "--disc", wrong)
            say(f"{'ok    ' if done.returncode else 'FAILED'} another file is refused: {(done.stdout + done.stderr).strip()[-160:]}")
        since, last = time.monotonic(), ""
        with together.started([str(args.exe), "--prepare", "--disc", str(args.disc), "--data-dir", str(args.data), "--jobs", str(args.jobs)], env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", **LOW) as part, guarded(args, part) as why:
            for line in part.stdout:
                last = line.strip() or last
                print(f"{time.monotonic() - since:6.0f} s {line.rstrip()}", file=out, flush=True)
                if line.startswith("progress") or "ready" in line:
                    print(f"{time.monotonic() - since:6.0f} s {line.rstrip()}", flush=True)
            part.wait()
        ready = list(args.data.glob("cache/setup/*/ready.json"))
        good = part.returncode == 0 and len(ready) == 1
        say(f"{'ok    ' if good else 'FAILED'} the setup took {(time.monotonic() - since) / 60:.0f} minutes, exit {part.returncode}{''.join(', ended: ' + w for w in why)}, last line: {last}")
        say(f"       the data folder holds {sum(f.stat().st_size for f in args.data.rglob('*') if f.is_file()) / 1e6:.0f} MB now")
    shutil.rmtree(temp, ignore_errors=True)
    return good


class Look:
    def __init__(self, args):
        self.parts = args.only or (PARTS if args.all else PARTS[:3])
        self.args, self.slot, self.good, self.end = args, next(args.data.glob("cache/setup/*/ready.json")).parent, True, args.end
        portable = args.data / "cache/portable"
        if WINDOWS:
            os.environ["PATH"] = os.pathsep.join([*(str(portable / sub) for sub in ("llvm-mingw/bin", "ninja", "python")), os.environ["PATH"]])
        self.compiler = shutil.which(os.environ.get("CXX", "clang++"))
        info = next((name, desktop.discs.EDITIONS[name]) for name in desktop.discs.EDITIONS if (self.slot / "game" / name).is_file())
        self.command = desktop.runner_command(self.slot, {"program": info[0], "video": info[1]}, args.disc)
        self.out = (args.out / "result.txt").open("w", encoding="utf-8")

    def say(self, text):
        print(text, flush=True)
        print(text, file=self.out, flush=True)

    def check(self, right, text):
        self.good &= bool(right)
        self.say(f"  {'ok    ' if right else 'FAILED'} {text}")

    def part(self, name, what, first, last, *options, api="auto", empty=False, **more):
        """Pictures FIRST to LAST of the game in a window. Returns the log, or None when the time is used up."""
        if name not in self.parts:
            return None
        seconds = (last - first) / 60
        limit = min(seconds * self.args.patience + 60, self.end - time.monotonic())
        self.say(f"{name}: {what}")
        if (reason := reason_to_stop(self.args)) or limit < seconds + 20:
            self.check(False, f"not run: {reason or 'the time is used up'}")
            return None
        folder = self.args.out / name
        (folder / "frames").mkdir(parents=True)
        (folder / "vu").mkdir()
        if not empty:
            for library in (self.slot / "vu").glob("*" + desktop.LIB):
                shutil.copy(library, folder / "vu")
        env = desktop.environment(self.slot, self.compiler, self.args.api if api == "auto" else api)
        env.update(PS2_VU_LIVE=str(folder / "vu"), PS2_KEYS=str(folder / "keys.ini"), PS2_FRAME_LOG=str(folder / "frames.txt"), PS2_HITCH_LOG="100", PS2_WINDOW_SIZE="960x720",
                   PS2_PAD_LIST=str(desktop.PAD_LIST), **({} if self.args.sound else {"SDL_AUDIODRIVER": "dummy"}), **more)
        if self.args.software_card:
            env["PS2_GPU_SOFTWARE_ADAPTER"] = "1"
        if self.args.draw_every > 1:
            env["PS2_TEST_DRAW_EVERY"] = str(self.args.draw_every)
        shutil.copy(self.args.card, folder / "card.ps2")
        presses = [x for press in options for x in (("--press", press) if re.fullmatch(r"\d+:\w+:\d+", press) else (press,))]
        command = [*self.command, "--window", "--no-record", "--game-dir", str(folder), "--quick-dir", str(folder), "--misses", str(folder / "misses.txt"), "--memcard", str(folder / "card.ps2"),
                   "--frames", str(last), "--frames-dir", str(folder / "frames"), "--frame-every", "250", *presses]
        shots, since, ended = [], time.monotonic(), "by itself"
        with (folder / "log.txt").open("wb") as stream, together.started(command, env=env, cwd=folder, stdout=stream, stderr=subprocess.STDOUT) as part, guarded(self.args, part) as why:
            while True:
                try:
                    status = part.wait(max(2.0, seconds / 11))
                    ended = "ended: " + why[0] if why else ended
                    break
                except subprocess.TimeoutExpired:
                    pass
                if WINDOWS and (shot := window_picture(part.pid)):
                    shots.append(shot)
                if time.monotonic() - since > limit:
                    ended, status = f"ended after {limit:.0f} s", None
                    break
        text = (folder / "log.txt").read_text(errors="replace")
        frames = sorted((folder / "frames").glob("*.ppm"))
        sheet(self.args.out / f"{name}-window.png", [small(*shot, 3) for shot in shots])
        sheet(self.args.out / f"{name}-game.png", [small(*picture, 2 if picture[0] < 1000 else 4) for picture in map(read_ppm, frames)])
        shutil.rmtree(folder / "frames")
        shutil.rmtree(folder / "vu", ignore_errors=True)
        self.check(status == 0 and f"stopped after {last} frames" in text and "frame limit reached" in text, f"{ended}, exit {status}, {time.monotonic() - since:.0f} s")
        self.check("[crash" not in text and not (folder / "misses.txt").exists(), "no crash and no missing code")
        card = re.search(r"^\[gpu\] .* on (?:Vulkan|Direct3D 12|Metal)$", text, re.M)
        self.check(card, card[0] if card else "no graphics card was used")
        rows = [line.split() for line in (folder / "frames.txt").read_text().splitlines()[1:]] if (folder / "frames.txt").exists() else []
        rows = [list(map(float, row)) for row in rows if len(row) == 9][120:]
        if rows:
            wall, chip = [row[1] for row in rows], [row[8] for row in rows]
            self.say(f"         {len(rows)} pictures, {1000 * len(rows) / sum(wall):.1f} a second, longer than 33 ms: {sum(x > 33 for x in wall)}, longest {max(wall):.0f} ms; "
                     f"the card needs {statistics.median(chip):.1f} ms (the middle one)")
        waits = re.findall(r"\[disc\] the game waited ([\d.]+) s", text)
        if waits:
            self.say(f"         waited for the disc {len(waits)} times over 0.25 s, longest {max(map(float, waits))} s")
        return text

    def run(self):
        state = ("--load-state", str(self.args.state))
        if self.args.exe and not self.args.only:  # as a launcher starts it
            self.say("start: the finished program, as RecompLauncher starts it, 600 pictures")
            try:
                sound = {} if self.args.sound else {"SDL_AUDIODRIVER": "dummy"}
                done = subprocess.run([str(self.args.exe), "--direct", "--disc", str(self.args.disc), "--data-dir", str(self.args.data), "--frames", "600", "--no-card"], stdin=subprocess.DEVNULL,
                                      capture_output=True, text=True, errors="replace", timeout=120, env={**os.environ, **sound})
                self.check(done.returncode == 0, f"exit {done.returncode} {(done.stdout + done.stderr).strip()[-200:]}")
            except subprocess.TimeoutExpired:
                self.check(False, "it did not end after two minutes")
        scale = self.args.short
        self.part("films", "from power-on through the films, no buttons", 0, 600 if scale else 7200 if self.args.all else 3600)
        text = self.part("drive", "an old quick save in the first race: gas, nitrous, steering, brake, pause menu", 6737, 7000 if scale else 8500, *state, *DRIVE)
        if text is not None:
            self.check("[state] loaded frame 6737" in text, "the old quick save is loaded")
        text = self.part("auto", "the same race with Auto and not one program compiled beforehand", 6737, 7000 if scale else 8500, *state, *HOLD, empty=True, PS2_SCALE="2", PS2_AUTO_SCALE="1")
        if text is not None:
            made = sum(int(n) for n in re.findall(r"\] (\d+) new vector programs compiled", text))
            self.check("Auto scale starts at 2x" in text and made, f"Auto starts at 2x, {made} programs are compiled while the game runs")
            self.check("Auto scale requested 1x" not in text, "Auto stays at 2x")
        load = [line.split("#")[0].strip() for line in (ROOT / "routes/load-profile.txt").read_text().splitlines()]
        self.part("profile", "from power-on, the saved profile from the memory card", 0, 600 if scale else 5400, *filter(None, load), "--rtc", "1798132891")
        self.part("slow-disc", "the films again, every tenth read of the disc 0.4 s slower", 0, 600 if scale else 5400, PS2_TEST_SLOW_DISC="400,10")
        if WINDOWS:
            self.part("vulkan", "the drive with Vulkan", 6737, 7000 if scale else 8400, *state, *HOLD, api="vulkan")
        self.say(("Everything that a program can see is right" if self.good else "SOMETHING FAILED, see above") + "; now look at the pictures: *-window.png is the window, *-game.png the game's own picture")
        return self.good


@contextlib.contextmanager
def screen(wanted):
    """A screen of its own, for a try on a Linux computer without one."""
    if not wanted:
        yield
        return
    with subprocess.Popen(["Xvfb", "-displayfd", "1", "-screen", "0", "1280x960x24", "-nolisten", "tcp", "-noreset"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as server:
        os.environ["DISPLAY"] = ":" + server.stdout.readline().strip()
        try:
            yield
        finally:
            server.terminate()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=("setup", "look", "both"))
    p.add_argument("data", type=Path, help="data folder of the game; setup makes it, look only reads the compiled game in it")
    p.add_argument("--disc", type=Path, required=True)
    p.add_argument("--exe", type=Path, help="the finished Windows program")
    p.add_argument("--wrong", type=Path, nargs="*", default=[], help="setup: files that have to be refused")
    p.add_argument("--jobs", type=int, default=6)
    p.add_argument("--state", type=Path, help="look: a quick save of picture 6737, made by an older version")
    p.add_argument("--card", type=Path, help="look: a memory card with one profile")
    p.add_argument("--out", type=Path, help="look: a new folder for the results")
    p.add_argument("--minutes", type=float, default=25, help="stop after so many minutes")
    p.add_argument("--patience", type=float, default=3, help="a part may take this many times as long as in the game, and a minute more")
    p.add_argument("--only", nargs="*", choices=PARTS, help="only these parts")
    p.add_argument("--all", action="store_true", help="the longer parts too")
    p.add_argument("--until", metavar="HH:MM", help="stop at this time of today")
    p.add_argument("--free-gb", type=float, default=35, help="stop when the drive of DATA has less left")
    p.add_argument("--api", choices=("auto", "dx12", "vulkan", "software"), default="auto", help="software draws without a card, much too slowly to play")
    p.add_argument("--sound", action="store_true")
    p.add_argument("--short", action="store_true", help="a few seconds of every part, to try this program itself")
    p.add_argument("--software-card", action="store_true", help="allow a made-up graphics card (a processor that draws)")
    p.add_argument("--draw-every", type=int, default=1, help="with --api software: draw only every so many pictures, a divisor of 250")
    p.add_argument("--own-screen", action="store_true", help="Linux: start Xvfb")
    args = p.parse_args()
    for name in ("data", "disc", "exe", "state", "card", "out"):
        if getattr(args, name):
            setattr(args, name, getattr(args, name).resolve())
    for needed in (args.disc, *args.wrong, *((args.exe,) if args.exe else ()), *((args.state, args.card) if args.what != "setup" else ())):
        if not needed or not needed.is_file():
            p.error(f"no such file: {needed}")
    args.end = time.monotonic() + min(60 * args.minutes, seconds_until(args.until) if args.until else 1e9)
    if args.what != "look" and not args.exe:
        p.error("the setup needs --exe")
    if args.what != "setup" and not args.out:
        p.error("the look needs --out")
    if reason := reason_to_stop(args):
        p.error(reason)
    good = True
    if args.what != "setup":
        args.out.mkdir(parents=True)
    made = args.what != "look" and not args.data.exists()
    try:
        if args.what != "look":
            good = setup(args)
        if args.what != "setup" and good:
            with screen(args.own_screen):
                good = Look(args).run()
    finally:
        if args.what == "both" and made:
            if (args.data / "card-look-setup.txt").is_file():
                shutil.copy(args.data / "card-look-setup.txt", args.out / "setup.txt")
            for _ in range(10):
                shutil.rmtree(args.data, ignore_errors=True)
                if not args.data.exists():
                    break
                time.sleep(1)
            print("DATA is deleted" if not args.data.exists() else f"DATA COULD NOT BE DELETED: {args.data}", flush=True)
    sys.exit(0 if good else 1)


if __name__ == "__main__":
    main()
