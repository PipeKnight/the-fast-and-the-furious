# Test by hand

What only a person with a screen, speakers and a controller can judge. The
setup runs by itself first; the test after it takes about 15 minutes. For each
line note *yes*, *no* or what was different, together with the system, the
graphics card and the package version.

**You need**

- The package: open the newest green run of the
  [Packages workflow](https://github.com/PipeKnight/the-fast-and-the-furious/actions/workflows/packages.yml),
  signed in to GitHub, and download the artifact for your system. On Windows
  it is `FastFurious-Windows-X64`; unpack it and use
  `FastFurious-Windows-x64.exe`. The program is not signed, so Windows may ask
  before it starts.
- The disc: an `.iso` of the US version, `SLUS-21449`. Say whether it is an
  original disc or a repack with a language menu. Only the repack has been
  tested so far.
- A controller, and speakers or headphones.

**Setup** (no need to watch it)

1. Start the program without options and choose the disc image. It shows its
   progress and ends in the game. How many minutes did it take?
2. Quit and start again. The game opens without building anything.

**Opening and menus** (3 minutes)

3. The first film plays smoothly, with picture and sound in step.
4. Music and menu sounds are clean. Text and pictures are whole, in a window
   and in full screen.
5. Make a new profile and let the game format the empty card. "Career Mode"
   opens.

**The first race** (5 minutes): against Hanzo, on the highway at night

6. In the film before the race: is there a faint grey strip below the picture
   while subtitles are shown? This is a known question.
7. Engine, tyres, nitrous (R1), music and voices sound right, without gaps or
   crackling.
8. The race runs evenly. Note where it stutters: at the start, in the first
   seconds after loading, at the toll gate.
9. Road, lights, cars and the speedometer look right, at 1x and at 2x (F1
   menu, resolution).
10. The car follows the controller at once, and you can steer, brake and
    reverse. Start with `--controls racing-triggers` once: half a trigger gives
    about half throttle, and letting go releases it.

**After the race** (4 minutes)

11. Win or lose, the result appears and the game saves.
12. After a win, buy a part or a car. Close the game fully and start it again:
    money, car and part are still there.
13. An F1 quick save made during a race loads, also after a full restart.

**RecompLauncher** (3 minutes, with the Easy Setup ZIP)

14. Choose the disc, let it prepare the game, start it, and try each setting
    once.

If something looks or sounds wrong, a quick save just before it and the newest
file from the `logs` folder help the most. Please do not post disc data.
