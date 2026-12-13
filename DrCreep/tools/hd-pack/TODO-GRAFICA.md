# HD graphics: things to review

Style target: see riferimenti/OBIETTIVO-GRAFICO.md (images obiettivo-1/2, mood-1).

## Open

Kept to what is still to do; finished items are summarised under "Done" (cleaned up
12/12/2026, updated at the end of the 12/12/2026 session with 0.49.0-0.51.0; original numbers
kept). Items marked "audit" come from the general visual check
of 10/12/2026.

### Waiting for the user's check

- 20. Teleport booth: player inside the cabin, milkier glass with reflections (0.40.1).
- 26. Title scene: the chaser seen falling below the walkway through the trapdoor (0.45.0, not
  caught on a screenshot).
- 28. Lightning machine knife switch (0.40.1).
- 32. Gothic window as a dark hole in the wall (0.45.0).
- Also changed in 0.45.0 and 0.45.1, to look at: force field emitter behind the player (21),
  plasma tube elbow coming out of the band (22), older mummy tomb and ankh (25), trapdoor on
  the slab joints (27).
- 0.49.0-0.51.0 (12/12/2026 session), to look at in the Windows build:
  - New mummy and Frankenstein, new death figures, 8-pose player walk (0.49.0).
  - Frankenstein's AI coffin, three-quarter view, ruined and crooked, monster asleep inside
    with eyes opening now and then, empty after he wakes (0.49.0).
  - Smoother player walk and door tunnel (HD frames drawn while the game waits, 0.49.1);
    Frankenstein's longer stride (0.49.1).
  - Frankenstein keeping his size on ladders and poles (0.49.2).
  - Mummy tomb no longer drawn over the walkway above it (0.49.3).
  - Frankenstein bear-hug death scene (0.50.0).
  - New title wall (0.51.0, redone in 0.52.0 as one painting with single details at room
    scale, soft and hazy); also used by the attract-loop room previews and the menus.

### A. Needs AI images

29. **Mausoleum sarcophagus perspective** (user, 12/12/2026, previews of 0.41.0): the
    sarcophagus ('sarcofago', mausoleo_oggetti.jpg) is nice, but turned three quarters its
    perspective does not work standing against the wall. Either put it in a niche (maybe not
    enough) or redraw it seen from the front, lying horizontally along the wall.

### B. Code-drawn fixes

5c. **Depth order between the player and the room objects** (user, 10/12/2026): when the player
   walks through an object that stands across the walkway depth (e.g. the force field: the
   player passes in front of the sheet and of the receiver, which should be partly in front of
   and partly behind him), the sense of depth is lost. It happens with several game objects.
   Kept as it is for now; to check: list every object the sprites overlap (force field and
   receiver, emitter, ladders, poles, doors, teleport booth, trapdoors, conveyor, lightning
   machine, ray gun, coffins) and decide for each what is drawn in front of the sprites and
   what behind (e.g. split the object into a back and a front layer, as base_campo already
   does with its "dietro"/"davanti" layers). See also 20 (teleport) and 21 (emitter).
   Done in 0.54.0: force field sheet (front half over the figures) and receiver ring (front
   rim over the feet); the mummy tomb needs nothing (it stands at the back of the walkway).
   Next: teleport booth, trapdoors, conveyor, Frankenstein's coffin, lightning machine.

3. **Switches and control panels** (user + audit): make the kinds of switch easy to tell apart
   (trapdoor control, conveyor control, ray gun control, lightning switch, force field timer,
   doorbell): today several look alike. Audit: the red/green lamps of the trapdoor, conveyor and
   ray gun controls and of the lightning switch float detached above or below their panel box;
   they should be set into the panel.
   To recheck: the switches were redrawn since (0.3.0, 0.40.1 knife switch).

9. **Keys** (audit; rechecked 12/12/2026): they are now solid shaded metal keys in the key
   colour, each with its own bow (ring, heart, skull, gear...). Still to do: the brown and the
   dark blue keys get lost on the dark walls (blue, purple and black rooms), and there is no
   coloured tag. Proposal, by code: a thin light rim and a soft glow on every key, the two dark
   tints lifted a little (still matching their locks).

12. **Ladders cut at the top** (user, 10/12/2026): some ladders stop exactly where the walkway
    ends, so they look interrupted at the top.

15. **Pale walkway materials** (audit): light blue marble and light grey materials read almost
    white, so the room colour is hard to recognise; darken / saturate their tint.

16. **Force field timer (gfx 63)**: the dial must leave the countdown digits readable (gfx 64
    stays original because it changes during the game).

14. **Mummy**: bandages more beige / aged linen; now they are too green (recolour).

