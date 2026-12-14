# HD graphics: things to review

Style target: see riferimenti/OBIETTIVO-GRAFICO.md (images obiettivo-1/2, mood-1).

## Open

Kept to what is still to do; finished items are summarised under "Done" (cleaned up
12/12/2026, updated with 0.49.0-0.51.0 and on 13/12/2026 with 0.53.0-0.58.0; original numbers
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
- 0.53.0-0.55.2 (13/12/2026 session), to look at in the Windows build: escape screen, smooth
  walk, force field depth, teleport booth (Edison bulb, shorter booth, side doorway, figure
  drawn lower inside) and receivers (black box with round plate and wires, no more overlaps).
- 0.56.0-0.56.4 in the Windows build: figure sliding down a pole through a walkway, walkway materials (marble, cobbles, basalt, moss,
  grating) and their continuous front faces, slab decorations never cut, pole going into
  the walkway slot, left margin of the tutorial texts.
- 0.57.0-0.58.0 in the Windows build: mausoleum sarcophagus seen from the front (29), ankh in
  front of the mummy tomb's side (4), keys with a light rim and glow (9), hoop at the top of
  the ladders (12).
- 0.60.0 (not in a Windows build yet): player walk, keys outlined only where needed, green
  and red brick walkways, raised force field emitter, Doctor Creep portrait, tutorial text
  colour, flashing map arrows in the players' colours.

### A. Needs AI images

- **Monster laser and lightning deaths** (user, 13/12/2026): the mummy and Frankenstein have no
  death scene: when the ray gun or a lightning machine (the electric spheres) hits them, the
  game just removes the sprite (obj_Mummy_Sprite_Collision / obj_Frankie_Sprite_Collision
  return true; the mummy also dies on a force field, both vanish into an open trapdoor). Needed:
  a laser death and a lightning death for each monster. Try generating them with Magnific or Nano Banana 3 (SpriteCook
  edit), giving the player's laser and lightning death frames as the reference for style and motion
  (charred figure, sparks, collapse), then build them in deaths.py like the player's.

### B. Code-drawn fixes

- Mummy tomb ankh (user request, 13/12/2026): drop the framed panel; the ankh should be set
  straight into the wall (carved or inlaid in the stone, lit from the upper left), with no
  frame or plaque around it.

### C. New features

17. **Credits page (F5)** (user, 11/12/2026): review the end credits in
    `cHDRenderer::creditsDraw` (contents, layout, the newer assets and tools).
    Also (user, 14/12/2026): remove the photo from the credits (the ed_hobbs.png portrait in
    the dedication, line kind 6), it feels excessive; keep the dedication text.

18. **Graphic castle selection menu** (user, 11/12/2026): evaluate a graphic menu for choosing
    the castle to play (e.g. castle pictures or previews instead of the text list).

19. **Start-up order** (user, 13/12/2026): show the castle picture with its music first; any
    key moves on to the controls screen (also left with any key, not only Action), and from
    there to the title screen with its animation (the two first screens are swapped).

20. **Player walk stride** (user, 13/12/2026): the player still takes quick short steps; the
    user wants a proper long stride like Frankenstein's. Cause: the player moves much faster
    than Frankenstein but its walk cycle covers the same 12 px (SpriteCook poses with a
    stride of only about 7 px), so the legs cycle very fast. To do: new walk poses with a
    wider stride (8 real poses if possible) and a longer cycle (about 20-24 px, matched to
    the stride drawn in the poses so the feet do not slide).
    On hold (user, 13/12/2026): accepted as it is for now; to reconsider only if new walk
    poses are generated.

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

- **Effects volume** (user, 13/12/2026): lower the sound effects a little against the music
  (`volume_effetti` in audio.txt, or the effects' loudness in crea-audio.sh).
- **Fan room sound** (user, 13/12/2026): find a sound of turning fans (SoundDino) for the
  "industriale" rooms (industrial catwalks, with the big ventilation fan), played like the other room ambiences (pool of random pieces).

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

- Build 0.59.0 feedback (user, 13/12/2026; 0.60.0): player walk with a real 4-pose cycle
  over 12 px (it slid on one wide stance); keys without glow, light or dark rim only where
  the key does not stand out from the wall; green (copper) and red brick walkways from AI
  textures; switched-off force field emitter raised so the figures pass under it; Doctor
  Creep in the library portrait; text colour per paragraph where it blends with the wall;
  castle map arrow flashing, gold for player 1 and ice blue for player 2.
- Keys lost on the dark walls (9; audit; 0.58.0): dark tints lifted, light rim and glow in
  the key colour.
- Ladders cut at the top (12; user, 10/12/2026; 0.58.0): the rails end in a copper hoop.
- Mausoleum sarcophagus perspective (29; user, 12/12/2026; 0.57.0): new AI image seen from
  the front, lying along the wall.
- Objects crossing walkways (4; audit; 0.32.0-0.33.1, 0.49.3, 0.57.0): objects spilling out of
  the room and stacked coffins (0.32.0-0.33.1), walkways above a tomb drawn over its top
  (0.49.3), ankh drawn over the tomb's side face (0.57.0); Baskerville 17 and Parthenia 10
  checked in the game.
- Depth order between the figures and the room objects (5c; user, 10/12/2026; 0.54.0-0.56.4):
  force field sheet and receiver ring (0.54.0), teleport booth side doorway (0.55.0), figure
  sliding down a pole going into the walkway slot (0.56.4); trapdoor, conveyor, lightning
  machine, Frankenstein's coffin and mummy tomb checked in the game, nothing to change.
- Room texts too close to the left edge (5b; user, 10/12/2026; 0.56.3): left margin for
  the paragraphs printed from column 0.
- Pole through a walkway drawn over the collar's near rim (user, 13/12/2026; 0.56.2).
- Walkway front faces cut into regular segments under the irregular textures (user,
  13/12/2026; 0.56.1).
- Pale walkway materials (15; user, 13/12/2026; 0.56.0): light blue marble, cobbles, basalt
  and mossy stone from AI textures, lighter iron grating, slab decorations no longer cut
  (next to walkway ends, ladders, pole holes and over mummy tombs).
- Removed from the open list as superseded (user, 13/12/2026): 14 mummy bandages too green
  (mummy redrawn with SpriteCook in 0.49.0); 3 switches alike and lamps detached (each control
  redrawn with its own shape in 0.16.0/0.40.1, the caged lamps sit on their own sockets);
  16 force field timer digits (the brass dial of 0.16.0 shows the countdown with its lamps
  and hand); 33 overlapping teleport graphics (0.55.0-0.55.2).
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
