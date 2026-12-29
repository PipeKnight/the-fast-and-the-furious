This update fixes a **Windows start error**: with 1.0.0 the game may not start from RecompLauncher and say "[WinError 50] The request is not supported". If you play on Windows, please take it.

### Changes since 1.0.0

- **Windows: the game starts from RecompLauncher again,** also where it said "[WinError 50] The request is not supported" or "[WinError 6] The handle is invalid" after a finished setup. The mistake was in my own start program. I'm sorry about that.
- **The first picture comes sooner when the graphics driver has nothing stored yet,** as after a driver update. Before, the window stayed black until the graphics programs of all four resolutions were built. Now the game waits only for the resolution you chose and prepares the others while it is already running. If it still takes a moment, or if you change to a resolution that is not ready yet, a note says so.
- **Windows keeps the finished graphics programs.** With Direct3D 12 they were compiled again at every start. Now they are kept after the first time and read from the disk.
- **Windows, when Direct3D 12 does not start with Microsoft's newer shader compiler** or its files are missing: the game now tries Vulkan next. The old compiler that comes with Windows can need minutes.
- **Windows, if the game still has to use that old compiler:** the start now builds only the resolution you chose. The first change to another one can then take longer. Nothing changes for everybody else.

**After the update the setup runs once more,** which takes as long as the first time. Keep the ISO at hand. Memory card, keys, settings and quick saves stay.

### Start here

The port needs your own **USA PS2 disc image of The Fast and the Furious (Eutechnyx, 2006, SLUS-21449)** as an `.iso`. No game files or BIOS are included.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.1/FastFurious-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.1/FastFurious-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.1/FastFurious-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.1/FastFurious-Linux-x64.tar.gz) and run `FastFurious/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.1/FastFurious-macOS-arm64.dmg) and copy FastFurious to Applications. The [macOS ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.1/FastFurious-macOS-arm64.zip) holds the same app for RecompLauncher. The app is ad-hoc signed.

Windows downloads its build tools on first use, about 260 MB, and so does Linux if the system lacks them (320 MB, 1.5 GB in the game's data folder). Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.1/README.md#download). The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.

Setup compiles the game locally and plays the first race unseen, so that less has to be compiled while you play. It took 14 to 33 minutes on four busy processor cores. Keep the ISO available for play.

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

The quick menu holds quick saves, picture, resolution, keys and quit. For analog triggers, launch with `--controls racing-triggers`. Wheel input is available with `--controls wheel`; I have not tried it in this game.

When the computer stays too slow for three seconds, the game leaves out pictures instead of running in slow motion. If you would rather see every picture, make a text file named `switches.txt` with the line `PS2_SKIP_PICTURES=0` and put it next to `keys.ini` in the data folder: `%LOCALAPPDATA%\FastFuriousRecomp` on Windows, `~/.local/share/FastFuriousRecomp` on Linux or `~/Library/Application Support/FastFuriousRecomp` on macOS. If you start the game from RecompLauncher, the data folder is `recompdata` inside the game's folder instead. A lower resolution in the quick menu often helps more.

### What I tested

Nobody has yet tried the whole way from RecompLauncher into the game on a Windows PC that showed the error. A test program on GitHub's Windows machines starts the real Windows program of this port the way a launcher does and checks what it hands on. The same correction passed there in my Kaido Racer port.

Test programs did the rest on a Linux server without a real screen. With the finished files of this version:

- **The first Career race** from power-on to the saved result has exactly the same sound as in 1.0.0, and the memory card ends up the same.
- **An update over a folder of 1.0.0:** the setup ran again, and the memory card, keys and quick saves stayed as they were. The old profile and a quick save of an earlier version load.
- **A setup in an empty folder** with an odd name, then a start with every setting of the launcher profile.
- **The window** on an NVIDIA RTX 4000 SFF Ada: menus, driving, the keys, pause, and a change from 1× to 2× in the F1 menu during a race. The pictures looked right.
- **The Windows program under Wine** recognises the disc, starts the setup, and refuses other games and a file that is no disc. Wine cannot run the setup itself.

With builds shortly before the finished files:

- **The same race:** all 262 pictures I kept are identical to 1.0.0.
- **The first picture** with nothing stored by the driver came after 4 to 5 seconds instead of 16 to 27 on a busy server with an NVIDIA RTX 4000 SFF Ada.
- **The game's Windows build under Wine,** Direct3D 12 on a software card: after the setup nothing had to be compiled again. Without the newer shader compiler, and with Direct3D 12 not working, it chose Vulkan on the NVIDIA card. I have not seen the game in a window on a real Windows PC.

### Known limits

- **I have not played it by hand.** One player reports that 0.1.0 runs well at 2× on a Core i7-12700K with a GeForce GTX 1080 Ti and slows down a little at 3×. Real controllers, sound, films, a real Windows PC with this version and a Mac still need someone to look and listen.
- **The changes for Direct3D 12 and Vulkan have not run on a real Windows PC with a graphics card.** If the window stays black there, make a text file named `switches.txt` with the line `PS2_GPU_BACKEND=vulkan` and put it next to `keys.ini` in the data folder (its place is above, under Driving). If the game already uses Vulkan, write `PS2_GPU_BACKEND=dx12` instead; the newest file in the `logs` folder says which one it is, in the line that begins with "[gpu] graphics API". Please send me that file, also if the switch helps.
- **AMD and Intel graphics cards, a real SteamOS and a Steam Deck are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- I only had a repacked US image to test with, one that starts with a language menu. Its English program differs from the original one in two bytes, the names of a file it opens. The setup accepts both programs, but I have not been able to try the original disc.
- I have not driven races after the first one, and I have not tried multiplayer.
- **Speed:** the race needs 60 pictures a second. On slow cores of an i5-13500 with an RTX 4000 SFF Ada, 0.1.1 reached 73 at 1× and 61 at 2× with two cores, and 100 or more with four. 3× and 4× need a very strong graphics card. I have not measured weak ones. If the game is slow, choose 1× in the quick menu.
- New vector programs can still stutter on first use.
- The film before the race shows a faint grey strip below the picture while there are subtitles. I do not know yet whether the console shows it too.
- The game has no 16:9 option of its own.

If something goes wrong, open an issue with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

[Setup and options](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.1/README.md) · [What I observed](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.1/docs/ACCEPTANCE.md) · [Test by hand](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.1/docs/HAND-TEST.md)

The icon is the game's official cover art. It belongs to its owners, Universal and Bandai Namco, and is [not covered by the MIT licence](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.1/packaging/ICON.md).

I use AI coding tools to help implement and test the port.
