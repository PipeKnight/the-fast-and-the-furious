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

**Packages.** [Run 51638108911](https://github.com/PipeKnight/the-fast-and-the-furious/actions/runs/51638108911)
(24 December, `15ca9c9`) built the Windows, Linux and macOS packages, started
their entry points, built and ran the packaged runtime with a made-up program
on each system and compared the contents. Game data was not involved.

**Sound.** The guest writes sound during the race (mean -16.3 dB, peak
-0.8 dB over 47.5 s). Only levels were measured. Nobody has listened to it.

**Possible defect.** While the introduction shows subtitles, a faint grey
strip is visible below the letterboxed picture. Not compared with the original.

**Speed.** In the first Career race the game holds 60 FPS at 1x on eight
efficiency cores of an i5-13500 and is just above it at 2x. On two of these
cores it stays below 60. Measured on 24 December on an otherwise idle machine
with an NVIDIA RTX 4000 SFF: 389 race frames, AVX2, speed limit off, two runs
each, without the server's software picture.

| Build `d686d11` | Average FPS | 1 % low | Frames over 16.7 ms |
|---|---|---|---|
| 1x, 8 cores | 81.6 / 79.9 | 58.1 / 58.2 | 1 / 1 |
| 1x, 2 cores | 54.1 / 54.4 | 35.9 / 37.0 | 272 / 273 |
| 2x, 8 cores | 65.2 / 62.6 | 50.3 / 47.8 | 41 / 112 |
| 2x, 2 cores | 44.2 / 43.4 | 30.6 / 29.0 | 370 / 359 |

The same race on 25 December, now 1,239 frames from the start signal, at the
game's own speed on an idle machine, with and without `picture-skip.patch`.
100 % is 59.94 fields a second:

| Cores, scale | Pictures left out | Speed | Slowest 5 % (fields a second) | Seconds below 58 fields |
|---|---|---|---|---|
| 2, 1x, off | none | 99 / 99 % | 57.5 / 57.4 | 0 of 20 |
| 2, 1x, on | 0 | 99 / 99 % | 57.9 / 56.1 | 0 of 20 |
| 2, 2x, off | none | 97 / 98 % | 44.4 / 43.8 | 3 / 4 of 20, lowest 52 |
| 2, 2x, on | 84 / 87 of 1,299 | 100 / 100 % | 46.6 / 46.6 | 0 of 20 |
| 4 and 8, 1x and 2x, on | 0 | 100 to 101 % | 59.8 to 60.1 | 0 of 20 |

Without the speed limit two cores reached 74 at 1x. This is a longer part of
the race and a later build than in the first table, so the two do not compare.
The patch got its check for a gain after this measurement (see below).

Build `b1a9d70`, before the later backend patches, gave 70 at 1x and 62 at 2x
on eight cores, 50 and 41 on two. SSE4.1 was about as fast as AVX2 there and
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
  that do not copy every picture back from the card. All figures above were
  taken with that copy, which a real window does not need.

- `vu1-add-immediate-guard.patch` makes sums with the VU1's I register drop
  the bits the console's adder drops. Without it dark surfaces lit up in WRC 3.
  Here no pixel changed in the compared pictures of the first race and the
  garage, and no dark area was lit up before or after. Two million sums equal
  the exact model with SSE2, SSE4.1 and AVX2. Compiled and interpreted
  programs left the same pictures, sound and state.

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
  If the game stays behind anyway, the patch compares a second with and one
  without, and pauses for half a minute where it gains less than 7 %. That
  rule was tried on a made-up computer in a test program: fast ones left out
  nothing, a slow drawing part was helped, and a game program too slow by
  itself went back to all but 3 % of its pictures. Computers slower than the
  two cores above have not been measured.

**Windows package under Wine.** With the packaged Python, Clang, CMake and
Ninja for Windows, the package contents built the game from the real disc in 25
minutes on four shared cores: 218 units, 95 vector programs. The unseen race
stopped after 9,700 pictures at the same clock cycle as on Linux
(47,677,553,133). A later start used the finished build and drew 120 frames in
a window through SDL. Wine lacks `curl.exe` and a real PowerShell, so the tools
and three libraries had been put in place before, with their checksums
verified. The EXE itself needs .NET and was not started there.

**Launcher profile.** See [LAUNCHER.md](LAUNCHER.md).

**Release 0.1.0** (`d3c446f`, 25 December). The published AppImage was tested
on Linux with the real disc and an empty data folder: checksums, runtime
sources equal to the commit, a wrong file refused, the setup in 20 minutes on
four shared cores, a start with every choice of the launcher profile, and the
card of the won race read where the profile says.
`host-uploads.patch` was compared in the first race: normal and with the change
forced after 200 uploads, 17 pictures, sound and final state were equal. The
driver fault it works around has not been seen in this game.

Reported by others, not verified here:

- AntAir267's port of `SLUS_214.49` (AntStation runtime) boots to the title,
  saves a profile and drives the first Career race at about 1.5 FPS with a
  software renderer. Movies are skipped and sound is unchecked.
- A player of ps2-native-recomp v0.0.5, the backend used here, reported 55–60
  FPS at 480p and 30–40 FPS at 720p on a GTX 970 and Ryzen 5 2600X, with drops
  to 5–10 FPS after loading. Its author attributes the drops to code being
  translated on first use.
