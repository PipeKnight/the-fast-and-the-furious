# The Fast and the Furious Recomp

## Building with ps2nr

This checkout uses [PipeKnight/ps2nr](https://github.com/PipeKnight/ps2nr)
at `ddd3c2110cc079006f69af309e74f1ad96fc8ba4`. Clone it beside this repository or set
`PIPEKNIGHT_PS2_SOURCE` to the checkout. Setup exports the game profile and verifies its
SHA-256 offline. `patches/` records the original changes; the ps2nr profile replaces
that patch series. The migration is still undergoing gameplay and platform checks.
The release information below describes the earlier public builds.
The Packages workflow builds on relevant pushes to `main`. To prepare a release,
run it on `main` with the version in `tools/package.py`. Select **publish** only
to create the GitHub Release after verification. Credit to PipeKnight, Samir Nuri and exoteric33
for the MIT runtime and adaptations (see `LICENSE` and `patches/LICENSE`).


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

The current version is [0.1.2](https://github.com/PipeKnight/the-fast-and-the-furious/releases/tag/v0.1.2). Its setup also works on Linux
systems without build tools and is meant for SteamOS too, which I could not try; [what is new](docs/RELEASE-0.1.2.md).

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `FastFurious-Windows-x64.exe`, or the Easy Setup ZIP for RecompLauncher | nothing; the first start downloads the build tools, about 260 MB |
| Linux x64 | `FastFurious-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15 or later, Apple Silicon | `FastFurious-macOS-arm64.dmg` | Python 3.10+, Clang, CMake, Ninja and SDL2, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

## Playing

Start the program and choose your disc image. The first start builds the game
and plays the first race unseen, so that less has to be compiled while you
play. That took 14 to 33 minutes on four busy processor cores. Later starts go
straight to the game. If something fails, the newest file in the folder `logs`
says why.

A Linux system without Clang, CMake, Ninja and the SDL2 development files,
such as SteamOS, downloads 320 MB of build tools into the data folder. They
take 1.5 GB there and change nothing in the system.

- **F1**, or Select and Start together, opens the menu: quick saves, picture,
  resolution, keys, quit.
- `--controls racing-triggers` puts accelerator and brake on the triggers and
  leaves the buttons free.
- From 0.1.3 on, a controller that is not known by its model joins when you
  press a button on it. If its buttons are in the wrong places, F1, Change keys
  swaps them. If a pad has an X-input mode, that one is always known.
- `--help` lists every option.

Memory card, keys, quick saves and logs are kept in the data folder:
`%LOCALAPPDATA%\FastFuriousRecomp`, `~/.local/share/FastFuriousRecomp` or
`~/Library/Application Support/FastFuriousRecomp`.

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

- [ps2nr](https://github.com/PipeKnight/ps2nr) adapts the original ps2-native-recomp
  by exoteric33: translator and runtime, with the [patch stack](patches/order.txt)
  shared with PipeKnight's other PS2 racing ports.
  The `upstream-*.patch` files bring in later MIT commits by ripsnort,
  exoteric33, Stilgear and AsuraSerph; each file names its commits.
- [AntAir267's paused port](https://github.com/AntAir267/fast-and-furious-ps2-recompiled)
  (The Unlicense): notes on the US disc. AntAir267 also found the table of the
  13 small vector routines that the game swaps in while it runs (issue 1 here),
  so that the setup can prepare all of them. No code is used from the port.
- The build tools for Linux systems without any come from
  [conda-forge](https://conda-forge.org) and are installed with
  [micromamba](https://github.com/mamba-org/mamba). They are downloaded to the
  player's computer and are not part of this project's files; each package
  keeps its own licence.
- Achievements use [rcheevos](https://github.com/RetroAchievements/rcheevos)
  (MIT), which comes with the runtime.

Unofficial fan project, unaffiliated with Sony Interactive Entertainment,
Eutechnyx, Namco or Universal.

The icon is the game's official cover art. It belongs to its owners, Universal and Bandai Namco, and is
[not covered by the MIT licence](packaging/ICON.md).
