# The Fast and the Furious — static recompilation

Early development of an unofficial port of The Fast and the Furious for
PlayStation 2 (Eutechnyx, 2006). There is no download. So far it
runs the first Career race in automated tests; nobody has played it by hand. See [what has been observed](docs/STATUS.md) and
[open checks](docs/ACCEPTANCE.md).

You need your own disc image. The game's program is translated to C++ on your
computer; the image, the translated code, saves and captures stay in `local/`
and out of Git.

## Developer build (Linux)

Python 3.10+, CMake, Ninja, curl, Git, SDL2 development files and Clang 18.

```sh
python3 tools/disc.py IMAGE.iso --list
python3 tools/build.py --disc IMAGE.iso
python3 tools/probe.py boot --disc IMAGE.iso --frames 600 --every 60
python3 tools/probe.py race --disc IMAGE.iso --new-card --route routes/first-race.txt --frames 6980 --every 40
```

`probe.py` runs without a window, writes the pictures, their SHA-256 list and
the log to `local/runs/<name>`, and fails if the program stops early or
reaches code that was not translated.

## Credits

- [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp/tree/157e1781de61c1b338986a8f6350024838c048f1)
  by exoteric33: translator and runtime, with the [patch stack](patches/order.txt)
  shared with PipeKnight's other PS2 racing ports.
  The `upstream-*.patch` files bring in later MIT commits by ripsnort,
  exoteric33, Stilgear and AsuraSerph; each file names its commits.
- [AntAir267's paused port](https://github.com/AntAir267/fast-and-furious-ps2-recompiled)
  (The Unlicense): notes on the US disc. No code is used from it.

Unofficial fan project, unaffiliated with Sony Interactive Entertainment,
Eutechnyx, Namco or Universal.
