# The Castles of Dr. Creep – HD Edition

An HD remaster of **The Castles of Dr. Creep**, the 1984 Commodore 64 classic by Ed Hobbs,
for Windows. The original game logic still runs underneath, so every castle, puzzle and
timing plays exactly as it did on the C64; on top of it a new renderer redraws every
frame in high resolution.

Based on the open source C++/SDL2 reimplementation by Robert Crossfield (segrax/DrCreep).

## Features

- **Redrawn castles**: every room gets a themed backdrop (libraries, dungeons, alchemy
  laboratories, boiler rooms, crypts, mausoleums, forges...), with walkways, ladders,
  poles, doors, trapdoors, force fields, ray guns, teleport booths and lightning machines
  drawn and animated in HD.
- **New characters**: shaded players, mummies and Frankenstein's monsters with smooth
  walk cycles, and death animations of their own.
- **Sound**: new music and effects, and a discreet room ambience (dripping water,
  gears, a ticking clock, steam, distant chains, wind among the tombs...).
- **Castle selection at a crossroads**: a crooked signpost with a carved board for each
  castle, plus a Tutorial castle that explains every object one room at a time.
- **Comfort**: save and load from the castle map, best times kept between sessions,
  easy mode, unlimited lives, a short safe moment when entering a room, and keys marked
  on the map.
- **Controls**: keyboard for two players (WASD and arrows) and PlayStation / Xbox
  gamepads, even mixed.
- Full screen or resizable window, optional GPU rendering, and a printable PDF manual.

## Requirements

- Windows 10 or 11 (64 bit).
- A disk image of the original game (`.d64`), placed in `data/`. It is not included
  in this repository.

## Credits

Original game by Ed Hobbs (Broderbund, 1984). Reimplementation by Robert Crossfield.
HD graphics, sound and new features: see the in-game credits (F5). Fonts from
Google Fonts (SIL OFL); music by Kevin MacLeod (CC BY 4.0); sound effects from
SoundDino and CC0 packs; some artwork generated with AI tools (Magnific, SpriteCook).

## License

GNU General Public License v3 (see `License.txt`).
