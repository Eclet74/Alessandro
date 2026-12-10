# HD graphics: things to review

Style target: see riferimenti/OBIETTIVO-GRAFICO.md (images obiettivo-1/2, mood-1).

## Open

### Characters (user requests, 10/12/2026)

- **More shaded, three-dimensional sprites**: in the prompts ask for volumes modelled by light and
  shadow (light from the upper left like the rooms, form and cast shadows, no flat cartoon
  colours), so the characters blend with the rooms.
- **Mummy**: bandages more beige / aged linen; now they are too green.
- **Player**: the frames are fine, but it should be redrawn with more three-dimensionality. It holds
  something like a torch: either add a translucent light beam or remove it.
- **Second player**: make it more distinct, turning it into a woman (as in the reference
  riferimenti/mood-1.webp).
- **Walker stride**: the game moves the mummy and Frankenstein 2 px per frame with 3 frames per
  cycle: in the stride poses the feet must be only a few pixels apart (about 4 on a 20 px
  figure), otherwise the feet slide. legrig.narrow_stride closes the generated strides; better
  to ask for short, shuffling steps in the prompt already.

### Rooms and objects

- **Ray gun beam** (user, 10/12/2026): the beam leaving the gun is not aligned with the gun
  sprite; check its starting point against the HD gun.
- **Lightning machine tube** (user, 10/12/2026): improve the tube where it connects to the
  walkway: the change from the flat 2D piece to the isometric walkway looks bad.
- **Lightning machine**: the supports above the spheres are still C64 graphics (purple/white
  zig-zag).
- **Ladders cut at the top** (user, 10/12/2026): some ladders stop exactly where the walkway ends,
  so they look interrupted at the top.
- **Room themes** (user, 10/12/2026): the walkway materials per room colour are done (0.21.0);
  still to do: typical props for each theme (alembics, Tesla coils, pipes letting off steam...).
  The castles use 12 room colours: 0 black (3 rooms), 3 cyan (11), 4 purple (15), 5 green (23),
  6 blue (27), 7 yellow (20), 8 orange (22), 10 light red (30), 12 grey (21), 13 light green (13),
  14 light blue (24), 15 light grey (8).
- **Switches** (user, 10/12/2026): make the different kinds of switch easier to tell apart
  (trapdoor control, conveyor control, ray gun control, lightning switch, force field timer,
  doorbell): today several look alike.
- **Exit door**: still has the stepped C64 roof.
- **Ray gun rail (gfx 109)**: looks like a column of stacked pieces.
- **Force field timer (gfx 63)**: the dial must leave the countdown digits readable (gfx 64 stays
  original because it changes during the game).
- **IDs still without an HD version**: 10-21, 37, 42, 45, 55, 56, 64, 65, 113 (colour only),
  115-120, 123, 124, 146-150, 155, 157-159.

### Audio

- No open items.

### To test in the game

- Frankenstein sliding down a pole, and chasing in the title scene.
- Conveyor control (only its idle look was checked).
- Loading a saved game (saving from the map works).

## Done

- Missing sound effects (0.23.0): trapdoor opening/closing, doorbell, lock, walking through a
  door, ray gun moved by a player, pole slide, force field back on, one sound per kind of death.
  Possible later additions: footsteps and ladder rungs (left out: heard all the time).
- Force field (0.22.0): emitter nozzle centred on the beam and the emitter hung from the front face
  of the walkway, with oblique depth; the beam is pinched between the nozzle and a receiver set
  into the walkway below (oblique ring, lens, additive light; dark when the field is off).
- Conveyor ends (0.22.0): the top of the belt ends along the oblique seams of the walkway slabs,
  with steel end frames, instead of a vertical cut.
- Renderer rewrite (8/12/2026): sprites no longer clipped by the C64 masks, HD images in front
  via "davanti gfx ID"; the player climbs in front of the ladders.
- In-game text with TrueType fonts (Cinzel / Josefin Sans), all in English.
- Trapdoors (closed/opening/open), trapdoor switch, lightning lever.
- Doorbells, force field timer, ray gun control (lit up/down arrows), conveyor control.
- Conveyor belt with animated rollers, ray gun rack with the gear that follows the gun (gears.py),
  force field emitter, mummy tomb (tomb.py), HD castle map, time with TrueType fonts.
- Procedural stone walkway slabs with smooth oblique edges; pole holes (buco_37) and ladders
  crossing walkways (gfx 44) redrawn.
- Poles: continuous iron/steel cylinder (gfx 36), dedicated pose for sliding (sprite 38).
- Teleport booth with layers (teleport.py, 0.6.0) and receivers; doorbells as a push button with
  a bell.
- Backdrop: continuous castle wall (sorgenti_ai/backdrop.png).
- Title and instruction screens in modern style (screens.py), with the audio credits.
- Walk cycles with a passing pose (legrig.py); stride closed for the mummy and Frankenstein
  (legrig.narrow_stride, 0.20.0).
- Ladders in copper/wood instead of the white C64 ones.
- Frankenstein redrawn and new worn isometric coffin with technical parts (coffin.py, 0.20.0).
- Knocked-out death pose: clean figure, one hat, stars above the head (0.20.0).
- Audio (7/12/2026): music and effects, see tools/audio and run/data/audio.
- Walkway variety (0.21.0, walkways.py): one of 16 tile variants per position (cracks, iron
  plate, chipped edge, drain grate, moss, worn hollow, plain tones).
- Walkway material per room colour (0.21.0, materials.py): stone, mossy stone, wood, brass,
  steel, copper with verdigris, tiles, bricks, cobblestones, marble, iron grating, basalt.

## Technical notes

- Magnific, free plan: 20 images a day, references of type `image` only. Downloads come from
  `pikaso.cdnpk.net`.
- Rebuild the pack: `python3 build_hd_pack.py drcreep.d64 output --preview preview.png`.
- AI sources on a magenta `#FF00FF` background in `sorgenti_ai/`.
- Audio: every effect goes through `cCreep::sound_PlayEffect()` (13 IDs in `creep.h`); the music
  is the emulated SID (MUSIC0-8 read from the D64) or the files in run/data/audio.
