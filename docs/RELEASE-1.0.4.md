**Draft, not released.** Delete this block before the release, and move what was checked to "What I tested".

Still to check with the real disc:

- [ ] Films from power-on and the whole first race with a disc made slow, against the old way of reading: same pictures, sound, memory card and state. Done only with an earlier form of the reader.
- [ ] A whole setup: it shows "Preparing the vector programs, N of M" and "Playing the first race unseen, picture N of 9700", ends with 301 vector programs ready and leaves no pictures behind. Broken off in that step, it goes on.
- [ ] The first race to its end: sound and memory card as in 1.0.3.
- [ ] The finished AppImage over a folder of 1.0.3: memory card, keys and quick saves stay the same.
- [ ] The finished Windows EXE under Wine: the start window takes the real disc and refuses two other games and a file that is no disc; then the whole setup in a folder with an odd name.
- [ ] On a computer with a graphics card: films, an old quick save, driving, nitrous, pause and the saved profile in a window; Auto stays at 2x while programs are compiled.

Without the disc:

- [ ] The start window's own test on GitHub's Windows machine. "What I tested" names it already, but it has not run yet.

Also before the release: the link "What is new" in the README, and the files of the signed build on GitHub.

---

New on Windows: a **start window** for the disc image and the most important settings.

### Changes since 1.0.3

- **Windows: a start window.** Start the program without options, and it asks for the disc image, window or full screen, resolution, VSync, controls and Direct3D 12 or Vulkan. It remembers your choices. "As set in the F1 menu" leaves a setting to the game's own menu. Switched off, the window comes back when you hold Ctrl at the start, or with `--settings`. Starts from RecompLauncher and with options on the command line stay as they were.
- **Less stutter in places that you reach for the first time.** The setup now prepares the vector programs of the whole game, about 300 instead of 103, not only those of the first race. It takes some minutes longer.
- **Auto for the resolution no longer drops to 1x just because the game is compiling something.** It took that for a slow graphics card and stayed at 1x until you closed the game. Auto is in the new start window; elsewhere it is `--scale auto`.
- **A slow disk stops picture and sound less.** The ISO is now read beside the game and a little ahead of it, where the game reads on in a row, as in films. A hard disk that has to wake up can still hold the game once.
- **The setup waits for slow computers.** It used to stop preparing after an hour and left the rest for the game, which could stutter then. Now it goes on as long as something moves, and shows how far it is.
- **A setup that was closed while it prepared the vector programs keeps the finished ones** instead of beginning that step again.

**After the update the setup runs once more,** which takes at least as long as the first time. Keep the ISO at hand. Memory card, keys, settings and quick saves stay.

### Start here

The port needs your own **USA PS2 disc image of The Fast and the Furious (Eutechnyx, 2006, SLUS-21449)** as an `.iso`. No game files or BIOS are included.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.4/FastFurious-Windows-x64.exe), run it, choose the ISO and your settings in the start window, then a folder for the game's files. The setup needs 2.5 GB free. The [Easy Setup ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.4/FastFurious-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.4/FastFurious-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.4/FastFurious-Linux-x64.tar.gz) and run `FastFurious/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.4/FastFurious-macOS-arm64.dmg) and copy FastFurious to Applications. The [macOS ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.4/FastFurious-macOS-arm64.zip) holds the same app for RecompLauncher. The app is ad-hoc signed.

