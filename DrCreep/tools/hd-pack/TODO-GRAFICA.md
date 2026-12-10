# HD graphics: things to review

Style target: see riferimenti/OBIETTIVO-GRAFICO.md (images obiettivo-1/2, mood-1).

## Open

Ordered from the most visible / impactful changes to the simplest and quickest ones.
Items marked "audit" come from the general visual check of 10/12/2026 (castles 1-9,
rooms 0/4/8 and others).

### A. High impact (large work)

1. **More shaded, three-dimensional characters** (user, 10/12/2026): in the prompts ask for
   volumes modelled by light and shadow (light from the upper left like the rooms, form and cast
   shadows, no flat cartoon colours), so the characters blend with the rooms. The player frames
   are fine but need the same treatment; it holds something like a torch: either add a
   translucent light beam or remove it. Walker stride note for the new sprites: the game moves
   the mummy and Frankenstein 2 px per frame with 3 frames per cycle, so in the stride poses the
   feet must be only a few pixels apart (about 4 on a 20 px figure), otherwise they slide;
   legrig.narrow_stride closes the generated strides, but ask for short, shuffling steps in the
   prompt already.
2. **Room themes and backdrop variety** (user + audit): every room shows the same backdrop (the
   same pipe column and cobwebs on the right, large empty walls), so all rooms look alike.
   Walkway materials per room colour are done (0.21.0); still to do: typical props for each
   theme (alembics, Tesla coils, pipes letting off steam...) and backdrop variants per theme or
   per castle. Room colours used: 0 black (3 rooms), 3 cyan (11), 4 purple (15), 5 green (23),
   6 blue (27), 7 yellow (20), 8 orange (22), 10 light red (30), 12 grey (21), 13 light green
   (13), 14 light blue (24), 15 light grey (8).
   **One backdrop per room** (user, 10/12/2026): each room gets its own backdrop matching its
   kind of environment (laboratory, crypt, machine room, ...). First step, decided by the user:
   assign a theme to every room, taking into account the walkway material it already has (list
   of all 217 rooms with suggested themes: ROOM-THEMES.md, "Chosen" column to fill in); then
   generate the backdrops (style per riferimenti/) and load the right one per room.
   Backdrop elements (user, 10/12/2026): mostly set in niches cut into the wall (wide alcoves
   for large pieces; torches, signs, windows directly on the wall). ROOM-THEMES.md lists 3-5
   candidates per room with placement and animation class; a room shows only those that fit in
   the free wall (find the free areas from the walkway / ladder / pole / door / object boxes of
   the room, never overlap them). Only some are animated: loops for flames, bubbles, fog, gears;
   occasional short events for sparks, flashes, a rat; the rest static.
   Backdrop kit (user, 10/12/2026): in scale with the game (8x like the props, stone courses
   sized on the 21 px characters) and made of seamless modular pieces (wall tiles, niche frames,
   contents, wall pieces, strips) composed per room with the animated blocks: see "Backdrop
   kit" in ROOM-THEMES.md.
   **Minimal animated details** (user, 10/12/2026): once the themes are set, add small
   decorative animations to the rooms (e.g. bubbling alembics, flickering torches or lamps,
   dripping water, steam puffs, sparks, a scurrying rat). Purely cosmetic: they must not
   interact with the game (no collisions, no effect on gameplay or timing) and must stay
   subtle so they do not distract from or hide the playable elements.
3. **Switches and control panels** (user + audit): make the kinds of switch easy to tell apart
   (trapdoor control, conveyor control, ray gun control, lightning switch, force field timer,
   doorbell): today several look alike. Audit: the red/green lamps of the trapdoor, conveyor and
   ray gun controls and of the lightning switch float detached above or below their panel box;
   they should be set into the panel.
4. **Objects spilling out of the room** (audit): pieces drawn below the lowest walkway (conveyor
   tracks and rollers, open trapdoor hoppers) hang below the room's bottom edge into the black
   border and towards the F-key bar; tall objects overlap the walkway above (Frankenstein coffins
   in stacked rooms: cables and top cross the walkway; teleport booth lamp crosses the walkway
   above or the room's top edge). Shorten or clip them to the room / walkway.
5. **Second player**: make it more distinct, turning it into a woman (as in
   riferimenti/mood-1.webp).

### B. Medium impact

6. **Locks** (audit): the lock tinted with the key colour becomes a flat coloured square
   (white, light green, purple...) and loses the steel safe look. Keep the steel plate and show
   the colour as a frame, a lamp or an enamelled keyhole plate.
7. **Exit door**: still has the stepped C64 roof (yellow pixel roof, very visible in every
   castle's exit room).
8. **Lightning machine** (user, 10/12/2026): improve the tube where it connects to the walkway
   (the change from the flat 2D piece to the isometric walkway looks bad); the supports above
   the spheres are still C64 graphics (purple/white zig-zag).
9. **Keys** (audit): drawn as a thin outline in the key colour, almost invisible on the dark wall
   (e.g. a dark purple key); give them a solid metal body with a coloured tag.
10. **Ray gun rail (gfx 109)**: looks like a column of stacked pieces.
11. **Ray gun beam** (user, 10/12/2026): the beam leaving the gun is not aligned with the gun
    sprite; check its starting point against the HD gun.
12. **Ladders cut at the top** (user, 10/12/2026): some ladders stop exactly where the walkway
    ends, so they look interrupted at the top.
13. **IDs still without an HD version**: 10-21, 37, 42, 45, 55, 56, 64, 65, 113 (colour only),
    115-120, 123, 124, 146-150, 155, 157-159.

### C. Simple and quick

14. **Mummy**: bandages more beige / aged linen; now they are too green (recolour).
15. **Pale walkway materials** (audit): light blue marble and light grey materials read almost
    white, so the room colour is hard to recognise; darken / saturate their tint.
16. **Force field timer (gfx 63)**: the dial must leave the countdown digits readable (gfx 64
    stays original because it changes during the game).

### Audio

- No open items.

### To test in the game

- Frankenstein sliding down a pole, and chasing in the title scene.
- Conveyor control (only its idle look was checked).
- Loading a saved game (saving from the map works).
- Audit: castle 8 room 0 showed only the backdrop (no walkways or objects): check whether it is
  an unused room or a drawing problem.
- Sound effects not heard yet: laser death and fall death (needs two players).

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
- Audio: every effect goes through `cCreep::sound_PlayEffect()` (13 SID IDs plus the HD-only IDs 13-24 in `creep.h`, played with `hdEffect`); the music
  is the emulated SID (MUSIC0-8 read from the D64) or the files in run/data/audio.
