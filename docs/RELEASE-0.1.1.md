Not released yet. I collect here what changes after [0.1.0](RELEASE-0.1.0.md); so far:

- When the computer stays too slow for three seconds, the game leaves out
  pictures instead of running in slow motion, as long as that helps clearly.
  Game and sound go on in full. In the first race on two slow processor cores
  at 3x an earlier form of this gave 58 instead of 49 fields a second. A
  computer that is fast enough leaves out nothing.
- The setup prepares eight more vector routines that the first race does not
  use, so later scenes need not stutter while they are compiled. Thanks to
  AntAir267, who found the table.
