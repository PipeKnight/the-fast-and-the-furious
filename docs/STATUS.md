# Development status

## 2026-12-23 · Repository prepared, disc not examined yet

The pinned backend and its patch stack apply cleanly. No game code has been
translated or run.

Reported by others, not verified here:

- AntAir267's port of `SLUS_214.49` (AntStation runtime) boots to the title,
  saves a profile and drives the first Career race at about 1.5 FPS with a
  software renderer. Movies are skipped and sound is unchecked.
- A player of ps2-native-recomp v0.0.5, the backend used here, reported 55–60
  FPS at 480p and 30–40 FPS at 720p on a GTX 970 and Ryzen 5 2600X, with drops
  to 5–10 FPS after loading. Its author attributes the drops to vector code
  being compiled on first use.