5b. **Room texts too close to the left edge** (user, 10/12/2026): the tutorial paragraphs
   printed at column 0 (e.g. "To get on a sliding pole...") touch the left border of the room;
   move them a little to the right (a left margin for text runs that start at x 0).

4. **Objects crossing walkways** (audit, residual): mummy tombs crossed by walkways or ladders
   (Baskerville 17, Parthenia 10) follow the original layout; low priority. (The rest of this
   item, objects spilling out of the room and stacked coffins, was fixed in 0.32.0-0.33.1.)

33. **Overlapping graphics** (user, 13/12/2026). Teleport items below done in 0.55.0 (to check
    in the Windows build):
    - Teleport destination lamps ("ricevitore", 32x40 HD box, much bigger than the original
      8x8 square) crowd and cover their neighbours: in Teasdale 11 the blue lamp overlaps the
      red selected one and its halo, which covers the force field emitter next to it; the
      lamps also crowd the force field timers. Hard to read.
    - Teleport booth (user idea): the player inside stands too high above the chamber floor.
      Draw him lower while inside (renderer, o.inside: only the drawing moves, not the game
      position) and make the booth shorter (teleport.py: box 40x48 over the original 32x32,
      chamber CH_Y0..CH_Y1, beacon BEACON), which also keeps it off the walkway above.
    - Teleport booth beacon (user, reference photo sent in chat: vintage Edison bulb, flared
      "reflector" glass narrowing to the neck, brass screw base, looped glowing filament on a
      central stem): replace the round bulb on top of the booth with this shape, keeping the
      light effects as they are (colour tint, halo, pulses). The receivers use the same bulb
      drawing (teleport.py, BULB_R). User's answer: the receivers get the same Edison bulb too,
      each mounted on a small receiving contraption in the mad-scientist style of the
      references (brass and copper, coils, small dials, cables into the wall). Keep the light
      effects as they are (colour tint, halo, the selected receiver's pulsing ring), adapting
      only their shapes to the bulb; the narrower bulb should also help with the overlaps.
    - Teleport booth entrance (user): a player walking in from the right vanishes behind the
      booth's side face instead of passing through an opening. Needs an opening (door frame)
      in the right side and the figure drawn through it: hidden only by the door jamb, then by
      the glass front once in the chamber (renderer o.inside test and booth front layers).

### C. New features

17. **Credits page (F5)** (user, 11/12/2026): review the end credits in
    `cHDRenderer::creditsDraw` (contents, layout, the newer assets and tools).

18. **Graphic castle selection menu** (user, 11/12/2026): evaluate a graphic menu for choosing
    the castle to play (e.g. castle pictures or previews instead of the text list).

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

- **SoundDino effects** (user, 12/12/2026): sounddino.com (allowed host of the environment),
  free sound effects, MP3 320 kb/s, 5 downloads a day through the site's download button (do
  not take the preview MP3s, that would get round the limit). Licence from the site's FAQ:
  commercial use allowed, "indie games shipped to Steam or app stores" included, "attribution
  is not required", files may be cut and edited (their music is AI-made, the effects are not).
  First five to download, trim to 1-2 s and play to the user before wiring them in:
  "The iron gates open" (doors), "The sound of a loud creaking door slowly opening",
  "The key opens the door lock" (locks), "Squeaky opening trunk lid" (Frankenstein's coffin),
  "The sound of a big open door in a dungeon". Other candidates: "The castle gates open",
  "Metal gate lattice open, close", "Creaking door hinges", "stone door", "The creak of an
  unlubricated rusty part" (trapdoors, levers), "Monster growl", "Furious Monster Shout",
  "creepy laugh", "Dark horror film ambient", "Underground prison, creaking metal, gates,
  dripping water, groans" (dungeon ambience). Note: the doorbell and door-tunnel sounds were
  removed at the user's request in 0.24.1; a creak on door opening must be checked with them.

### To test in the game

- **Walk stuck in one pose** (user, 12/12/2026, yellow room and Tutorial mummy room; random):
  the figure slid along frozen in the open-stride pose. Not reproduced here; 0.50.1 computes
  the pose from the drawn position instead of a summed float. Unconfirmed: if it happens
  again, note the room, the number of players and how long the game had been running.
- Bear-hug death (0.50.0): the limp ending and the second player's version were checked only
  on the generated frames, not in the game.
- Frankenstein's coffin (0.49.0): the eyes-opening moment was not caught in the game.
- Mummy tomb fix (0.49.3): checked in Alternation 4; the room of the user's screenshot was
  not identified, check it there.
- Smoothness (0.49.1) measured on Linux only (about 34 fps walking, 50 fps in the tunnel);
  check on the user's Windows PC.
- Title wall (0.51.0/0.52.0): it is also the fallback backdrop of a room without its own kit
  backdrop; check that no game room still shows it (it should stay title-only).
- Menus with the new wall (0.52.0): the title, the attract loop and the controls/credits
  screens were looked at.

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

- Smoother walk in the game, Frankenstein in the title scene with the game's stride (user, 13/12/2026; 0.53.2; to verify by the user on Windows).
- Frankenstein climbing a ladder a little wider, same images (user, 13/12/2026; 0.53.1).
- Castle escape screen redone (user, 13/12/2026; 0.53.0): night road at room scale, no
  crowns, cheer as a hop without flicker, the player walks off past the right edge, victory
  tune (to verify by ear: four CC0 candidates were offered to the user).
- New title wall (user, 12-13/12/2026; 0.51.0, redone in 0.52.0): one painted wall with the
  room brick scale and single props at the size they have in the rooms, spread over the frame
  (gothic window, Doctor Creep portrait, chain, flasks, torch, skull niche, banner, birdcage,
  gear, gauge, jars, anatomy chart), no pipes, static, soft and hazy like the old backdrop
  (titlewall.py: painted wall sorgenti_ai/titolo_muro.png with props at room scale, among them
  a portrait of Doctor Creep; screens.horror_wall tones it down).
- Fixes of the 12/12/2026 session: player frozen while holding a direction and jerky door
  tunnel (0.49.1), Frankenstein's stiff walk (0.49.1), Frankenstein shrinking on ladders
  (0.49.2), mummy tomb over the walkway (0.49.3), walk pose stuck at random (0.50.1, to
  confirm).
- Frankenstein's coffin darker, rotten and crooked (23): replaced by the AI coffin of 0.49.0.

- More shaded characters and smoother animations (user, 10-12/12/2026; 0.49.0): mummy and
  Frankenstein (huge, hunched, asymmetric) redrawn with SpriteCook; skeleton, charred and
  mummy-wrapped death figures for both players; 8-pose player walk cycle (in-between poses made
  with legrig.narrow_stride). Climbing keeps its two poses (the few-frame feel of the original).
  Frankenstein's coffin redrawn as an AI picture in three-quarter view, ruined and crooked,
  with the monster asleep inside (eyes opening now and then) and empty once he has left.
- Frankenstein death scene (user, 12/12/2026; 0.50.0): he grabs the player in a bear hug and
  lifts him off the ground instead of knocking him out.
- Overlaps (user, 12/12/2026; 0.48.0): lightning switch lever inside its image, ladders over
  conveyor ends. Oval mirror cut on the side; mirror and window animations in step. Gears all
  alike (now meshing trains, shafts into the wall, brackets, flanges, hub nuts). The two Jacob's
  ladders alike (one is now a Tesla coil column). Loose cables and insulators in the laboratories
  (user's reference pictures: Frankenstein-style lab, ceramic insulators and coiled cables).
  Desk picture and wall portrait showed the same man: the desk one is now a Victorian lady.
  The two electrical panels alike: one is now a board of glowing tubes. Rooms have few pieces,
  so variants of one object never share a room (user, 12/12/2026).
  Crypt roots cut flat at the top: they now come out of a breach in the wall.
- Conveyor track at least half as tall under the walkway (user, 12/12/2026; 0.47.0).
- Cleaned up from the open list (12/12/2026): room themes for every room colour, 217 rooms
  (2, 24: 0.40.0-0.44.0, Hammer horror mood in the later themes); second player as a woman
  (5, 0.34.0); X X eyes in the death frames (5a, 0.34.0); locks as an enamel boss with a brass
  keyhole (6, 0.25.2); exit door (7, 0.28.0); lightning machine: no C64 supports left, spheres
  on copper necks, tube elbow (8, 0.37.0 / 0.45.1); ray gun rail (10, user: resolved); ray gun
  beam aligned (11, 0.38.0); IDs without an HD version (13): the only visible one left, the
  castle map arrow (sprites 18-21), redrawn in 0.46.0, the others are masks, map pieces and
  the text buffer, already drawn by the HD renderer, or table entries that are not images;
  force field emitter behind the player (21, 0.45.0); plasma tube elbow (22, 0.45.1); older
  mummy tomb and ankh (25, 0.45.0); trapdoor on the slab joints (27, 0.45.0); gothic hall
  mirror in place of the portrait, torches only in the dungeon (30, 0.43.0); one window per
  room (31, 0.42.0).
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
- Backdrop: continuous castle wall (sorgenti_ai/backdrop.png); since 0.51.0 the title, attract-loop and menu wall is composed by titlewall.py (0.52.0).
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
