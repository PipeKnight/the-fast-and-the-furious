New in the F1 menu: **Display settings** with window size, VSync and less input lag.

### Changes since 1.0.2

- **F1 has a page "Display settings"** with full screen, window size, VSync, less input lag and the pictures a second in a corner. A change counts at once and is kept. With VSync off a picture no longer waits for the screen, but it may tear. *Less input lag* lets no picture wait to be drawn, so a press should show sooner; it can cost speed on slow PCs. Until you choose something, everything stays as it was. RecompLauncher has a VSync setting too.
- **Things far away look right.** Some surfaces used the wrong small version of their texture. In the first race a billboard in the distance was blank white and now shows its poster; walls and barriers change in small details.
- **Windows: a setup that stopped halfway goes on in every folder.** With `[` in the path of the data folder it could end with "cmake ended with code 1" at every further start.
- **Closing the game ends everything.** If it was still compiling, the compilers went on for a while on Linux and macOS. On every system, a game that was waiting for one could stay in memory, unseen.
- **Windows:** if the tool installer makes no folder, the program says that the game is not prepared yet, instead of naming a path that is not there.

**After the update the setup runs once more,** which takes as long as the first time. Keep the ISO at hand. Memory card, keys, settings and quick saves stay.

### Start here

The port needs your own **USA PS2 disc image of The Fast and the Furious (Eutechnyx, 2006, SLUS-21449)** as an `.iso`. No game files or BIOS are included.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.3/FastFurious-Windows-x64.exe), run it, select the ISO and choose a folder for the game's files. The setup needs 2.5 GB free. The [Easy Setup ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.3/FastFurious-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.3/FastFurious-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.3/FastFurious-Linux-x64.tar.gz) and run `FastFurious/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.3/FastFurious-macOS-arm64.dmg) and copy FastFurious to Applications. The [macOS ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.3/FastFurious-macOS-arm64.zip) holds the same app for RecompLauncher. The app is ad-hoc signed.

Windows downloads its build tools on first use, about 260 MB, and so does Linux if the system lacks them (320 MB, 1.5 GB in the game's data folder). Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.3/README.md#download). The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.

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

The quick menu holds quick saves, picture, resolution, display settings, keys and quit. For analog triggers, launch with `--controls racing-triggers`. Wheel input is available with `--controls wheel`; I have not tried it in this game.

When the computer stays too slow for three seconds, the game leaves out pictures instead of running in slow motion. If you would rather see every picture, make a text file named `switches.txt` with the line `PS2_SKIP_PICTURES=0` and put it next to `keys.ini` in the data folder: the folder you chose on Windows (`--where` names it), `~/.local/share/FastFuriousRecomp` on Linux or `~/Library/Application Support/FastFuriousRecomp` on macOS. If you start the game from RecompLauncher, the data folder is `recompdata` inside the game's folder instead. A lower resolution in the quick menu often helps more.

### What I tested

- **The page "Display settings"** in the first race, with real keys, in a window on an NVIDIA card with Vulkan under Linux: window size, VSync, less input lag and the speed display work at once and are still set at the next start. Quick save, quick load and full screen work after that. Options given at the start win over the menu, and the page shows them as locked.
- **Less input lag on a computer that is too slow:** the game still leaves out pictures there to keep its speed. How much sooner a press shows I have not measured in this game.
- **The textures far away:** I compared 216 pictures up to the finish of the first race with the previous build, drawn by the processor. 69 differ, and I looked at the six that differ most. I had no pictures of a real console to compare them with.
- **The finished Windows program under Wine with the real disc:** I broke its setup off after 16 minutes in a folder named `Games [1] José Ł Ж` and deleted its temporary files. 1.0.2 could not go on after that; 1.0.3 does, and the game starts. The program refuses two other games and a file that is no disc.
- **The update from 1.0.2,** with the Linux AppImage over a folder that a trial build of 1.0.2 had set up: memory card, keys and quick save stayed as they were, byte for byte. In its window on the NVIDIA card an old quick save loads, the car drives, nitrous and the pause menu work, and the profile loads from the memory card.
- **Closing the game while it compiles,** on Linux: no compiler is left. With 1.0.2 all three went on.
- **The first race to its end:** sound and memory card are the same as in 1.0.2, byte for byte.
- **On GitHub's machines,** without the game: a setup that is broken off twice in a folder with brackets goes on with the finished Windows program, and the compilers end with the program on Linux and macOS.

I have not tried to update an existing installation on Windows, and nobody has tried this version on a real Windows PC or a Mac yet.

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

[Setup and options](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.3/README.md) · [What I observed](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.3/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.3/docs/ACCEPTANCE.md) · [Test by hand](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.3/docs/HAND-TEST.md)

The icon is the game's official cover art. It belongs to its owners, Universal and Bandai Namco, and is [not covered by the MIT licence](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.3/packaging/ICON.md).

I use AI coding tools to help implement and test the port.
