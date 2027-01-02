# The Fast and the Furious Recomp

An independent port of *The Fast and the Furious* (Eutechnyx, 2006) for
PlayStation 2. It translates the game on your computer from your own disc and
runs it in a window. It works with the US disc, `SLUS-21449`.

**Early version, hardly played by hand.** In automated tests on Linux the
first Career race was won from power-on, its result saved, and a car and a part
bought. One player reports that it runs well. Sound, films, controllers and a
Mac still need someone to look and listen. See
[what has been observed](docs/STATUS.md) and [open checks](docs/ACCEPTANCE.md).

No game data is included. You need an `.iso` image of your own disc. Only a
repacked US disc was available for the tests. Its English program differs from
the original one in two bytes, the names of a file it opens. The setup accepts
both programs; the original disc itself has not been tried.

## Download

Get the newest version from the [releases page](https://github.com/PipeKnight/the-fast-and-the-furious/releases). [What is new in 1.0.4](docs/RELEASE-1.0.4.md).
The setup also works on Linux systems without build tools and is meant for SteamOS too, which I could not try.

The game needs a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal.
On Windows, Intel graphics of the 4th Core generation (2013, such as HD
Graphics 4400) and older have neither. From 1.0.0 on, the processor draws the
picture there, which is too slow to play.

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `FastFurious-Windows-x64.exe`, or the Easy Setup ZIP for RecompLauncher | nothing; the first start downloads the build tools, about 260 MB |
| Linux x64 | `FastFurious-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15 or later, Apple Silicon | `FastFurious-macOS-arm64.dmg` | Python 3.10+, Clang, CMake, Ninja and SDL2, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

## Playing

Start the program and choose your disc image. On Windows, from 1.0.4 on, a start
window also has full screen, resolution, VSync, controls and Direct3D 12 or
Vulkan. "As set in the F1 menu" leaves a choice to the game's own menu. Switched
off, the window comes back with `--settings` or Ctrl held at the start.

The first start builds the game
and plays the first race unseen, so that less has to be compiled while you
play. That took 14 to 33 minutes on four busy processor cores. Later starts go
straight to the game. If something fails, the newest file in the folder `logs`
says why.

A Linux system without Clang, CMake, Ninja and the SDL2 development files,
such as SteamOS, downloads 320 MB of build tools into the data folder. They
take 1.5 GB there and change nothing in the system.

- **Keyboard:** W A S D or the arrow keys drive and move through the menus, Space
  is the handbrake, left Shift or N nitrous, E and Q change gears, C looks back,
  Enter chooses, Esc pauses and goes back.
- **F1**, or Select and Start together, opens the menu: quick saves, picture,
  resolution, display settings, keys, quit.
- **Display settings** in F1, from 1.0.3 on: full screen, window size, VSync, less
  input lag and the pictures a second in a corner. A change counts at once and, but
  for full screen, is kept in `keys.ini`. With VSync off a picture does not wait for the screen, so it
  may tear. *Strict* is there where a system has two ways of waiting: take it if the
  picture tears with VSync on, at the price of some more delay. *Less input lag* lets no picture wait to be drawn; it can cost speed
  on slow PCs. `--vsync on` or `off` at the start wins over the menu.
- `--controls racing-triggers` puts accelerator and brake on the triggers and
  leaves the buttons free.
- Controllers are known by their model, from 1.0.0 on many more of them through
  the community's list. One that is not known joins when you press a button on
  it. If its buttons are in the wrong places, F1, Change keys
  swaps them. If a pad has an X-input mode, that one is always known.
- `--help` lists every option.

**The data folder** holds everything of the game: memory card, keys, quick
saves, logs, the compiler and the compiled game. On Windows it takes about
0.5 GB after the setup, which needs 2.5 GB free while it runs. Deleting it
removes the game. The program says at the start where it is.

- **Windows, from 1.0.2 on:** the first start asks for the folder, shows the free
  space of the drive and suggests `FastFuriousRecomp` beside the program. If you
  have played an older version, its folder stays in use:
  `%LOCALAPPDATA%\FastFuriousRecomp`. To move it, hold Shift while you start the
  program, or start it with `--move`. A small file `FastFuriousRecomp.txt` in
  `%LOCALAPPDATA%` only notes the folder, so that a newer program finds it.
  `--where` lists where everything is.
- **Linux:** `~/.local/share/FastFuriousRecomp`.
- **macOS:** `~/Library/Application Support/FastFuriousRecomp`.
- **RecompLauncher** keeps it in `recompdata` inside the game's folder.

On Linux and macOS, `FAST_FURIOUS_DATA` or `--data-dir` names another folder.
Graphics drivers keep their own stores of finished graphics programs elsewhere.

**Speed.** The game needs 60 pictures a second. Measured in the first race on
slow processor cores (efficiency cores of an i5-13500) with a strong graphics
card (RTX 4000 SFF Ada), pictures a second without the speed limit:

| Cores | 1x | 2x | 3x | 4x |
|---|---|---|---|---|
| 2 | 73 | 61 | 49 | 37 |
| 4 | 108 | 100 | 60 | 41 |
| 8 | 114 | 105 | 60 | 41 |

3x and 4x need a very strong graphics card: this one works about 13 and 19 ms on a picture there, and 60 pictures a
second leave 16.7. The 3x and 4x figures are probably too low, because the virtual screen of this test slowed the game
down there. Weaker graphics cards have not been measured.
These figures are from Linux. On Windows and macOS one thread does the drawing work that Linux spreads over three, so slow
processor cores probably reach less there, above all from 2x on.

**Slow computers.** From 0.1.1 on, when the computer stays too slow for three
seconds, the game leaves out pictures instead of running in slow motion, as
long as that helps clearly. Game and sound go on in full, and the log counts
the pictures. To turn this off, put a text file named `switches.txt` with the
line `PS2_SKIP_PICTURES=0` into the data folder, next to `keys.ini`.

## Developing (Linux)

Python 3.10+, CMake, Ninja, curl, Git, SDL2 development files and Clang 18.

```sh
python3 tools/disc.py IMAGE.iso --list
python3 tools/build.py --disc IMAGE.iso
python3 tools/probe.py boot --disc IMAGE.iso --frames 600 --every 60
python3 tools/probe.py race --disc IMAGE.iso --new-card --route routes/first-race.txt --frames 6980 --every 40
python3 -m unittest discover -s tests
python3 tools/package.py   # packages for this system, in local/packages
```

`probe.py` runs without a window, writes the pictures, their SHA-256 list and
the log to `local/runs/<name>`, and fails if the program stops early or
reaches code that was not translated. The image, the translated code, saves and
captures stay in `local/` and out of Git.

## Credits

- [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp/tree/157e1781de61c1b338986a8f6350024838c048f1)
  by exoteric33: translator and runtime, with the [patch stack](patches/order.txt)
  shared with PipeKnight's other PS2 racing ports.
  The `upstream-*.patch` files bring in later MIT commits by ripsnort,
  exoteric33, Stilgear and AsuraSerph; each file names its commits.
  `programs-later.patch` follows exoteric33's way to keep the window answering
  while graphics programs are built (`3f20af64`, `38160817`, MIT).
  `strict-vsync.patch` and `screen-awake.patch` are from ps2nr, my own engine, the first
  with one line put right. `test-driver.patch` is from my Enthusia port and
  `test-driver-pad2.patch` from Rumble Racing; they and `test-driver-more.patch` let a
  test lead the game and do nothing in play.
  `auto-compiling.patch` is from my TOCA Race Driver 3 port (`61414bf`) by way of
  my WRC II Extreme port.
  `alarm-cancel.patch` follows a finding and its correction by João Alano in
  [gt4-staticrecomp](https://github.com/moesuito/gt4-staticrecomp) (`3254ddb`,
  MIT).
  `dxc-cache.patch` writes down a few interfaces from `dxcapi.h` of Microsoft's
  [DirectXShaderCompiler](https://github.com/microsoft/DirectXShaderCompiler)
  (University of Illinois Open Source License).
- [AntAir267's paused port](https://github.com/AntAir267/fast-and-furious-ps2-recompiled)
  (The Unlicense): notes on the US disc. AntAir267 also found the table of the
  13 small vector routines that the game swaps in while it runs (issue 1 here),
  so that the setup can prepare all of them. No code is used from the port.
- The build tools for Linux systems without any come from
  [conda-forge](https://conda-forge.org) and are installed with
  [micromamba](https://github.com/mamba-org/mamba). They are downloaded to the
  player's computer and are not part of this project's files; each package
  keeps its own licence.
- The button layouts of controllers that SDL does not know come from the
  community's [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB)
  at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged, under the
  [zlib licence](third_party/gamecontrollerdb/LICENSE).
- Achievements use [rcheevos](https://github.com/RetroAchievements/rcheevos)
  (MIT), which comes with the runtime.

Unofficial fan project, unaffiliated with Sony Interactive Entertainment,
Eutechnyx, Namco or Universal.

The icon is the game's official cover art. It belongs to its owners, Universal and Bandai Namco, and is
[not covered by the MIT licence](packaging/ICON.md).