Windows downloads its build tools on first use, about 260 MB, and so does Linux if the system lacks them (320 MB, 1.5 GB in the game's data folder). Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.4/README.md#download). The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.

Setup compiles the game locally and plays the first race unseen, so that less has to be compiled while you play. Earlier versions took 14 to 33 minutes on four busy processor cores; the vector programs now need some minutes more. Keep the ISO available for play.

### Driving

| Key | In a race | In the menus |
| --- | --- | --- |
| W A S D or arrow keys | gas, brake and reverse, steering | move |
| Space | handbrake | |
| Left Shift or N | nitrous | |
| E / Q | gear up / gear down | |
| X | clutch kick | |
| C | look back | back |
| F / M | flash / map | |
| Enter | gas | choose |
| Esc | pause | back |
| F1 | quick menu | quick menu |

E, Q, X, F and M follow the game's own controller page; I have not seen their effect in a test yet. The keys are made for Type 1, the game's own setting. Its User Define page lists neither the D-pad nor the right stick for driving. If you use that, give keys to "Steer left (LS)", "Steer right (LS)", Cross and Square in F1, Change keys. On a controller, ✕ is the gas, □ the brake and R1 nitrous.

The quick menu holds quick saves, picture, resolution, display settings, keys and quit. For analog triggers choose "Controller with the triggers as pedals" in the start window on Windows, or launch with `--controls racing-triggers`. Wheel input is there too, or with `--controls wheel`; I have not tried it in this game.

When the computer stays too slow for three seconds, the game leaves out pictures instead of running in slow motion. If you would rather see every picture, make a text file named `switches.txt` with the line `PS2_SKIP_PICTURES=0` and put it next to `keys.ini` in the data folder: the folder you chose on Windows (`--where` names it), `~/.local/share/FastFuriousRecomp` on Linux or `~/Library/Application Support/FastFuriousRecomp` on macOS. If you start the game from RecompLauncher, the data folder is `recompdata` inside the game's folder instead. A lower resolution in the quick menu often helps more.

### What I tested

- **The vector programs,** with a real setup on Linux from an earlier build of this version: 301 were ready, and all 95 that the first race starts were among them. I have not seen a scene that uses the ones that were missing before.
- **A setup broken off in that step,** with the same build: it kept 242 finished programs, made the other 59, and the game was ready.
- **The reading of the disc,** without the game: what the game gets, and when, is the same with a disc that answers late, also on a busy computer.
- **The waiting for slow computers,** with a made-up game: one that needs 2.7 hours is waited for, and one that stands still is ended an hour after its last picture.
- **Auto for the resolution,** only its rule, with made-up numbers; I have not seen it at work in this game.
- **The start window,** on GitHub's Windows machine with a made-up game: the choices reach the game and are remembered, wrong files are refused, and it can be switched off and brought back.

I have not tried to update an existing installation on Windows, and nobody has tried this version on a real Windows PC or a Mac yet.

### Known limits

- **I have not played it by hand.** One player reports that 0.1.0 runs well at 2× on a Core i7-12700K with a GeForce GTX 1080 Ti and slows down a little at 3×. Real controllers, sound, films, a real Windows PC with this version and a Mac still need someone to look and listen.
- **The changes for Direct3D 12 and Vulkan have not run on a real Windows PC with a graphics card.** If the window stays black there, make a text file named `switches.txt` with the line `PS2_GPU_BACKEND=vulkan` and put it next to `keys.ini` in the data folder (its place is above, under Driving). If the game already uses Vulkan, write `PS2_GPU_BACKEND=dx12` instead; the newest file in the `logs` folder says which one it is, in the line that begins with "[gpu] graphics API". Please send me that file, also if the switch helps.
- **AMD and Intel graphics cards, a real SteamOS and a Steam Deck are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- I only had a repacked US image to test with, one that starts with a language menu. Its English program differs from the original one in two bytes, the names of a file it opens. The setup accepts both programs, but I have not been able to try the original disc.
- I have not driven races after the first one, and I have not tried multiplayer.
- **Speed:** the race needs 60 pictures a second. On slow cores of an i5-13500 with an RTX 4000 SFF Ada, 0.1.1 reached 73 at 1× and 61 at 2× with two cores, and 100 or more with four. 3× and 4× need a very strong graphics card. I have not measured weak ones. If the game is slow, choose 1× in the quick menu.
- Should the game start a vector program that my search did not find, it is compiled while you play and can stutter once.
- A hard disk that has to wake up can still hold the game once, and so can any read that takes longer than the game is ahead.
- The film before the race shows a faint grey strip below the picture while there are subtitles. I do not know yet whether the console shows it too.
- The game has no 16:9 option of its own.

If something goes wrong, open an issue with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

[Setup and options](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.4/README.md) · [What I observed](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.4/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.4/docs/ACCEPTANCE.md) · [Test by hand](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.4/docs/HAND-TEST.md)

The icon is the game's official cover art. It belongs to its owners, Universal and Bandai Namco, and is [not covered by the MIT licence](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.4/packaging/ICON.md).

I use AI coding tools to help implement and test the port.
