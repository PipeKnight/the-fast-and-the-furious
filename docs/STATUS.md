# Development status

## 2026-12-24 · Career win, car and part kept after a restart

**Disc.** The image examined is labelled PAL with two languages. By contents
it is a repacked US release: `SLUS_214.49`, v1.01, NTSC, 858,720 sectors,
image SHA-256 `8b2e207f322c85b0425e35ee6781c38d6ab30b1f28e3205e65f2181d9c5cce3a`.

- The file named `SLUS_214.49` (129,960 bytes) is an added loader. Two copies
  of the game program sit beside it.
- `NORG_RUS.00` has SHA-256 `8ccd621cf9a4349e984f0d93a3350f06cccd5aa24eb63e245ecf3f708478b8a2`,
  the value AntAir267 publishes for the program of the original US disc.
- `NORG_ENG.00` differs from it in two bytes: it opens `EDFILES.DAT` in place
  of `CDFILES.DAT`. The two index files differ in 245 bytes. The Russian one
  points to replacement files added at the end of `ARCHIVE.AR`; the English
  one keeps offsets in ascending order below that point.
- No file is empty or cut off. `ARCHIVE.AR` holds MPEG program streams and one
  zero-filled run above 200 KB (526,336 bytes). The US disc is reported with
  1,130,576 sectors; the listed files do not explain the difference, so
  padding is the likely reason. This has not been compared with an original
  image.

`tools/disc.py` skips the loader and uses the English program by default.

**Translation.** 870,508 instructions, 11,329 functions, 92,286 entries, 218
units. No rejected seeds and no unsupported-instruction stops. No extra seeds
have been needed so far.

**Seen in captures** (Ubuntu 24.04, no dispatch misses in any run):

- *Power-on to the race without interruption*, software renderer:
  [routes/first-race.txt](../routes/first-race.txt) creates and saves the
  profile PLAYER, enters Career Mode, skips the introduction and drives for
  6.5 s. 6,980 frames, 34,308,194,568 cycles.
- *First Career race to the finish*, Vulkan renderer, resumed from a state
  saved during loading: "Aqualine Mission" against Hanzo, accelerator held and
  no steering. Finished 2nd in 39.29 s. The game shows FAIL and offers
  Retry Event.
- *First Career race won*, Vulkan renderer, resumed from the same state:
  the same input plus nitrous three times and a short right tap before the
  toll gate. Rank 1 in 31.30 s, SUCCESS, $6,000 awarded ($18,000 in total),
  then the game saves to the card. The run was made in resumed parts:
  [routes/first-race-win.txt](../routes/first-race-win.txt) lists its presses.
  The whole route also ran in one piece from power-on with a blank card:
  "Success", rank 1, 00:30:80, $18,000 in total, saved. After a restart with
  that card the profile loads up to the main menu. A build of the 0.1.0 sources
  repeated this at the same clock cycle (51,118,197,375).
- *The race depends on the console's clock.* The game takes random numbers from
  it: the hint on the loading screen, the introduction and the race differ.
  With the same presses, `--rtc 1798132891` wins and `1798070400` and
  `1798133011` lose. At one clock two runs gave the same 192 pictures, memory
  card and state. `tools/probe.py` therefore sets the clock.
- *After the win*, same method: the dealership sells the '86 Levin ($8,040)
  and the tune shop a Level 1 nitrous kit ($650, "Already Fitted" afterwards,
  $9,310 left). The game saves after both.
- *Restart with that card*: Career Mode goes on after the won race, not with
  it. The Levin is on the start line and shows the nitrous gauge.
- Steering, braking to a stop and reverse respond in a separate run. The
  "Wrong Way" warning appears.
- Two runs of the same 360 race frames from one saved state gave identical
  pictures.
- After a restart with a copy of the same memory card, Load Profile lists and
  opens PLAYER ("Load Successful") and leads to the main menu
  (listed in software, opened on Vulkan; the later restart was in software):
  [routes/load-profile.txt](../routes/load-profile.txt).
- [Boot samples](../tests/boot-ntsc.sha256) cover the first 600 frames
  (2,949,135,387 cycles) of one run.

**Setup for players.** On Linux the contents of a package alone built the
game from the disc image, played the first race unseen and left 95 vector
programs ready (408 MB, 22 minutes on a busy machine with four compile jobs).
A second setup reused the build, a direct start ran 120 frames in a window on
a virtual screen, and a changed file was noticed. The packaged runtime also
passed its check without game data. No setup has been run on a real Windows PC
or on macOS, with the original disc, or by a player.

**First start.** At the first start the graphics driver compiles the shaders
behind a black window. The setup now does that at its end (`warm_card()` in
`tools/desktop.py`, from the Kaido Battle 2 port): it runs two pictures
without a window, and the driver keeps the result. Time from the start of the
program to the end of the second picture, each time with an empty shader cache,
on a busy machine: 26.5 and 23.2 s without the step, 3.1 and 1.8 s after it.
The step itself took 18 s. Seen only on Linux with an NVIDIA card; other
drivers, Windows and macOS have not been tried. After a driver update the
wait comes back once. Without a usable card the setup says so and still
finishes.

**Ending the setup early.** `tools/together.py`, from the WRC 3 port, starts
the compiler and the unseen game so that they end together with the setup.
Its test kills a made-up setup on Linux and finds nothing left. Two complete
setups ran with it on Linux (next point); no real Windows PC or Mac has.

**Linux without build tools** (`tools/linux_tools.py`, from the Initial D:
Special Stage port, after WRC: Rally Evolved). A system without Clang, CMake,
Ninja or the SDL2 development files gets a locked set of packages in the data
folder. Tried here with the real disc:

