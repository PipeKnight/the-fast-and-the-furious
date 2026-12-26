The setup now works on Linux systems that come without build tools. SteamOS seems to be one, but I could not try a real one. If 0.1.1 already works for you, you do not need this version. The port needs your own **USA PS2 disc image of The Fast and the Furious (Eutechnyx, 2006, SLUS-21449)** as an `.iso`. No game files or BIOS are included.

I only had a repacked US image to test with, one that starts with a language menu. Its English program differs from the original one in two bytes, the names of a file it opens. The setup accepts both programs, but I have not been able to try the original disc.

### Changes since 0.1.1

- **SteamOS and other Linux systems without build tools:** the setup stopped at once because Clang was missing. It now downloads the build tools itself: 320 MB once, 1.5 GB in the game's data folder, nothing in the system. A broken download goes on where it stopped. Systems that have the tools use their own, as before.
- **When a setup fails:** the newest file in the folder `logs` now says why. On Linux, a start without RecompLauncher also shows a window with the error, on KDE too, and the disc can be chosen in a KDE window.
- **When a setup is ended early:** the game that it plays unseen ends with it. Before, it could go on for minutes if a launcher ended only the setup itself.
- **Little memory:** the setup compiles fewer files at the same time when less than 3 GB of memory is free.
- **Disc images in other forms**, such as `.chd` or `.bin`, get a message that says what to do.

**Coming from 0.1.0 or 0.1.1:** start the new version with the same ISO. It runs the setup once more, which takes as long as the first time. Memory card, keys, settings and quick saves stay.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.2/FastFurious-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.2/FastFurious-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.2/FastFurious-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.2/FastFurious-Linux-x64.tar.gz) and run `FastFurious/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.2/FastFurious-macOS-arm64.dmg) and copy FastFurious to Applications. The [macOS ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.2/FastFurious-macOS-arm64.zip) holds the same app for RecompLauncher. The app is ad-hoc signed.

Windows downloads its build tools on first use, about 260 MB, and so does Linux if the system lacks them. Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.2/README.md#download). The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.

Setup compiles the game locally and plays the first race unseen, so that less has to be compiled while you play. It took 14 to 33 minutes on four busy processor cores. Keep the ISO available for play.

### Driving

| | Controller | Keyboard |
| --- | --- | --- |
| Accelerate | Cross | Space |
| Brake, reverse | Square | B |
| Steer | D-pad or left stick | Arrow keys or A/D |
| Nitrous | R1 | F |
| Pause | Start | Escape |
| Quick menu | Select and Start together | F1 |

The quick menu holds quick saves, picture, resolution and keys. For analog triggers, launch with `--controls racing-triggers`. Wheel input is available with `--controls wheel`; I have not tried it in this game.

### Leaving out pictures

If you would rather see every picture, even in slow motion, make a text file named `switches.txt` with this one line:

```
PS2_SKIP_PICTURES=0
```

Put it into the data folder, next to `keys.ini`: `%LOCALAPPDATA%\FastFuriousRecomp` on Windows, `~/.local/share/FastFuriousRecomp` on Linux or `~/Library/Application Support/FastFuriousRecomp` on macOS. Delete the file to turn it on again. A lower resolution in the quick menu often helps more.

### What I tested

Test programs did this on a Linux server without a real screen, except where Windows is named:

- **The setup without build tools**, with only the programs of a published SteamOS package list in reach: the whole setup, then a start in a window on an NVIDIA card. It started, and the pictures up to the makers' logos look right.
- **The download** was tried in another of my ports with the same code: all files arrived with the right checksums, and it went on after a cut connection and after an early end of the setup. In this game the test took the same files from a copy.
- **A system with its own tools:** no build tools were downloaded, and the game drew the same 30 pictures over its first 3,000 frames as the build made with the downloaded tools.
- **The Windows EXE:** the one of 0.1.1 accepted the disc on Windows 11 and refused a wrong one; its launcher code is the same in this version. The setup itself has only run under Wine, with an earlier version.
- **The game itself:** its own code has not changed since 0.1.1. I tried that version in a window on the graphics card, after an update over 0.1.0: the old quick save loaded, the first race drove with nitrous and the pause menu, and the saved profile opened.
- With 0.1.0 a test program had won the first Career race from power-on, bought a car and a nitrous kit, and found the result, money and car again after a restart. I have not repeated that since.

### Known limits

- **A real SteamOS, its Gaming Mode and AMD Radeon cards are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- **I have not played it by hand.** One player reports that 0.1.0 runs well at 2× on a Core i7-12700K with a GeForce GTX 1080 Ti and slows down a little at 3×. Sound, films, controllers and a Mac still need someone to look and listen.
- I have not driven races after the first one, and I have not tried multiplayer.
- **Speed:** the race needs 60 pictures a second. On slow cores of an i5-13500 with an RTX 4000 SFF Ada it reached 73 at 1× and 61 at 2× with two cores, and 100 or more with four. 3× and 4× need a very strong graphics card. I have not measured weak ones. If the game is slow, choose 1× in the quick menu.
- New vector programs can still stutter on first use.
- The film before the race shows a faint grey strip below the picture while there are subtitles. I do not know yet whether the console shows it too.

If something goes wrong, open an issue with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

[Setup and options](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.2/README.md) · [What I observed](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.2/docs/ACCEPTANCE.md) · [Test by hand](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.2/docs/HAND-TEST.md)

The icon is the game's official cover art. It belongs to its owners, Universal and Bandai Namco, and is [not covered by the MIT licence](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.2/packaging/ICON.md).

I use AI coding tools to help implement and test the port.
