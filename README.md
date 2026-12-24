# The Fast and the Furious Recomp

An independent port of *The Fast and the Furious* (Eutechnyx, 2006) for
PlayStation 2. It translates the game on your computer from your own disc and
runs it in a window. It works with the US disc, `SLUS-21449`.

**There is no release and no download yet.** In automated tests on Linux the
first Career race was won, its result saved and a part bought. Nobody has
played it by hand, and Windows and macOS are untested. See
[what has been observed](docs/STATUS.md) and [open checks](docs/ACCEPTANCE.md).

No game data is included. You need an `.iso` image of your own disc. The tests
used a repacked US disc whose English program differs from the original one in
two bytes, the names of a file it opens. The setup accepts both programs; the
original disc itself has not been tested.

## Playing

This is how it will work once there are packages.

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `FastFurious-Windows-x64.exe`, or the Easy Setup ZIP for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `FastFurious-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+, Clang, CMake, Ninja, curl, SDL2 development files |
| macOS 15, Apple Silicon | `FastFurious-macOS-arm64.dmg` | the same, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

Start it and choose your disc image. The first start builds the game and plays
the first race unseen, so that less has to be compiled while you play. Later
starts go straight to the game. Memory card, keys, quick saves and logs are
kept in the data folder: `%LOCALAPPDATA%\FastFuriousRecomp`,
`~/.local/share/FastFuriousRecomp` or
`~/Library/Application Support/FastFuriousRecomp`.

- **F1**, or Select and Start together, opens the menu: quick saves, picture,
  resolution, keys, quit.
- `--controls racing-triggers` puts accelerator and brake on the triggers and
  leaves the buttons free.
- `--help` lists every option.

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
- [AntAir267's paused port](https://github.com/AntAir267/fast-and-furious-ps2-recompiled)
  (The Unlicense): notes on the US disc. No code is used from it.
- Achievements use [rcheevos](https://github.com/RetroAchievements/rcheevos)
  (MIT), which comes with the runtime.

Unofficial fan project, unaffiliated with Sony Interactive Entertainment,
Eutechnyx, Namco or Universal.