- *With only the programs of a published SteamOS package list in reach* (and
  without `ar`, which SteamOS has), no network and a space in the path: the
  whole setup in 33 minutes on four shared cores, 103 vector programs and the
  graphics card ready, no header of the test computer used. The packages and
  the graphics runtime came from a copy. Then 4,200 frames in a window on an
  NVIDIA card with the same programs; the 46 pictures, up to the makers'
  logos, look right.
- *On a system with its own tools:* no build tools fetched, 19 minutes, and
  the second start used the finished build.
- Both builds drew the same 30 pictures over the first 3,000 frames.
- The installer is called a little differently since that setup, for data
  folders with characters such as `:` or `[`. Installed again that way, all
  19,262 files of the set are equal but for the folder's own name in them.

A real SteamOS, its newer Python and AMD cards have not been tried, and the
download itself was only tried in the Initial D port.

**Work on version 1.0.0** (26 and 27 December), Linux, the AppImage of the
sources:

- *Any folder name* (`any-folder.patch`): the whole setup in a folder named
  `it's (me) & co`, 21 minutes on four shared cores, 103 vector programs and
  the graphics card ready. The launcher profile passes there with every
  setting.
- *Controllers without a known layout* (`pad-layout.patch`): a virtual pad of
  this kind joined at its first button press in a window, the picture said
  which player it is, and it drove the car from standstill to 80 mph. The pad
  tests pass in all three layouts. No real controller has been tried.
- *The community's list of layouts* (`pad-list.patch`, from the Initial D port,
  corrected in the Bomberman Kart port):
  SDL_GameControllerDB is part of the packages, unchanged, and is asked only
  about a controller that SDL does not know. All 71 Windows entries of 8BitDo
  pads pass on virtual pads, and a second pad of the same model joins too (154
  checks). In a race, a virtual pad drove the
  car with a layout that only a changed list gave; without the list the same
  button did not accelerate. No real controller has been tried.
- *Controllers that come back* (`pad-ports.patch`, from the Rumble Racing port):
  a controller gets its old port back. A lost controller 1 leaves port 1 empty
  for 30 of the game's frames, then the keyboard has it. In a race with a
  virtual controller, the game stopped by itself with "Please insert controller
  into controller port 1", then asked for the cross button; after that the race
  went on, its clock had not run, and the car accelerated again. The pad tests
  have 180, 182 and 22 checks in the three layouts, none fails. No real
  controller has been tried.
- *No usable graphics card* (`no-software-card.patch`, from the Enthusia port).
  There a player's game crashed at the start on a computer with neither
  Direct3D 12 nor Vulkan, in Microsoft's Basic Render Driver, a card that a
  program only plays. The crash was not reproduced. Such a card is now passed
  over, the software renderer draws, and a note over the picture says so.
  Seen on Linux with the real game: without a driver, with a software driver
  (lavapipe) and with that one asked for by name, the processor draws and the
  start ends as it should. Without a driver, the note was seen in a window and
  was gone after 12 seconds. A real NVIDIA card is used as before.
  The note's end and a shorter hunk come from the Wangan Midnight and Racing
  Battle ports.
  The check of the packages starts the runner this way too. On a Mac, the step
  of the setup that prepares the card could not work without a screen; it now
  does without a Metal window (not tried on a Mac here).
- *Memory card copied in small steps* (`ps2-native-recomp-z-card-write.patch`,
  from the WRC: Rally Evolved port): its test of interrupted and blocked
  writes passes. Whether a save holds up the game less was not measured here.
- *Against 0.1.2,* the same presses from power-on with an empty card, on an
  NVIDIA card and with `pad-ports.patch` already in: the first Career race is
  won (rank 1, 00:30:80, $6,000) and its result saved. All 262 pictures over
  10,480 frames, 169 s of sound and the memory card are identical. Repeated on
  27 December with every change of 1.0.0: again the same 262 pictures and the
  same card; the sound was not compared again. With the
  software renderer the same holds for 49 pictures up to frame 4,900, before
  the race.
- *Driving keys* (`driving-keys.patch`, from the WRC: Rally Evolved and WRC 3
  ports). The game's own controller page, types 1 and 2, takes the gas and the
  brake from the right stick too and steers with the D-pad, so one key can
  drive and move through the menus. Real key presses in the game's window on a
  virtual screen, in the first race: W and Up accelerate, S and Down brake, A
  and D steer, Space slows the car, left Shift fires the nitrous, C looks
  back, Esc pauses and goes on, Enter goes on. In the menus one press moves
  one step, Enter opens Options and Esc leaves them. The effect of the gear,
  clutch, flash and map keys was not seen. A key file of 0.1.2 with its default
  keys was changed to the new ones, one with a single changed key stayed as it
  was. The pad tests now have 199, 201 and 22 checks, none fails.
- *Note at the start* (`start-hint.patch`, from the WRC: Rally Evolved and
  Racing Battle ports): "F1: menu and quit" stands above the game's logo for
  some seconds and goes.
- *Slow seconds in the log* (`slow-seconds.patch`, from the Kaido Battle 2
  port): the lines were written in these runs on a busy computer.
- *Setup without all vector programs:* `warm_or_say()` in `tools/desktop.py`
  goes on when the game itself starts. Tested with a stand-in for the game, not
  with a computer that is really too slow.
- *Direct start:* see [LAUNCHER.md](LAUNCHER.md). RecompLauncher does not hide
  the console of a game it starts, and the EXE is a console program. With
  `--direct` and a console that nobody else uses, the EXE now lets go of it and
  passes messages and exit code on; setup, double-click and terminal keep
  theirs. The change comes from the Wangan Midnight port, where it was also
  seen on Windows 11. Here both EXEs ran under Wine with a made-up game and a
  starter without a console: the one of 0.1.2 had its console beside the game
  in all 39 looks at the list of windows, the new one in none of 32. Its
  console was there for about 0.2 seconds, long before the game.

