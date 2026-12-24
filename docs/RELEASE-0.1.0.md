This is the first public build of my independent port of The Fast and the Furious (Eutechnyx, 2006) for PlayStation 2. It needs your own **USA PS2 disc image (SLUS-21449)** as an `.iso`. No game files or BIOS are included.

I only had a repacked US image to test with, one that starts with a language menu. Its English program differs from the original one in two bytes, the names of a file it opens. The setup accepts both programs, but I have not been able to try the original disc.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/the-fast-and-the-furious/releases/download/v0.1.0/FastFurious-Windows-x64.exe), run it and select the ISO. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the AppImage or extract the tarball and run `FastFurious/AppRun`.
- **Apple Silicon, macOS 15+:** open the DMG and copy FastFurious to Applications. The ZIP holds the same app for RecompLauncher. The app is ad-hoc signed.

Linux and macOS need [build dependencies](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.0/README.md#download). Windows downloads its tools on first use, about 260 MB. The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.

Setup compiles the game locally and plays the first race unseen, so that less has to be compiled while you play. It took 22 minutes on four busy processor cores. Keep the ISO available for play.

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

### What I tested

I tested with scripted button presses on Linux, without a screen:

- From power-on with an empty memory card I made a profile and won the first Career race. The prize money was paid and saved.
- After a restart the profile loads and Career Mode goes on after the won race.
- I bought a car and a nitrous kit. Both were still there after a restart.
- I built the game from the contents of the Linux package and started it again without building anything.
- I did the same with the contents of the Windows package under Wine, which runs Windows programs on Linux. The unseen race took exactly the same course as on Linux. I had put the build tools in place by hand and started the setup without the EXE, so the EXE's own window and downloads are not part of this test.

### Known limits

- **Nobody has played it by hand yet.** Picture on a real screen, sound, films, controllers, and play on a real Windows PC or Mac are untested. The packages were built and started on all three systems without the game.
- I have not driven races after the first one, and I have not tried multiplayer.
- **Two slow processor cores are not enough.** The race needs 60 pictures a second. On efficiency cores of an i5-13500 with a strong graphics card it reached 80 with eight cores and 54 with two, at 1×. At 2× it was 63 and 43. I have not measured weak graphics cards. If the game is slow, choose 1× in the quick menu.
- New vector programs can stutter on first use.
- The film before the race shows a faint grey strip below the picture while there are subtitles. I do not know yet whether the console shows it too.

If something goes wrong, open an issue with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

[Setup and options](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.0/README.md) · [What I observed](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.0/docs/ACCEPTANCE.md) · [Test by hand](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.0/docs/HAND-TEST.md)

The icon is the game's official cover art. It belongs to its owners, Universal and Bandai Namco, and is [not covered by the MIT licence](https://github.com/PipeKnight/the-fast-and-the-furious/blob/v0.1.0/packaging/ICON.md).

I use AI coding tools to help implement and test the port.
