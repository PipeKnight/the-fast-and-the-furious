On Windows you now **choose where the game goes**, and it takes **less than half the space**. This version changes nothing in the game itself that you should notice.

### Changes since 1.0.1

- **Windows: the first start asks where the files go.** Until now the build tools and the compiled game went to drive C without asking. I'm sorry about that. A small window now shows how much space is free and suggests a folder beside the program. Everything of the game is in that one folder, so deleting it removes the game. Only a small text file in `%LOCALAPPDATA%` notes where the folder is.
- **Windows: an existing installation can move,** to another drive for example. Hold Shift while you start the program, or start it with `--move`. Memory card, keys, quick saves and logs are copied and compared first; only then the old folder is deleted. Without that everything stays where it is. `--where` lists where everything is.
- **Windows: the setup works in more folders.** It stopped if the path of the game's folder had certain letters: Ł on many a Windows, or И even on a Russian one. Your user name can be part of that path. If "The game could not be built" was the end for you, please try again.
- **The game takes less space.** After the setup, whatever only the setup needed is deleted. On Windows about 0.5 GB remain instead of 1.1 to 1.3 GB, also with RecompLauncher. On Linux and macOS the compiled game shrinks; the build tools stay.
- **What that costs on Windows:** if the game has to be compiled again, after an update or because its files were damaged, the program says so first and downloads about 115 MB of build tools again. That needs the internet.
- **From RecompLauncher** the game's files stay where they were, in the game's own folder.

**After the update the setup runs once more,** which takes as long as the first time. Keep the ISO at hand. Memory card, keys, settings and quick saves stay.

### Start here

The port needs your own **USA PS2 disc image of The Fast and the Furious (Eutechnyx, 2006, SLUS-21449)** as an `.iso`. No game files or BIOS are included.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.2/FastFurious-Windows-x64.exe), run it, select the ISO and choose a folder for the game's files. The setup needs 2.5 GB free. The [Easy Setup ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.2/FastFurious-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.2/FastFurious-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.2/FastFurious-Linux-x64.tar.gz) and run `FastFurious/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.2/FastFurious-macOS-arm64.dmg) and copy FastFurious to Applications. The [macOS ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v1.0.2/FastFurious-macOS-arm64.zip) holds the same app for RecompLauncher. The app is ad-hoc signed.

Windows downloads its build tools on first use, about 260 MB, and so does Linux if the system lacks them (320 MB, 1.5 GB in the game's data folder). Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.2/README.md#download). The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.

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

When the computer stays too slow for three seconds, the game leaves out pictures instead of running in slow motion. If you would rather see every picture, make a text file named `switches.txt` with the line `PS2_SKIP_PICTURES=0` and put it next to `keys.ini` in the data folder: the folder you chose on Windows (`--where` names it), `~/.local/share/FastFuriousRecomp` on Linux or `~/Library/Application Support/FastFuriousRecomp` on macOS. If you start the game from RecompLauncher, the data folder is `recompdata` inside the game's folder instead. A lower resolution in the quick menu often helps more.

### What I tested

- **The Windows program on GitHub's Windows machines,** with made-up files instead of the game: the choice of the folder, another drive, spaces, brackets and umlauts in the path, letters such as Ł and И, a folder that cannot be written to, too little space, an old installation that goes on without a question, moving, a move that is cut off halfway, and that nothing moves while the game runs. RecompLauncher's way of starting is unchanged. After the clean-up the program also fetched its build tools again there and compiled with them.
- **The finished Windows program under Wine with the real disc:** the whole setup in a folder named `Games [1] José Ł Ж`, with the clean-up, 472 MB afterwards, and a start there. A move to another folder is refused while the game runs and works once it is closed; the game starts there without a new setup. The program refuses two other games and a file that is no disc. The first seconds of the first race then ran with no vector program prepared; they were compiled while it was running, and the nine pictures I kept were identical to those with prepared ones. Wine drew them with the processor, not with a graphics card.
- **The update from 1.0.1,** with the Linux AppImage: memory card, keys and quick saves stayed as they were, byte for byte. Afterwards I looked at pictures of it in its window on an NVIDIA card with Vulkan: an old quick save loads, the car drives, nitrous and the pause menu work, and the profile loads from the memory card.
- **The sound of the first race** is the same as in 1.0.1, byte for byte.

The move, the late vector programs, the update, the window and the sound were tested with earlier builds of this version. Since then only the Windows start program, the setup and the tests have changed, not the game.

Nobody has yet tried the new window on a player's own Windows PC.

### Known limits

- **I have not played it by hand.** One player reports that 0.1.0 runs well at 2× on a Core i7-12700K with a GeForce GTX 1080 Ti and slows down a little at 3×. Real controllers, sound, films, a real Windows PC with this version and a Mac still need someone to look and listen.
- **The changes for Direct3D 12 and Vulkan have not run on a real Windows PC with a graphics card.** If the window stays black there, make a text file named `switches.txt` with the line `PS2_GPU_BACKEND=vulkan` and put it next to `keys.ini` in the data folder (its place is above, under Driving). If the game already uses Vulkan, write `PS2_GPU_BACKEND=dx12` instead; the newest file in the `logs` folder says which one it is, in the line that begins with "[gpu] graphics API". Please send me that file, also if the switch helps.
- **AMD and Intel graphics cards, a real SteamOS and a Steam Deck are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- **On Windows, a setup that stopped halfway may not go on if the path of the data folder contains `[`.** Every further start then ends with "cmake ended with code 1". Delete the folder `cache\setup` inside the data folder and start the setup again; it compiles from the beginning and downloads about 62 MB again. Memory card, keys and quick saves are not in there. Other folders are not affected. The next version will fix this.
- I only had a repacked US image to test with, one that starts with a language menu. Its English program differs from the original one in two bytes, the names of a file it opens. The setup accepts both programs, but I have not been able to try the original disc.
- I have not driven races after the first one, and I have not tried multiplayer.
- **Speed:** the race needs 60 pictures a second. On slow cores of an i5-13500 with an RTX 4000 SFF Ada, 0.1.1 reached 73 at 1× and 61 at 2× with two cores, and 100 or more with four. 3× and 4× need a very strong graphics card. I have not measured weak ones. If the game is slow, choose 1× in the quick menu.
- New vector programs can still stutter on first use.
- The film before the race shows a faint grey strip below the picture while there are subtitles. I do not know yet whether the console shows it too.
- The game has no 16:9 option of its own.

If something goes wrong, open an issue with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

[Setup and options](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.2/README.md) · [What I observed](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.2/docs/ACCEPTANCE.md) · [Test by hand](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.2/docs/HAND-TEST.md)

The icon is the game's official cover art. It belongs to its owners, Universal and Bandai Namco, and is [not covered by the MIT licence](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v1.0.2/packaging/ICON.md).

I use AI coding tools to help implement and test the port.
