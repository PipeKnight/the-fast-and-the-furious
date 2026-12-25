Not released yet. I collect here what changes after [0.1.0](RELEASE-0.1.0.md); so far:

- When the computer stays too slow for three seconds, the game leaves out
  pictures instead of running in slow motion, as long as that helps clearly.
  Game and sound go on in full. In the first race on two slow processor cores
  at 3x an earlier form of this gave 58 instead of 49 fields a second. A
  computer that is fast enough leaves out nothing.
- The setup prepares eight more vector routines that the first race does not
  use, so later scenes need not stutter while they are compiled. Thanks to
  AntAir267, who found the table.
- Drawing takes less processor time: about a sixth less in the drawing thread
  in the first race. The picture is the same.
- If uploads to the graphics card become very slow, as a driver fault did in
  another of my ports, the game notices and takes another way.
- The game also starts on a computer without a working sound driver, and its
  speed is right without sound.
- Full screen on Linux without a window manager fills the screen instead of
  cutting off most of the picture.
- The setup now also prepares the graphics card, so the window stays black for
  less time at the first start: 2 to 3 instead of more than 20 seconds on my
  busy test computer (Linux, NVIDIA). Other cards and systems are not tested.