**Packages.** [Run 51638108911](https://github.com/PipeKnight/the-fast-and-the-furious/actions/runs/51638108911)
(24 December, `15ca9c9`) built the Windows, Linux and macOS packages, started
their entry points, built and ran the packaged runtime with a made-up program
on each system and compared the contents. Game data was not involved. The
same checks passed on all three systems with `23a8cff` (26 December,
[run 51876187144](https://github.com/PipeKnight/the-fast-and-the-furious/actions/runs/51876187144)).

**Sound.** The guest writes sound during the race (mean -16.3 dB, peak
-0.8 dB over 47.5 s). Only levels were measured. Nobody has listened to it.

**Picture format.** The game has no 16:9 option of its own, so there is
nothing for the window to follow. Seen in its Options menu: sound, volumes,
controller, screen adjust (position only), HUD (digital, analog, cyber,
AVG-VDP1), driving assists, camera view (two external, hood, bumper), autosave
and credits.

**Possible defect.** While the introduction shows subtitles, a faint grey
strip is visible below the letterboxed picture. Not compared with the original.

**Speed.** Measured on 25 December on an otherwise idle machine: first Career
race from the start signal, 329 fields, build `d544196`, AVX2, no speed limit,
slow efficiency cores of an i5-13500 and an NVIDIA RTX 4000 SFF Ada, one run
each. The card showed the pictures itself, in a very small window. The game
needs 60 a second; 1 % is the average of the slowest 1 %.

| Scale | 2 cores: average / 1 % | 4 cores | 8 cores | Card, ms a picture |
|---|---|---|---|---|
| 1x | 73 / 46 | 108 / 95 | 114 / 99 | 3 to 4 |
| 2x | 61 / 39 | 100 / 61 | 105 / 71 | 7 |
| 3x | 49 / 32 | 60 / 39 | 60 / 39 | 12 to 13 |
| 4x | 37 / 22 | 41 / 27 | 41 / 27 | 18 to 20 |

At 3x and 4x the card is the limit from four cores on. The 3x and 4x figures
are probably too low: this was a virtual screen, and there the graphics driver
keeps the thread that sends the work waiting for each picture. A profile of 26
December shows it at 3x with a window (about a third of that thread's time)
and not without one. How much faster a real screen is has not been measured.
A picture at 3x then took, in processor cycles counted as time at 3.5 GHz on
the same slow cores: vector programs and game program 13 to 14 ms each,
drawing thread 10.5 ms (12.2 before `strip-blocks.patch`), sending thread
about 14 ms with that waiting, 8 to 9 without. Timing every command of
80 pictures gave 12.5 to 13.4 ms at 3x and 18.6 to 19.2 at 4x, with the card's
clock mostly at 2,265 MHz. At 1x and 2x the card lowers its clock, so those
times say little about other cards.

All these figures are from Linux, where two helper threads take work off the
drawing thread: one builds the tile lists, one sends the work to the card. On
Windows and macOS both are off unless `PS2_TILE_THREAD=1` and
`PS2_GPU_SUBMIT_THREAD=1` are set. Release 1.0.1 on Linux with and without
them, 240 pictures of the same race start, two runs each, processor cycles of
the drawing thread for one picture in millions:

| Scale | With helpers | Without, as on Windows |
|---|---|---|
| 1x | 24 / 24 | 40 / 43 |
| 2x | 39 / 37 | 72 / 72 |
| 3x | 60 / 61 | 111 / 104 |

The server was busy, which raises all of these numbers (10.5 ms at 3.5 GHz in
the quiet profile above are 37 million). What counts is the comparison: about
1.8 times the work without the helpers, and 2.5 times the work at 3x as at 1x.
So on Windows the drawing thread can be the limit at 2x and 3x on slow cores,
where Linux is not. Not measured on Windows, where the driver differs too.

At the game's own speed on two cores, with and without `picture-skip.patch` as
it was in `d544196` (it started after three late fields in a row):

| Scale | Pictures left out | Average | Slowest 30 in a row |
|---|---|---|---|
| 2x, off | none | 59.7 / 59.6 | 55.8 / 55.0 |
| 2x, on | 13 / 13 of 499 | 60.1 / 59.8 | 59.5 / 59.1 |
| 3x, off | none | 49.2 | 41.0 |
| 3x, on | 171 of 499 | 57.6 | 51.5 |

At 2x that gains nothing worth an uneven picture, at 3x 17 %. So the patch now
starts only when 150 of the last 180 fields were late. Put through this rule,
the recorded 2x runs never reach it (at most 131), the 3x run does after 157
fields. The new rule itself has only been run on a busy machine, on two cores
over 940 fields: at 3x it left out 337 of 999 pictures and went from 36 to 43
fields a second. At 2x and 1x, too slow there because of the other work, it
tried, gained too little and paused (41 and 13 left out). On eight cores at 1x
it left out nothing.

Figures before `d544196` were too low: without a visible window every picture
was copied back from the card. On a busy machine that cost about a fifth at 2x
and 4x, more at 3x and nothing at 1x. The older table gave 82 (1x) and 65 (2x)
on eight cores, 54 and 44 on two. SSE4.1 was about as fast as AVX2 there and
SSE2 10 to 17 % slower. Other races, other graphics cards and the slowdown
right after loading have not been measured.

- `PS2_TILE=16` gave about 9 % more FPS at 2x in the same setting, but costs
  the graphics card about 6 % more time. It stays off by default, because
  weak graphics chips have not been tested.
- The `upstream-*` graphics patches left pictures and memory unchanged. The
  vector patches change rounding on purpose: between 0.7 and 2.3 % of the
  pixels in a race differ, at most 0.04 % by more than 8 of 256 steps. This
  has not been compared with a console.
- Compiled vector programs left the same state as the interpreter in all
  compared random runs, with SSE2, SSE4.1 and AVX2.

- `frame-log-card-time.patch` and `no-picture-copy.patch` are test aids: the
  graphics chip's own time in the frame log, and window runs without a screen
  that do not copy every picture back from the card.

- `vu1-add-immediate-guard.patch` makes sums with the VU1's I register drop
  the bits the console's adder drops. Without it dark surfaces lit up in WRC 3.
  Here no pixel changed in the compared pictures of the first race and the
  garage, and no dark area was lit up before or after. Two million sums equal
  the exact model with SSE2, SSE4.1 and AVX2. Compiled and interpreted
  programs left the same pictures, sound and state.

- **Swapped vector routines.** The game keeps 13 small VU1 routines and loads
  them behind its main vector program at 0x2A88 or 0x3540 when it needs them
  (table at 0x663F50, built by the game; found by AntAir267, checked here on
  the disc and in a saved state). The race that the setup plays uses five. The
  setup now also cuts all 13 from the player's boot program and compiles them
  (`vu1-prepare-programs.patch`): the five get the same keys as in the race,
  the other eight are new, and the next start loads all. Until then a missing
  one ran in the slow interpreter at first. No scene that uses the eight has
  been compared.

- `picture-skip.patch` leaves out whole pictures while the computer is too
  slow; the game, its memory and its sound go on in full. With
  nothing to leave out, 241 race pictures on the graphics card, the sound and
  the whole state equal release 0.1.0. With every third picture left out by
  force, sound and game memory stay equal in the race, the garage, the films
  and the menus; in the race also with every second one. In the garage (drawn
  in software, like the films and menus) every drawn picture is exact
  and every other one repeats the picture before.
  A drawn picture after one that was left out can differ slightly from a full
  run at speed, because the game's motion blur uses the last drawn picture.
  A player turns it off with `PS2_SKIP_PICTURES=0` in `switches.txt` in the
  data folder; the program removes such variables from its environment, so
  setting one before the start does nothing.
  Two seconds with and two without are compared, and it pauses for half a
  minute where it gains less than 10 %. On a made-up computer in a test
  program, fast ones left out nothing, slow drawing was helped, and a game
  program too slow by itself kept 96 % of its pictures.

- `strip-blocks.patch`, with `setup-pixels.patch` and `draw-shortcuts.patch`
  before it, comes from the WRC 3 port, without its widescreen part. It sets
  up triangle strips eight triangles at a time on the way to the graphics
  card. 18.2 million triangles equal the scalar arithmetic. With the blocks
  on the drawing thread needs 16 % fewer processor cycles at 1x and 19 %
  fewer at 2x (four runs each way in the first race, counted against the
  instructions of the emulation, because the machine was busy; the two
  groups do not overlap; measured before the correction below). The other
  threads need as much as before. Whether that gives more pictures a second
  has not been measured on an idle machine. The other two patches were on in
  both groups, so their own gain is not known. In the first race 78 % of all
  shapes go through the blocks, in the garage 72 %. The first form here
  (`138911d`, never released) had a fault, found in the Enthusia port: above
  1x the first strip that read a picture just drawn was filtered wrongly.
  `ps2striporder` fails with it at 2x, 3x and 4x and passes with the
  corrected order. This game did not show the fault: seven scenes on the
  graphics card at 2x and 3x (a race with nitrous, the toll gate, the race
  result, the garage, the second car, the introduction, the main menu) equal
  the build before the drawing patches with the old and with the corrected
  order, 655 files at each scale. Counted at 2x, about 360,000 strips there
  read a drawn picture, and the old order would have judged none of them
  wrongly. So the proof of the correction is the test, not these scenes.

- `host-uploads.patch` is now the form from the Battle Gear 3 port that also
  notices small slow uploads and moves the textures too. In the first race on
  the graphics card at 1x and 2x, 123 of 123 files each equal the build before:
  in a normal run, with textures slowed by force from the first one on (it
  changed over after 41 and 60 of them) and with ordinary memory from the
  start. The fault itself has not been seen in this game, and its speed after
  a change has not been measured here.

- `sound-driver.patch`, `silent-clock.patch` and `fullscreen-guard.patch`
  come from the sibling ports: the game starts without a usable sound driver,
  keeps its speed without sound, and fills the screen on Linux without a
  window manager. Here only their own tests have run.

**All of these together** (25 December, compared with the build before the
drawing and shared patches): the first race on the graphics card at 1x and 2x,
123 of 123 files each, and films, menus and garage in software, 986 of 986,
are equal, sound and final state included. Software drawing never uses the
strip blocks, so for them only the race and the seven scenes above count. The
runs with every third picture left out are equal too. A complete setup from
the package contents in an empty folder left 103 vector programs ready, 95
from the race and the eight new routines, and the next start loaded all. Its
race stopped at the same clock cycle as in 0.1.0 (47,677,553,133). A second
complete setup on 26 December, with the corrected strip blocks, the newer
upload patch and the step for the graphics card, ended the same way although
no graphics card could be found. The packaged runtime passed its check without
game data with the corrected order.

**Windows package under Wine.** With the packaged Python, Clang, CMake and
Ninja for Windows, the package contents built the game from the real disc in 25
minutes on four shared cores: 218 units, 95 vector programs. The unseen race
stopped after 9,700 pictures at the same clock cycle as on Linux
(47,677,553,133). A later start used the finished build and drew 120 frames in
a window through SDL. Wine lacks `curl.exe` and a real PowerShell, so the tools
and three libraries had been put in place before, with their checksums
verified. The EXE itself needs .NET and was not started there.

**The Windows EXE and the disc.** In two of my other ports the EXE refused
every right disc, so I checked this one: the published 0.1.1 EXE, on Windows
11, with the first 41 MB of the real image extended to its full size. It
recognises the disc, also on the way to the start, and refuses another game
and a file that is no disc. The installation of the tools and the setup were
not started. The package build now tests the EXE with a made-up disc whose
directory has the same shape as the real one.

**Launcher profile.** See [LAUNCHER.md](LAUNCHER.md).

**Version after 1.0.4, in work** (2 January). None of it has run in a window yet.

- **Strict VSync** ([strict-vsync.patch](../patches/strict-vsync.patch), from
  ps2nr). "On" shows the newest picture at the next turn of the screen where the
  system can do that. *Strict* lets every picture wait its turn, for a system that
  tears all the same. F1 offers it only where the two differ; in `keys.ini` it is
  `vsync = strict`. `--vsync on`, the start window and the launcher have always
  meant the strict way. Against ps2nr's patch one line is put right: with
  `vsync = off` the log said that the setting was ignored, although it worked.
- **The screen may sleep** while the window is minimized, and when the quick menu
  has been open for five minutes without any input
  ([screen-awake.patch](../patches/screen-awake.patch), from ps2nr).
- **The setup on Linux waits 15 minutes for the system's compiler,** and a compiler
  that is only slow no longer counts as missing. Two tests without a disc.
- **A test can lead the game** picture by picture and with two controllers
  (`test-driver*.patch`), to look at every menu and race.
- **Loops that can only end through a comparison of floating point numbers** were
  searched for in the game program, because one of them held another of my ports
  for ever. Of 7,281 loops, 32 are of this kind. They count up or down in steps
  far larger than a rounding error, except one (`2FD2E0`) that halves a distance
  and ends within 1.0 of its aim. None waits for two results to be equal. This was
  read, not played.

**For version 1.0.4,** 1 and 2 January, not published yet:

- **The setup prepares the vector programs of the whole game,** not only those of
  its one race. `tools/vectors.py` (from my WRC 1 port, with three more rules)
  finds them in the player's own boot program, without an address, so for both
  accepted programs alike. The game's five modules hold 293 places where one can
  start; all 95 that the first race really starts are among them. The setup of
  1.0.3 had 103 programs, and one module with more than 34 was not among them at
  all. I have not seen a scene that uses it.
  A real setup on Linux made 301 programs, the 95 of that race among them. The
  step took eleven minutes on the busy server instead of about five.
- **A setup that stopped in that step keeps what is finished.** Until now it
  threw all its vector programs away and began that step again.
- **The disc image is read beside the game and up to 4 MB ahead**
  ([disc-beside.patch](../patches/disc-beside.patch), from my engine ps2nr,
  commit dfd8b2b). Before, picture and sound stood still at every slow read. The
  game still waits for bytes that are missing, so it sees exactly what it saw
  before.
  - With the real disc, without a window, drawn by the processor, 2 January: the
    films from power-on, 7,200 frames, with every tenth read 0.4 seconds slower,
    and the whole first race to the saved result, 10,480 frames, with every 20th
    read slower. Cycles, 63 pictures, sound, memory card and saved state are the
    same as with the old way of reading and a quick disc. The race ran in two
    halves with a saved state between them.
  - Its own test without game data passes on Windows, Linux and macOS.
  - How much less the game stands still in a window was measured only with an
    earlier form, never released: 13.4 seconds in 135 instead of 32.5, films with
    every tenth read 0.4 seconds slower.
  - Not tried with a real hard disk, on Windows or on macOS.
- **The setup gives a slow computer the time it needs.** Before, it ended the
  unseen first race after an hour in all, whether it moved or not, and the
  missing vector programs were compiled while playing. Now only an hour without
  a new picture, program or log line ends it. It also says how far it is:
  programs first, then pictures of the race. Parts of the code are from my Kaido
  Battle 2 port. Tested with a made-up game and a made-up clock: a race of 2.7
  hours passes, one that stands still ends an hour after its last picture.
  - A real setup with the real disc on Linux, 2 January: it was ended from outside
    after 290 vector programs, went on at the next start, made the last 11 and
    said "301 vector programs ready". The steps were shown all the time, and no
    pictures were left. It counts to 306, because five places hold no program.
- **A start window on Windows** (`packaging/StartWindow.cs` and its test from my
  WRC II Extreme port, `7babe47`, the window unchanged). Started without options,
  the program asks for the disc image, full screen, resolution, VSync, controls
  and graphics interface, and remembers them in `start.txt` in the game's folder.
  Starts with options, also those of RecompLauncher, do not show it. There is no
  choice for 16:9, because the game has none, and the window says so. Full screen
  is not kept by the F1 menu, so "Window" there means a window.
  - The program compiles. `tests/windows_folder.py` uses the window as a player
    would, on GitHub's Windows machine, and passes there (`7bb6719`). Not seen on
    a player's PC.
- **Auto for the resolution waits for the compiler**
  ([auto-compiling.patch](../patches/auto-compiling.patch), from my TOCA Race
  Driver 3 port, `61414bf`, by way of WRC II Extreme). While vector programs are
  compiled, the game is slow. Auto took that for a slow graphics card, went from
  2x to 1x and stayed there until the game was closed. Such pictures no longer
  count. `ps2autoscaletest` checks the rule without a game. Its limit, 200 slow
  calls a picture, was measured in TOCA Race Driver 3 only; not seen in this game.
- **The release AppImage of 1.0.4** (`e267673`) over a folder that 1.0.3 had set
  up, 2 January, on a very busy computer without a graphics card: the setup was
  ended from outside six times and went on each time, "301 vector programs
  ready"; memory card, keys and quick saves stayed the same, byte for byte, also
  after a start of 60 pictures. The build of 1.0.3 was removed.
- **Not fixed in 1.0.4:** in one of those parts the tiny test program of
  `tools/linux_tools.py` took longer than its two minutes. The setup then took
  the system's compiler for missing and downloaded the build tools, which the
  next part did not use and the clean-up did not remove.
- **The first race against 1.0.3,** with the finished 1.0.3 and a build of
  `7bb6719`, 2 January: cycles, 27 pictures, sound and memory card are the same.
- The fix for dark shapes on the road that other ports needed (`ERCPR`) is not
  taken: the boot program does not contain that instruction.

**Release 1.0.3** (`7edec6e`, 1 January,
[run 52980078454](https://github.com/PipeKnight/the-fast-and-the-furious/actions/runs/52980078454)).
The finished, signed files were tested with the real disc before publication:

- Linux, update: the AppImage over a folder that a trial build of 1.0.2 had set
  up. The setup was broken off after 16 minutes, left no process behind and went
  on at the next start. Memory card, keys and quick save stayed the same, byte for
  byte. A folder set up by the published 1.0.2 was not tried.
- Windows, under Wine: the EXE recognises the disc and refuses two other games
  and a file that is no disc. Its whole setup in `Games [1] José Ł Ж`, broken off
  after 16 minutes, with its temporary folder deleted, goes on and ends; 1.0.2
  stopped there with "cmake ended with code 1". 472 MB are left after the
  clean-up, a second setup finds the game ready, and the game starts.
- Closing the window, or killing the game, while three compilers work: none is
  left a second later. With 1.0.2 all three went on. On Linux.
- The first race from power-on to the saved result: sound and memory card are the
  same as in 1.0.2, byte for byte.
- In a window on an NVIDIA card with Vulkan: a quick save of an earlier version
  loads, the car drives, nitrous and pause work, and the saved profile loads.
  The mipmap test agrees with the software renderer on that card.
- Not run: an update of an existing installation on Windows, a real Windows PC
  and a Mac.

What is new in it, tested with earlier builds of this version:

- F1 has the page "Display settings" of my Battle Gear 3 port
  ([f1-display-settings.patch](../patches/f1-display-settings.patch)). Seen in
  the first race on an NVIDIA card with Vulkan, on a virtual screen and with real
  keys: window size, VSync, less input lag and show speed count at once and are
  still set at the next start; quick save, quick load and F11 after that; settings
  from outside win, and the page shows them as locked.
- With "Less input lag" no picture waits to be drawn, but leaving out pictures on
  a computer that is too slow asked for two waiting ones on more than four logical
  processors. [picture-skip-short-queue.patch](../patches/picture-skip-short-queue.patch)
  lets the comparison of the times decide there. In 20 seconds of the first race
  on the busy server 72 of 257 pictures were left out with the setting and 79 of
  267 without; `ps2pictureskiptest` checks the rule.
- With the software renderer the race ran at one to two pictures a second there,
  too slow to say anything about leaving out pictures.
- The game reads accelerator and brake as analog over the whole range, so the
  triggers go through unchanged: the first effect is between pressure 1 and 4,
  and only 255 is full. Speed after 100 pictures from a standstill at pressure 0,
  80, 128, 192 and 255: 0, 5, 10, 17 and 27 mph. Measured with 21 pressures for
  each pedal, one car and one road, without a real controller.
- Smaller texture levels come from the right place in memory
  ([mip-addresses.patch](../patches/mip-addresses.patch), from my Tokyo Xtreme
  Racer 3 port). The first race sets the bit that this is about 254,000 times.
  I compared every 40th picture up to frame 8,640, after the finish, before and
  after the change with the software renderer: 69 of 216 differ, all from the
  film before the race on. A far billboard that was blank white shows its poster
  now; walls, barriers and toll booths differ in small details. I have no picture
  of a console to compare with.
- When the game is closed, the compilers of late vector programs end with it, on
  Linux and macOS as well, and a game that is waiting for one closes at once
  ([stop-compilers.patch](../patches/stop-compilers.patch), from my WRC II Extreme
  port). `ps2exitcompilerstest` checks it without a game.
- A clean-up that was ended by force no longer leaves a temporary folder behind.
- Not run: the page on real Windows, on a Mac and on a screen that offers Mailbox;
  how much less input lag there is in this game.

**Release 1.0.2** (`6468475`, 31 December,
[run 52758156552](https://github.com/PipeKnight/the-fast-and-the-furious/actions/runs/52758156552)).
The published files were downloaded again and are the same as the tested ones.
Tested before publication, with the real disc where it says so. The first two
points are about the finished files themselves; the others ran with earlier
builds of this version, since which only the Windows start program, the setup
and the tests have changed:

- The tools and runtime sources in the AppImage, the tarball, the Windows EXE
  and the Mac ZIP come from that commit; the launcher profile is the same as in
  1.0.1. The DMG was not opened in this check.
- The EXE under Wine with the real disc: whole setup in a folder named
  `Games [1] José Ł Ж`, 19 minutes, 472 MB after the clean-up, a second setup
  finds the game ready, and it starts. The build tools were put there
  beforehand. It refuses two other games and a file that is no disc.
  The first run of that disc check stopped after the right disc: Wine's empty
  PowerShell reported success without making the folder of the tools, and the
  program wanted to delete a note in it. The real installer makes that folder
  first; with it in place the check passed. A first setup from nothing with a
  real download has not been run with this program on a real Windows.
- The move under Wine with the real game: refused while only the game itself
  still runs, then done with the player's files unchanged, and a start in the new
  place without a new setup.
- First seconds of the first race with vector programs that were compiled only
  then: nine pictures the same as with prepared ones, drawn by the processor.
- Update over a folder of 1.0.1 with the AppImage: card, keys and quick saves the
  same; the compiled game shrank from 409 to 69 MB.
- Window on an NVIDIA card with Vulkan, in that folder: old quick save, driving,
  nitrous, pause and the profile from the memory card, by the pictures.
- First Career race, 10,480 frames, 1.0.1 twice and 1.0.2 once: sound and memory
  card are the same byte for byte.
- GitHub's Windows machine, without the game: choosing and moving the folder, and
  CMake and Ninja downloaded again after the clean-up and used for a build in a
  folder with brackets. A build in a folder with the letters Ł and И passes there.
- Square brackets in the path stopped the setup under Wine, because CMake did not
  find its own files. According to my other ports real Windows does not have this
  fault. CMake runs from a copy in such a folder on both.
- A setup broken off while it compiles, with the finished EXE under Wine: in an
  ordinary folder it goes on. In a folder with `[` it goes on only while the copy
  of CMake from the start before is still in the temporary folder; otherwise every
  further start ends with "cmake ended with code 1", because the build folder names
  that copy. After `cache\setup` was deleted, the setup compiled again.
- Not run: the game on a real Windows PC with a graphics card, a player's whole
  download after the clean-up, a Mac.

**Release 1.0.1** (`f9be53c`, 29 December,
[run 52483840292](https://github.com/PipeKnight/the-fast-and-the-furious/actions/runs/52483840292)).
The finished packages were tested with the real disc on Linux before they were
published; the published files have the same checksums:

- The tools and runtime sources in the AppImage, the tarball, the Windows EXE
  and the Mac ZIP come from that commit. Against 1.0.0 only the expected files
  differ; the launcher profile is the same. The DMG was not opened.
- Update over a folder of 1.0.0: the setup ran again, card, keys and quick saves
  stayed the same. Setup in an empty folder with an odd name, start with every
  setting of the launcher profile.
- First Career race, 10,480 frames, 1.0.0 twice and 1.0.1 once: sound and memory
  card are the same byte for byte.
- Window on an NVIDIA card: old profile and quick save loaded, driving, keys,
  pause, and from 1x to 2x in the F1 menu during the race.
- The EXE under Wine recognises the disc and refuses two other games and a file
  that is no disc.
- Not run: the game on a real Windows PC with a graphics card, the shorter start
  with the old shader compiler FXC, a Mac.

**Work on version 1.0.1** (28 and 29 December), Linux, NVIDIA card on a busy
server:

- *Start from a launcher on Windows.* For `--direct` the Windows program closes
  its own console. The number of the closed console input stayed behind and went
  on to Python, which copies the input for every program whose output it
  redirects. Windows then answers "[WinError 50] The request is not supported",
  or error 6: the setup is complete, but the game does not start. Players
  reported it for two of my other ports; the program is the same here. Now it
  hands on an empty input, and every start in the tools names one. From the
  Kaido Racer port, where the tests passed on Windows Server 2022 and 2025. A
  test compiles the real `Launcher.cs` and starts it in four ways, on Windows
  only; another one reads the source of all packaged tools and runs everywhere.
- *Windows without DXC* (`old-compiler-last.patch` from the WRC 3 port). The
  finished `ps2run.exe` under Wine chose Vulkan on the NVIDIA card, once without
  the two DXC files and once with a Direct3D 12 that does not work. With DXC it
  still takes Direct3D 12.
  `switches.txt` with `PS2_GPU_BACKEND=vulkan` or `dx12` picks by hand, seen in
  both directions. Not run on a real Windows PC with a graphics card.

- *First picture.* The start built the graphics programs of all four
  resolutions before it showed anything. Now it builds the chosen one, and the
  others in a thread while the game runs. With an empty driver cache the game
  started after 4.0 to 4.9 seconds (8 starts) instead of 15.6 to 26.8 (6
  starts); with a filled one both take about a second. The note "Preparing the
  graphics card" came after 1.9 to 2.8 seconds; until then the window is black.
- *Change of resolution* in the quick menu, from a paused race to 3x. Built
  when it is asked for, the numbered pictures after the change (every 60th)
  are the same as with everything built before the first picture. Built in the
  background, the window was filmed instead: 65 of 82 different pictures were
  also in the film of the old way, 44 of 75 when the change came while the
  thread was busy, and none of a run that stayed at 1x. The menu moves, so two
  films never catch all the same moments. With an empty driver cache and a
  busy thread the change took 10 seconds and, under more load, longer; a note
  stands over the picture meanwhile.
- *In a race* the background work showed no clear effect: 3.2 % of the
  pictures took longer than 33 ms with it and 2.0 % without, the longest 74
  and 46 ms, on a server where other work went on.

- *Finished Direct3D 12 shaders kept on disk* (`dxc-cache.patch`, Windows).
  The graphics library has Microsoft's compiler DXC make them again in every
  process. Now they stay in the folder `shaders-dx12` beside `dxcompiler.dll`.
  Tested under Wine with the real library, the real DXC and Direct3D 12 through
  vkd3d-proton on a software card, in a small program: the first start compiled
  one shader, the second read it from the disk and compiled none, and a damaged
  file was thrown away and made again. A test without a card passes on Linux
  (19 checks) and under Wine with DXC (30 checks). The old compiler FXC, used
  only when the two DXC files are missing, gains nothing.

- *The finished `ps2run.exe` on Direct3D 12,* the same way under Wine: the
  setup's step kept 40 shaders for the four resolutions. The next start read its
  10 from the disk and compiled none, 1.9 seconds instead of 11.1 on a busy
  server. The other three resolutions then followed in the background, also
  without a new shader. The picture went through SDL and nobody looked at it:
  a window that shows Direct3D 12 itself crashes inside Wine's own files, with
  these shaders kept or not.

- *Whole first Career race* from power-on to the saved result, on the graphics
  card at 1x: all 262 pictures (every 40th) and the memory card are the same as
  before the two changes. The sound was not compared.
- *Count of the vector programs* in the setup: it added up the places it had
  asked for instead of the programs made, so one place that cannot be compiled
  would have told the player that something is missing. In the setups looked at
  both numbers were the same. Corrected as in the Battle Gear 3 port, with its
  test; the old code fails that test.

Not tested: showing the picture through Direct3D 12 with these two changes, FXC,
Metal, a real Windows PC or Mac.

**Release 1.0.0** (`cfc112a`, 27 December,
[run 52159634289](https://github.com/PipeKnight/the-fast-and-the-furious/actions/runs/52159634289)).
The finished packages were tested with the real disc before they were
published; the published files have the same checksums:

- *Contents:* six checksums right; AppImage and tarball equal to the commit,
  the runtime sources too, apart from line ends in one notice; the EXE in the
  Easy Setup ZIP is the portable one.
- *AppImage over a folder of 0.1.2* with a card, a changed key and a quick
  save: the old build was replaced in 21 minutes on shared cores, 103 vector
  programs and the graphics card ready. Card, keys and quick save stayed the
  same byte for byte. An untouched key file of 0.1.2 got the driving keys.
- *Fresh setup as the launcher calls it,* in a folder named
  `it's (me) & co`: 24 minutes, then a start with every launcher setting.
- *In a window on the graphics card,* pictures looked at: in the updated
  folder the quick save loads with F8, race, nitrous and pause menu work with
  the player's own keys, and the saved profile leads to the main menu. In the
  fresh folder the note "F1: menu and quit", driving, nitrous, looking back,
  braking and pause with the new keys, and the quick menu.
- *The Windows EXE under Wine* recognises the disc, begins the setup and
  refuses two other games and a file of zeros. Wine cannot run the setup
  itself.

Not part of it: the setup on a real Windows PC, a Mac beyond the checks on
GitHub, AMD and Intel graphics cards, sound by ear and a real controller.

**Release 0.1.2** (`bef8f68`, 26 December,
[run 51951589802](https://github.com/PipeKnight/the-fast-and-the-furious/actions/runs/51951589802)).
The finished packages were tested with the real disc before they were
published:

- *Contents:* six checksums right; AppImage and tarball equal to the commit,
  the runtime sources too, apart from line ends in one notice; the EXE in the
  Easy Setup ZIP is the portable one.
- *AppImage over a folder of 0.1.1* with a card, a changed key and a quick
  save: the old build was replaced in 16 minutes on shared cores, no build
  tools were fetched, and all three stayed the same byte for byte, also after
  playing.
- *In a window on the graphics card,* in that folder, pictures looked at: the
  quick save of 0.1.0 loads with F8, race, nitrous and pause menu work, and
  the saved profile loads up to the loading screen of Career Mode.
- *The Windows EXE under Wine* recognises the disc and refuses two other games
  and a file of zeros. The setup was not run there.

Not part of it: a real SteamOS, AMD cards, a Mac, the setup on a real Windows
PC, sound by ear and a real controller. Found afterwards: on Linux the setup
stops in a data folder whose path has an apostrophe, round brackets or `&`.

**Release 0.1.1** (`8d7ae65`, 26 December). The finished AppImage was tested
on Linux with the real disc before it was published:

- *Empty home folder:* checksums, profile, tools and runtime sources equal to
  the commit, a wrong file refused, the setup with 103 vector programs and the
  graphics card prepared, 19 minutes on four shared cores, and a start with
  every choice of the launcher profile.
- *Over a folder set up by the published 0.1.0,* with the card of the won
  race, a changed key and a saved state written by 0.1.0's program: the old
  build was replaced, and all of them stayed the same byte for byte, also
  after playing.
- *In a window on the graphics card,* in that folder, at 2x, pictures looked
  at: the state of 0.1.0 loads with F8, the changed key accelerates, nitrous
  and the pause menu work, and the saved profile loads up to the loading
  screen of Career Mode.
- In turns in the same window 0.1.0 and 0.1.1 were equally fast: 11 to 13
  pictures a second at 1280x960 and 60 at 320x240. The virtual screen shows
  large windows slowly.

Not part of it: the Windows and macOS packages with a disc, sound by ear and a
real controller. When the display server ends before the game has closed, the
game reports a crash while it closes; seen only when the test ended them in
that order.

**Release 0.1.0** (`d3c446f`, 25 December). The published AppImage was tested
on Linux with the real disc and an empty data folder: checksums, runtime
sources equal to the commit, a wrong file refused, the setup in 20 minutes on
four shared cores, a start with every choice of the launcher profile, and the
card of the won race read where the profile says.
`host-uploads.patch` was compared in the first race: normal and with the change
forced after 200 uploads, 17 pictures, sound and final state were equal. The
driver fault it works around has not been seen in this game.

Reported by others, not verified here:

- A player with a Core i7-12700K and a GeForce GTX 1080 Ti reports that the
  game runs great at 2x and slows down a little at 3x.
  The card is the likelier limit: the faster one above needs 12.5 to 13.4 of
  16.7 ms at 3x. The drawing thread is not ruled out. `PS2_FRAME_LOG=frames.txt`
  in `switches.txt` would tell: its last column is the card's time.
- AntAir267's port of `SLUS_214.49` (AntStation runtime) boots to the title,
  saves a profile and drives the first Career race at about 1.5 FPS with a
  software renderer. Movies are skipped and sound is unchecked.
- A player of ps2-native-recomp v0.0.5, the backend used here, reported 55–60
  FPS at 480p and 30–40 FPS at 720p on a GTX 970 and Ryzen 5 2600X, with drops
  to 5–10 FPS after loading. Its author attributes the drops to code being
  translated on first use.
