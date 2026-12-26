This update helps slow computers, shortens the black window at the first start and makes drawing a little cheaper. The port needs your own **USA PS2 disc image of The Fast and the Furious (Eutechnyx, 2006, SLUS-21449)** as an `.iso`. No game files or BIOS are included.

I only had a repacked US image to test with, one that starts with a language menu. Its English program differs from the original one in two bytes, the names of a file it opens. The setup accepts both programs, but I have not been able to try the original disc.

### What is new

- **On a computer that is too slow, the game leaves out pictures instead of running in slow motion.** The game and its sound keep their speed, but the picture is less smooth. It starts after about three seconds that are too slow, and only goes on where it helps clearly. A computer that is fast enough leaves out nothing. You can turn it off, see below.
- **A shorter black window at the first start:** the setup now also prepares the graphics card. On my busy Linux test computer with an NVIDIA card, the second picture was there after 2 to 3 seconds instead of more than 20. The setup takes about 18 seconds longer there. I have not tried other cards and systems.
- **Less work for the processor:** the part of the program that prepares the drawing needs about a sixth less processor time in the first race. The picture stays the same.
- **Fewer short stutters later in the game:** the setup prepares eight more of the game's vector routines, which the first race does not use. Thanks to AntAir267, who found them.
- **Slow graphics driver on Linux:** in another of my ports, some starts with an NVIDIA card sent pictures to the card very slowly. The game now notices this and takes another way. I have not seen the fault in this game.
- **No sound driver:** the game now also starts on a computer without a usable sound driver, without sound, and keeps its speed.
- **Full screen on Linux without a window manager** shows the whole picture instead of a cut-off part.

**Coming from 0.1.0:** the first start sets the game up once more, which takes as long as the first time, so keep the disc image at hand. Your memory card, keys and settings stay.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.1/FastFurious-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.1/FastFurious-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.1/FastFurious-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.1/FastFurious-Linux-x64.tar.gz) and run `FastFurious/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.1/FastFurious-macOS-arm64.dmg) and copy FastFurious to Applications. The [macOS ZIP](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.1/FastFurious-macOS-arm64.zip) holds the same app for RecompLauncher. The app is ad-hoc signed.

Linux and macOS need [build dependencies](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.1/README.md#download). Windows downloads its tools on first use, about 260 MB. The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.

Setup compiles the game locally and plays the first race unseen, so that less has to be compiled while you play. It took 14 to 20 minutes on four busy processor cores. Keep the ISO available for play.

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

I tested with scripted button presses on Linux, without a screen:

- **The picture is the same as before.** The first race on the graphics card at 1× and 2×, and seven more scenes at 2× and 3×, among them nitrous, the garage, a second car and the race result, gave the same pictures, sound and game state as before these changes. So did the films, the menus and the garage in the software renderer.
- **Leaving out pictures** changes neither the sound nor the game: with every third picture left out by force, both stayed the same in the race, the garage, the films and the menus. On two slow processor cores at 3×, an earlier form of it brought the first race from 49 to 58 pictures a second.
- **The setup** ran from the contents of the Linux package in an empty folder, also without any graphics card. The unseen race took exactly the same course as in 0.1.0.
- With 0.1.0 I had won the first Career race from power-on, bought a car and a nitrous kit, and found the result, money and car again after a restart. I have not repeated that with this version.

### Known limits

- **I have not played it by hand.** One player reports that 0.1.0 runs well at 2× on a Core i7-12700K with a GeForce GTX 1080 Ti and slows down a little at 3×. Sound, films, controllers and a Mac still need someone to look and listen.
- I have not driven races after the first one, and I have not tried multiplayer.
- **Speed:** the race needs 60 pictures a second. On slow cores of an i5-13500 with an RTX 4000 SFF Ada it reached 73 at 1× and 61 at 2× with two cores, and 100 or more with four. 3× and 4× need a very strong graphics card. I have not measured weak ones. If the game is slow, choose 1× in the quick menu.
- New vector programs can still stutter on first use.
- The film before the race shows a faint grey strip below the picture while there are subtitles. I do not know yet whether the console shows it too.

If something goes wrong, open an issue with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

[Setup and options](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.1/README.md) · [What I observed](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.1/docs/ACCEPTANCE.md) · [Test by hand](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.1/docs/HAND-TEST.md)

The icon is the game's official cover art. It belongs to its owners, Universal and Bandai Namco, and is [not covered by the MIT licence](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.1/packaging/ICON.md).

I use AI coding tools to help implement and test the port.
