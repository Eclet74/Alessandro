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
   Progress 0.34.0: the player sprites of both players are redrawn (SpriteCook, shaded, no torch;
   a light beam could be added by code later). Still to do: mummy and Frankenstein with the same
   treatment; the skeleton, charred and mummy-wrapped death figures still come from the old
   sheets (male explorer, also for player 2). Door walk figures redrawn in 0.34.1.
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
   Progress (0.40.0, user 11/12/2026: "apply the themes to the matching rooms of all the
   castles"): four themes (alchimia, laboratorio, biblioteca, caldaia) are applied by room colour
   to all 102 green / blue / orange / light red rooms (autoroom.py, automatic placement on the
   free wall). Still without a theme: black, cyan, purple, grey, light green, light blue and
   light grey rooms (115).
   0.41.0 (user 12/12/2026: "two rooms, Hammer Film style horror"): mausoleo for the 24 light
   blue rooms (cracked marble, weeping angels, sarcophagus, urns, ossuary niches, broken
   columns, dead wreaths, dripping candelabra) and gotica for the 15 purple rooms (purple
   stone, gothic windows with moonlight and storm flashes, vampire portrait, torn banners,
   suits of armour, throne, dripping candelabra). Still without a theme: black, cyan, grey,
   light green, yellow and light grey rooms (76).
   0.42.0 (user 12/12/2026: "another couple of the missing rooms"): prigione for the 21 grey
   rooms (dungeon: animated wall torches, chains, chained skeleton, barred grate, hanging
   cage, iron maiden, rack, barrels) and ingranaggi for the 20 yellow rooms (clockwork: large
   riveted brass plates, gears turning for ever, pendulum clock, automatons, steam pipe with a
   gauge, cracked clock face, counterweight, workbench). Still without a theme: black, cyan,
   light green and light grey rooms (35).
   0.43.0 (user 12/12/2026): clinica for the 11 cyan rooms (asylum operating laboratory:
   cracked white-green tiles, tank with a floating figure and bubbles, jars with organs,
   operating table under a sheet, stuttering operating lamp, instrument cabinet, wheelchair,
   brain jar, anatomical chart) and cripta for the 13 light green rooms (flooded crypt: mossy
   stone with roots and slime, hooded monk statue, tombstones, tomb seen from the front, skull
   niche with candles, hanging roots, lanterns, bones, ivy cross). Still without a theme: the
   black (3) and light grey (8) rooms.
   0.44.0 (user 12/12/2026: "complete the missing rooms"): industriale for the 8 light grey
   rooms (machine hall: riveted iron plates and girders, wall fans with turning blades, crane
   hook, caged lamp, steam vent with puffs, fuse box, pulley, gauge panel, oil drums, crates)
   and forgia for the 3 black rooms (volcanic forge: basalt with glowing lava cracks, lava
   grates, braziers with flames, crucible, anvil, bellows, meat hooks, tool rack, crates).
   Every room colour now has a theme (217 rooms).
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
   Decisions of 10/12/2026 (details in ROOM-THEMES.md, "Decisions"): suggested themes
   confirmed; colours close to the room colour; animations generated by code, never reacting
   to the player; no ambient sounds; no option to switch them off; repetition allowed for a
   harmonious composition; exit rooms with a massive wooden portal. **Pilot room done
   (0.24.0)**: Tutorial room 2 (Alchemy laboratory), pipeline roomkit.py + stanze/*.txt ->
   data/hd/stanze.txt -> hdRoomKit.cpp; waiting for the user's review before the other rooms,
   one at a time. Each new theme needs a wall texture and an object sheet from Magnific (free
   plan: 20 images a day, often fewer left).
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
   Room review of 11/12/2026 (all rooms of castles 2-14 captured): the teleport booth beacon was
   lowered (0.32.0) and in a column of booths the upper booth is now drawn over the beacon of the
   one below (0.33.0). Still critical: **Frankenstein coffins stacked in a column or on a
   staircase** (e.g. Baskerville 4, Alternation 6, Callanwolde 6/10/12/15/19, Lovecraft 7/13,
   Parthenia 15): the open lid swings left over the end of the walkway on that side and the
   coffins touch each other. Fixed in 0.33.1: the lid is swung open towards the viewer and seen
   foreshortened next to the coffin; in a column the upper coffin is drawn over the one below. Less critical: mummy tombs crossed by walkways or ladders
   (Baskerville 17, Parthenia 10) follow the original layout.
5. **Second player**: make it more distinct, turning it into a woman (as in
   riferimenti/mood-1.webp). Done in 0.34.0/0.34.1 (NAME_p2.png images, door walk included).
5a. **Death frames when the player sprite is redrawn** (user, 11/12/2026): in the death
   animations (deaths.py, morte_CAUSA_fN), once the player has collapsed on the floor the open
   eyes must become crosses (X X, cartoon style). Do it for both players and every cause
   (lightning, laser, fall, mummy, Frankenstein, generic) when the player sprites are remade.
   0.34.0: the knocked-out pose (Frankenstein, generic, fall) has X X eyes for both players; the
   electrocuted, laser and mummy deaths end as skeleton/ash/mummy, so no eyes are visible.
5c. **Depth order between the player and the room objects** (user, 10/12/2026): when the player
   walks through an object that stands across the walkway depth (e.g. the force field: the
   player passes in front of the sheet and of the receiver, which should be partly in front of
   and partly behind him), the sense of depth is lost. It happens with several game objects.
   Kept as it is for now; to check: list every object the sprites overlap (force field and
   receiver, emitter, ladders, poles, doors, teleport booth, trapdoors, conveyor, lightning
   machine, ray gun, coffins) and decide for each what is drawn in front of the sprites and
   what behind (e.g. split the object into a back and a front layer, as base_campo already
   does with its "dietro"/"davanti" layers). See also 20 (teleport) and 21 (emitter).
5b. **Room texts too close to the left edge** (user, 10/12/2026): the tutorial paragraphs
   printed at column 0 (e.g. "To get on a sliding pole...") touch the left border of the room;
   move them a little to the right (a left margin for text runs that start at x 0).

### B. Medium impact

6. **Locks** (audit): the lock tinted with the key colour becomes a flat coloured square
   (white, light green, purple...) and loses the steel safe look. Keep the steel plate and show
   the colour as a frame, a lamp or an enamelled keyhole plate.
7. **Exit door**: still has the stepped C64 roof (yellow pixel roof, very visible in every
   castle's exit room). **Done in 0.28.0** (stone arch, oak double door: exitdoor.py).
8. **Lightning machine** (user, 10/12/2026): improve the tube where it connects to the walkway
   (the change from the flat 2D piece to the isometric walkway looks bad); the supports above
   the spheres are still C64 graphics (purple/white zig-zag).
9. **Keys** (audit): drawn as a thin outline in the key colour, almost invisible on the dark wall
   (e.g. a dark purple key); give them a solid metal body with a coloured tag.
10. **Ray gun rail (gfx 109)**: looks like a column of stacked pieces.
    Done (user, 12/12/2026: resolved).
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
17. **Credits page (F5)** (user, 11/12/2026): review the end credits in
    `cHDRenderer::creditsDraw` (contents, layout, the newer assets and tools).
18. **Graphic castle selection menu** (user, 11/12/2026): evaluate a graphic menu for choosing
    the castle to play (e.g. castle pictures or previews instead of the text list).
19. **Smoother animations** (user, 12/12/2026, after testing 0.40.0): with the SpriteCook
    credits (next reset of the free credits: 1/10/2027), besides finishing what is missing
    (mummy, Frankenstein, skeleton / charred / mummy death figures), add a few in-between frames
    to the animations (walk, climb, deaths, monsters) so they are a little smoother. Without
    overdoing it: they must not look out of place next to the rest of the graphics, which keeps
    the few-frame feel of the original.
20. **Teleport booth: player overlap and glass** (user, 12/12/2026, testing 0.40.0): the player
    inside the booth is better, but something goes wrong when he comes out; and in rooms with
    several booths, when the player enters one, the part that is redrawn ends up covering the
    glowing sphere. Screenshots from the user: riferimenti/teletrasporto-bug-1.png (player
    inside: the roof layer redrawn over the booth covers the lower half of the red beacon
    sphere, and the player's arm sticks out over the right side panel) and
    teletrasporto-bug-2.png (the same booth as it should be: sphere whole on the roof).
    Also stress that he is inside a cabin:
    make the glass a little more opaque, or add reflections on the outside of the glass.
    0.40.1: done (bulb no longer covered, frame in front while the figure overlaps the booth
    volume, glass with a milky film and slanted reflections); waiting for the user's check.
21. **Switched-off force field emitter over the player** (user, 12/12/2026): when the player
    walks in front of the emitter of a switched-off force field the drawing order is wrong
    (a case of 5c).
    0.45.0: done (the field sprites 53/61/65 are drawn before the figures).
22. **Plasma tube elbow joint** (user, 12/12/2026): where the green plasma tube bends into the
    wall (0.37.0 elbow), the joint lies on top of the tube instead of looking connected to it.
    0.45.0: the elbow was replaced by a straight neck into a flange under the walkway.
    User (12/12/2026): wrong, the elbow was fine; the only fault was that it stood behind the
    tube joint. 0.45.1: elbow restored, drawn coming out of the band's top opening.
23. **Frankenstein's coffin** (user, 12/12/2026): still not convincing: too bright and too
    straight. It should be crooked, dark, falling to pieces (it now spoils the horror film
    mood), and with the monster still inside it is hard to read.
    0.45.0: darker rotten wood and rusty iron, the coffin leans 5 degrees and the lid slumps,
    broken corners and missing planks, a dark interior with a faint cold backlight behind the
    monster; waiting for the user's check.
24. **Stronger horror film mood in the rooms still to do** (user, 12/12/2026): the rooms look
    too neat, almost cosy. In the themes still to make, push the horror film mood: decay and
    neglect (cracks, damp, broken and crooked pieces, cobwebs, dust), darker corners and
    harsher, more uneven light, unsettling details; prompts and grading in this direction.
    The four themes already made stay as they are for now (user: variety does not hurt).
25. **Mummy elements older and more ruined** (user, 12/12/2026): the tomb (tomb.py) and the
    ankh button should look more ancient and crumbling: worn and chipped stone, cracks, missing
    pieces, dust and sand, faded paint on the hieroglyphs. See also 14 (bandage colour).
    0.45.0: done for the tomb (weathered stone, cracks, grime, sand, chips, broken corner, worn
    glyphs, faded lid) and the ankh plaque (tarnished gold, verdigris, cracks, sand).
26. **Title scene: fall through the trapdoor** (user, 12/12/2026): the mummy and Frankenstein
    now drop into the trapdoor at the right height, but they vanish at once instead of falling
    a little further below the walkway before disappearing.
    0.45.0: hidden only while it passes the front of the walkway, then seen falling below it,
    fading out over about two figure heights (not caught on a screenshot: to check by eye).
27. **Trapdoor on tiled walkways** (user, 12/12/2026): on walkways divided into slabs/tiles
    (materials with joints, e.g. piastrelle, marmo, metal plates) the oblique projection of the
    trapdoor does not match the joints of the walkway exactly: align the trapdoor edges with
    the slab grid (or hide the joints under it).
    0.45.0: the opening is now two slabs wide with its edges on the joint lines (x + y = 0
    mod 8 on the top, x = 2 mod 8 on the front face); wooden walkways have staggered joints.
28. **Lightning machine switch** (user, 12/12/2026): the current switch (two thin levers on a
    black plate, riferimenti/interruttore-fulmini-attuale.png) is not good. It should look more
    like riferimenti/interruttore-fulmini.webp: a classic knife switch on a dark plate, a wide
    copper/orange U-shaped blade on two hinges with knurled knobs, a single handle, brass
    contact clips above (where the blade goes when on) and below. On / off states: the blade up
    in the upper clips or down in the lower ones.
    0.40.1: redrawn this way (controls.knife_switch); waiting for the user's check.
29. **Mausoleum sarcophagus perspective** (user, 12/12/2026, previews of 0.41.0): the
    sarcophagus ('sarcofago', mausoleo_oggetti.jpg) is nice, but turned three quarters its
    perspective does not work standing against the wall. Either put it in a niche (maybe not
    enough) or redraw it seen from the front, lying horizontally along the wall.
30. **Gothic hall: no vampire portrait, animated wall torches** (user, 12/12/2026): remove
    'ritratto_vampiro' from the gotica theme (a similar portrait is already in the library);
    add animated wall torches instead, for atmosphere.
    0.42.0: done (the dungeon torch, with a live flame and glow).
    Change of plan (user, 12/12/2026): the torches stay in the dungeon (prigione) only; take
    'torcia' out of the gotica wall pieces again and put something else in place of the
    portrait. Proposal: a tall gothic wall mirror in a carved black frame, cracked and dusty,
    that reflects nothing (Dracula: no reflection), with a rare event where a pale ghostly
    face fades in and out of the glass; second choice, a stone gargoyle on a wall corbel.
    Chosen (user, 12/12/2026): the mirror with the occasional ghostly face.
    0.43.0: done (tall gothic mirror and oval mirror, one each per room at most, with a pale
    face fading in and out of the empty glass every 10-25 s; no torches in the gothic hall).
    New Magnific object sheet needed (front view, magenta background).
31. **Gothic hall: one window per room** (user, 12/12/2026): the windows cannot be placed in
    an orderly way, so at most one 'finestra' per room (MAX_SAME, and the hang loop must
    respect it).
    0.42.0: done (the hang loop now follows MAX_SAME; finestra: 1).
32. **Gothic window must read as a hole in the wall** (user, 12/12/2026): it now looks like a
    picture hung on the wall. It needs stronger contrast and a darker inside than anything
    else in the room (deep embrasure, dark night sky, shadowed reveal), so it looks like an
    opening in the masonry.
    0.45.0: the night behind the panes is darkened below anything in the room, with a shadowed
    reveal along the top and left of the glass; the moonlight falls on the sill only.

### Other platforms (to evaluate at the end of the implementation)

- **Browser version** (user, 12/12/2026): Emscripten build (C++/SDL2 to WebAssembly), one
  build for every browser on Windows, Mac and Linux, no executable for the OS to block.
  Delivery stays a complete zip, NOT online: "unzip everything in a folder and open this".
  Browsers refuse to load WebAssembly and data files from a page opened from disk (file://),
  so it has to be a single-file build (wasm, .d64 and HD pack embedded in the page/script,
  -sSINGLE_FILE and embedded data instead of preloaded files): check the load time with
  ~60 MB of data, saving from file:// (localStorage / IndexedDB differ by browser), audio
  starting only after a click, full screen, F keys not taken by the browser, and the speed of
  the software HD renderer in WebAssembly.
- **Mac native** (alternative): same SDL2 code, built on a GitHub Actions macOS runner; not
  signed without an Apple developer account (first start: right click -> Open).
- **Android**: SDL2 + NDK build (GitHub Actions), needs on-screen touch controls (virtual
  joystick and fire), screen fitting and the data (d64 + HD pack) in the APK.

### Audio

- No open items.

### To test in the game

- Frankenstein sliding down a pole, and chasing in the title scene.
- Conveyor control (only its idle look was checked).
- Loading a saved game (saving from the map works).
- Audit: castle 8 room 0 showed only the backdrop (no walkways or objects): check whether it is
  an unused room or a drawing problem.
- Sound effects not heard yet: laser death and fall death (needs two players).
- 0.40.0 automatic room themes (user check pending): only 4 of the 97 automatic rooms were
  looked at in the game; check the others for badly placed pieces.
- Jacob's ladder arc and ray gun laser firing were not seen moving in the game.
- 0.41.0 gothic window storm flash: checked on the frames, not caught in the game; mausoleo
  and gotica checked in Callanwolde 0, Parthenia 1, Doublecross 0 and Carpathia 0 only.
- 0.42.0 prigione / ingranaggi checked in Callanwolde 3 and 4, Doublecross 2, Parthenia 9 and
  Romania 0 only; in the dungeon the chains and the cage are very dark against the wall.
- 0.43.0 clinica / cripta checked in Callanwolde 1 and 8 and Parthenia 5 only; in the crypt
  the busy mossy wall still swallows the small props a little. The mirror ghost was checked
  on the frames, not caught in the game.
- 0.44.0 industriale / forgia checked in Alternation 2 and 9 and Lovecraft 6 only; in the
  forge the anvil and the hooks are dark against the basalt.

## Done

- Missing sound effects (0.23.0): trapdoor opening/closing, lock, ray gun moved by a player,
  pole slide, force field back on, one sound per kind of death (the doorbell and door-tunnel
  sounds were removed in 0.24.1 at the user's request).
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
