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
  [routes/first-race-win.txt](../routes/first-race-win.txt) lists its presses
  and has not been run in one piece from power-on yet.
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

**Sound.** The guest writes sound during the race (mean -16.3 dB, peak
-0.8 dB over 47.5 s). Only levels were measured. Nobody has listened to it.

**Possible defect.** While the introduction shows subtitles, a faint grey
strip is visible below the letterboxed picture. Not compared with the original.

**Speed.** The game is too slow on weak processors. A first measurement on
the E-cores of an i5-13500 (24 December, build `a8cb823`) gave 69 FPS at 1x on
eight cores and 51 on two. Its range began on the loading screen, so **the
race itself is slower than those averages**. The pictures also went through
SDL's software renderer because the server has no screen, about 4.5 ms per
frame that a player does not have. `tools/perf.py` now accepts only racing
frames, lists processor time per thread and measures that step separately.

Reported by others, not verified here:

- AntAir267's port of `SLUS_214.49` (AntStation runtime) boots to the title,
  saves a profile and drives the first Career race at about 1.5 FPS with a
  software renderer. Movies are skipped and sound is unchecked.
- A player of ps2-native-recomp v0.0.5, the backend used here, reported 55–60
  FPS at 480p and 30–40 FPS at 720p on a GTX 970 and Ryzen 5 2600X, with drops
  to 5–10 FPS after loading. Its author attributes the drops to code being
  translated on first use.
