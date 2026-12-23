# Development status

## 2026-12-23 · Boots to the title screen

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

**Seen in captures** (Ubuntu 24.04, software renderer, VU interpreter):
logo, legal screens, Bandai Namco and Eutechnyx movies, memory card check,
loading screen, title screen with "Press Start". No dispatch misses.
[Boot samples](../tests/boot-ntsc.sha256) cover the first 600 frames
(2,949,135,387 cycles) of one run.

**Not seen yet:** menus, profile, any race. Sound has not been checked.

Reported by others, not verified here:

- AntAir267's port of `SLUS_214.49` (AntStation runtime) boots to the title,
  saves a profile and drives the first Career race at about 1.5 FPS with a
  software renderer. Movies are skipped and sound is unchecked.
- A player of ps2-native-recomp v0.0.5, the backend used here, reported 55–60
  FPS at 480p and 30–40 FPS at 720p on a GTX 970 and Ryzen 5 2600X, with drops
  to 5–10 FPS after loading. Its author attributes the drops to code being
  translated on first use.
