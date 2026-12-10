# Room themes: list and suggestions

Working list for the "one backdrop per room" item in TODO-GRAFICA.md. The user decides the
final theme of every room; this file only suggests one. Data read from the original castles
(drcreep.d64): room colour, walkway material (materials.py, 0.21.0) and the game objects.
Room numbers match the castle maps delivered in the zip (mappe-castelli/<castle>/roomN.jpg).
Style references: riferimenti/OBIETTIVO-GRAFICO.md (gothic windows, copper pipes, 1950s lab
furniture, coloured lights) and mood-1.webp (cold blue-purple stone, warm torches, electric
green/purple).

How the suggestion is made: the base theme of the walkway material (so the backdrop agrees
with the walkway and the castles keep their variety), replaced only in the two rooms with a
strong identity: the exit room (Castle gate) and the mummy rooms (Egyptian crypt). The other
game objects add accents to the backdrop (e.g. Tesla coils next to lightning machines, green
tanks near Frankenstein coffins). The object-driven themes below can be used instead where the
user prefers. "Chosen" is left empty for the final decision.

## Base themes (one per walkway material)

| Colour | Walkway | Base theme | Backdrop | Props | Animated details |
|---|---|---|---|---|---|
| 0 black (3 rooms) | basalt | Volcanic forge | black basalt cave wall with glowing lava cracks | anvils, crucibles, hanging chains | embers rising, lava glow pulsing |
| 3 cyan (11 rooms) | tiles | Tiled laboratory | white-green ceramic tiles, stained and chipped | specimen jars, tanks with figures in green liquid, operating lamp | bubbles in the tanks, flickering operating lamp |
| 4 purple (15 rooms) | stone | Gothic hall | purple stone with gothic windows (moon, castle, lightning outside) | portraits, candelabra, banners, suits of armour | lightning flashes in the windows, candle flames |
| 5 green (23 rooms) | verdigris copper | Alchemy laboratory | old stone with copper pipes covered in verdigris | alembics, bubbling green flasks, copper stills and valves | bubbling flasks, drops in the stills |
| 6 blue (27 rooms) | steel | Power station | riveted steel panels | switchboards with brass-ring gauges, Tesla coils, thick cables | gauge needles twitching, small arcs on a coil |
| 7 yellow (20 rooms) | brass | Clockwork room | brass-plated wall with exposed mechanisms | large gears, pendulums, steam pipes with pressure gauges | slowly turning gears, pendulum, steam puffs |
| 8 orange (22 rooms) | wood | Library / study | wooden panelling | bookshelves, maps, schematics pinned to the wall, oil lanterns | lantern flicker, a page fluttering |
| 10 light red (30 rooms) | bricks | Boiler room | soot-blackened red brick | boilers, furnace mouths, coal heaps, steam valves | furnace glow, steam from a valve |
| 12 grey (21 rooms) | cobblestones | Dungeon | rough cobbled stone | barred cells, chains and shackles, a skeleton, wall torches | torch flames, a scurrying rat |
| 13 light green (13 rooms) | mossy stone | Flooded crypt | damp stone covered in moss and roots | puddles, dripping cracks, mouldy niches, low fog | water drops, ripples, drifting fog |
| 14 light blue (24 rooms) | marble | Mausoleum | pale veined marble with columns | statues, urns, sarcophagi, funeral wreaths | candle flames, slow dust in light shafts |
| 15 light grey (8 rooms) | iron grating | Industrial catwalks | dark iron plates and grates over a void | fans, crane hooks, chains, ventilation shafts | turning fan, swinging hook, steam from vents |

## Object-driven themes

| Theme | When | Backdrop / props |
|---|---|---|
| Castle gate | exit door | main gate, night sky, portcullis |
| Egyptian crypt | mummy | hieroglyphs, canopic jars, sarcophagi |
| Frankenstein laboratory | Frankenstein coffins | operating tables, tanks with green liquid |
| Tesla laboratory | 2+ lightning machines | Tesla coils, spark gaps, switchboards |
| Transmitter room | teleport | radio valves, antennas, oscilloscopes |
| Machine works | 4+ conveyors/trapdoors | factory machinery, hoppers |
| Generator vault | 2+ force fields | generators, warning signs, capacitors |
| Armoury | ray gun | weapon racks, targets, ammunition crates |

The object theme can be blended with the material: e.g. an Egyptian crypt on marble, a Tesla
laboratory on steel, an armoury in a dungeon.

## Tutorial (13 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 3 cyan | tiles | 1 | - | **Tiled laboratory** | - | |
| 1 | 4 purple | stone | 3 | - | **Gothic hall** | - | |
| 2 | 5 green | verdigris copper | 3 | - | **Alchemy laboratory** | - | |
| 3 | 10 light red | bricks | 2 | 4 lightning | **Boiler room** | Tesla coil, spark gap | |
| 4 | 7 yellow | brass | 1 | field | **Clockwork room** | warning signs, capacitors | |
| 5 | 8 orange | wood | 2 | mummy | **Egyptian crypt** | - | |
| 6 | 6 blue | steel | 1 | key, lock | **Power station** | - | |
| 7 | 12 grey | cobblestones | 1 | ray gun | **Dungeon** | targets, weapon rack | |
| 8 | 13 light green | mossy stone | 5 | teleport | **Flooded crypt** | radio valves, antenna | |
| 9 | 14 light blue | marble | 2 | trapdoor | **Mausoleum** | hazard signs | |
| 10 | 15 light grey | iron grating | 2 | conveyor | **Industrial catwalks** | crates, hoppers | |
| 11 | 3 cyan | tiles | 5 | Frankenstein | **Tiled laboratory** | green tanks, operating table | |
| 12 | 4 purple | stone | 1 | - | **Castle gate** | - | |

## Alternation (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 8 orange | wood | 7 | 4 lock, teleport | **Library / study** | radio valves, antenna | |
| 1 | 3 cyan | tiles | 10 | 5 field, lock | **Tiled laboratory** | warning signs, capacitors | |
| 2 | 0 black | basalt | 7 | lightning, 6 conveyor | **Volcanic forge** | Tesla coil, spark gap; crates, hoppers | |
| 3 | 12 grey | cobblestones | 14 | 4 lightning, 2 field, lock, 6 trapdoor | **Dungeon** | Tesla coil, spark gap; warning signs, capacitors; hazard signs | |
| 4 | 6 blue | steel | 8 | 3 mummy, key, 3 trapdoor, 3 conveyor | **Egyptian crypt** | crates, hoppers; hazard signs | |
| 5 | 0 black | basalt | 13 | 12 trapdoor | **Volcanic forge** | hazard signs | |
| 6 | 4 purple | stone | 13 | lightning, lock, ray gun, 8 trapdoor, conveyor, 4 Frankenstein | **Gothic hall** | green tanks, operating table; Tesla coil, spark gap; targets, weapon rack; crates, hoppers; hazard signs | |
| 7 | 4 purple | stone | 20 | 4 lightning, key, trapdoor | **Gothic hall** | Tesla coil, spark gap; hazard signs | |
| 8 | 7 yellow | brass | 7 | 4 lightning, field, key, ray gun | **Clockwork room** | Tesla coil, spark gap; warning signs, capacitors; targets, weapon rack | |
| 9 | 15 light grey | iron grating | 8 | lightning, 4 field, key, 9 trapdoor | **Industrial catwalks** | Tesla coil, spark gap; warning signs, capacitors; hazard signs | |
| 10 | 5 green | verdigris copper | 8 | 4 lightning, field, conveyor | **Alchemy laboratory** | Tesla coil, spark gap; warning signs, capacitors; crates, hoppers | |
| 11 | 5 green | verdigris copper | 12 | 6 lightning | **Alchemy laboratory** | Tesla coil, spark gap | |
| 12 | 6 blue | steel | 9 | lightning, key, 2 trapdoor, 3 conveyor, 3 Frankenstein | **Power station** | green tanks, operating table; Tesla coil, spark gap; crates, hoppers; hazard signs | |
| 13 | 14 light blue | marble | 9 | 3 lightning, 2 mummy, ray gun | **Castle gate** | Tesla coil, spark gap; targets, weapon rack | |
| 14 | 3 cyan | tiles | 6 | field, key, ray gun, 4 trapdoor, Frankenstein | **Tiled laboratory** | green tanks, operating table; warning signs, capacitors; targets, weapon rack; hazard signs | |
| 15 | 13 light green | mossy stone | 11 | key, 2 ray gun, 13 trapdoor | **Flooded crypt** | targets, weapon rack; hazard signs | |

## Baskerville (18 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 8 orange | wood | 12 | 4 lightning, field, key, lock, ray gun, 4 trapdoor | **Library / study** | Tesla coil, spark gap; warning signs, capacitors; targets, weapon rack; hazard signs | |
| 1 | 8 orange | wood | 7 | 3 mummy, lock, ray gun, 3 teleport | **Castle gate** | radio valves, antenna; targets, weapon rack | |
| 2 | 7 yellow | brass | 21 | 3 ray gun | **Clockwork room** | targets, weapon rack | |
| 3 | 10 light red | bricks | 8 | 2 lightning, 4 field, trapdoor, 5 conveyor | **Boiler room** | Tesla coil, spark gap; warning signs, capacitors; crates, hoppers; hazard signs | |
| 4 | 5 green | verdigris copper | 18 | teleport, 5 trapdoor, conveyor, 5 Frankenstein | **Alchemy laboratory** | green tanks, operating table; radio valves, antenna; crates, hoppers; hazard signs | |
| 5 | 10 light red | bricks | 7 | 5 trapdoor, Frankenstein | **Boiler room** | green tanks, operating table; hazard signs | |
| 6 | 14 light blue | marble | 7 | 2 trapdoor, Frankenstein | **Mausoleum** | green tanks, operating table; hazard signs | |
| 7 | 12 grey | cobblestones | 7 | lightning, 3 teleport, 6 trapdoor, 3 conveyor, 3 Frankenstein | **Dungeon** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; crates, hoppers; hazard signs | |
| 8 | 13 light green | mossy stone | 15 | 4 lightning, key, 3 trapdoor, 3 conveyor | **Flooded crypt** | Tesla coil, spark gap; crates, hoppers; hazard signs | |
| 9 | 14 light blue | marble | 12 | lightning, field, key, 2 lock, ray gun, teleport, conveyor, 3 Frankenstein | **Mausoleum** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; targets, weapon rack; crates, hoppers | |
| 10 | 12 grey | cobblestones | 12 | 4 lightning, 3 teleport, 2 Frankenstein | **Dungeon** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna | |
| 11 | 4 purple | stone | 8 | 6 lightning | **Gothic hall** | Tesla coil, spark gap | |
| 12 | 6 blue | steel | 13 | lightning, key, lock, ray gun, 4 trapdoor, conveyor, 4 Frankenstein | **Power station** | green tanks, operating table; Tesla coil, spark gap; targets, weapon rack; crates, hoppers; hazard signs | |
| 13 | 6 blue | steel | 10 | ray gun, 3 teleport, 5 trapdoor, 4 Frankenstein | **Power station** | green tanks, operating table; radio valves, antenna; targets, weapon rack; hazard signs | |
| 14 | 8 orange | wood | 10 | 3 lightning, 2 teleport, 3 Frankenstein | **Library / study** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna | |
| 15 | 4 purple | stone | 6 | 6 field, 9 trapdoor | **Gothic hall** | warning signs, capacitors; hazard signs | |
| 16 | 6 blue | steel | 17 | 2 lightning, 2 field, 2 trapdoor, 2 Frankenstein | **Power station** | green tanks, operating table; Tesla coil, spark gap; warning signs, capacitors; hazard signs | |
| 17 | 7 yellow | brass | 7 | 2 lightning, 4 mummy, trapdoor, 4 conveyor | **Egyptian crypt** | Tesla coil, spark gap; crates, hoppers; hazard signs | |

## Callanwolde (24 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 14 light blue | marble | 11 | 4 lightning, key | **Mausoleum** | Tesla coil, spark gap | |
| 1 | 3 cyan | tiles | 7 | 5 lightning, teleport, 5 trapdoor | **Castle gate** | Tesla coil, spark gap; radio valves, antenna; hazard signs | |
| 2 | 10 light red | bricks | 15 | 3 field, key, 3 trapdoor | **Boiler room** | warning signs, capacitors; hazard signs | |
| 3 | 7 yellow | brass | 11 | field, 3 mummy, 12 trapdoor | **Egyptian crypt** | warning signs, capacitors; hazard signs | |
| 4 | 12 grey | cobblestones | 12 | 2 lightning, lock, trapdoor, 3 conveyor | **Dungeon** | Tesla coil, spark gap; crates, hoppers; hazard signs | |
| 5 | 12 grey | cobblestones | 13 | 5 lightning, conveyor | **Dungeon** | Tesla coil, spark gap; crates, hoppers | |
| 6 | 7 yellow | brass | 15 | 6 conveyor, 5 Frankenstein | **Clockwork room** | green tanks, operating table; crates, hoppers | |
| 7 | 10 light red | bricks | 15 | 6 lightning, key, teleport, 5 trapdoor | **Boiler room** | Tesla coil, spark gap; radio valves, antenna; hazard signs | |
| 8 | 13 light green | mossy stone | 10 | ray gun, teleport, 7 trapdoor | **Flooded crypt** | radio valves, antenna; targets, weapon rack; hazard signs | |
| 9 | 5 green | verdigris copper | 6 | 5 field | **Alchemy laboratory** | warning signs, capacitors | |
| 10 | 6 blue | steel | 8 | 3 field, lock, 4 teleport, 3 conveyor, 3 Frankenstein | **Power station** | green tanks, operating table; radio valves, antenna; warning signs, capacitors; crates, hoppers | |
| 11 | 10 light red | bricks | 11 | 3 lightning, 3 field, key, teleport | **Boiler room** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors | |
| 12 | 6 blue | steel | 10 | 3 lightning, lock, 3 Frankenstein | **Power station** | green tanks, operating table; Tesla coil, spark gap | |
| 13 | 5 green | verdigris copper | 8 | 2 field, 2 mummy, 10 trapdoor | **Egyptian crypt** | warning signs, capacitors; hazard signs | |
| 14 | 13 light green | mossy stone | 7 | lightning, 5 field, teleport, 4 trapdoor, conveyor | **Flooded crypt** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; crates, hoppers; hazard signs | |
| 15 | 13 light green | mossy stone | 6 | lightning, 5 Frankenstein | **Flooded crypt** | green tanks, operating table; Tesla coil, spark gap | |
| 16 | 13 light green | mossy stone | 10 | 2 lightning, 2 mummy, 2 ray gun | **Egyptian crypt** | Tesla coil, spark gap; targets, weapon rack | |
| 17 | 4 purple | stone | 9 | 2 lightning, lock, 2 ray gun | **Gothic hall** | Tesla coil, spark gap; targets, weapon rack | |
| 18 | 4 purple | stone | 19 | 2 field, lock, 2 ray gun | **Gothic hall** | warning signs, capacitors; targets, weapon rack | |
| 19 | 10 light red | bricks | 10 | 3 lightning, key, 6 trapdoor, 3 Frankenstein | **Boiler room** | green tanks, operating table; Tesla coil, spark gap; hazard signs | |
| 20 | 7 yellow | brass | 8 | 6 lightning, trapdoor | **Clockwork room** | Tesla coil, spark gap; hazard signs | |
| 21 | 12 grey | cobblestones | 7 | 8 lightning, field | **Dungeon** | Tesla coil, spark gap; warning signs, capacitors | |
| 22 | 12 grey | cobblestones | 8 | 5 lightning, field | **Dungeon** | Tesla coil, spark gap; warning signs, capacitors | |
| 23 | 7 yellow | brass | 11 | 6 field, teleport, trapdoor | **Clockwork room** | radio valves, antenna; warning signs, capacitors; hazard signs | |

## Carpathia (18 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 4 purple | stone | 6 | 5 lock | **Gothic hall** | - | |
| 1 | 8 orange | wood | 5 | 3 lightning, 3 mummy, 9 trapdoor | **Egyptian crypt** | Tesla coil, spark gap; hazard signs | |
| 2 | 6 blue | steel | 12 | 3 lightning, field, ray gun, 7 teleport, 4 trapdoor | **Power station** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; targets, weapon rack; hazard signs | |
| 3 | 10 light red | bricks | 9 | 2 lightning, 2 teleport, 4 trapdoor, 2 conveyor, 4 Frankenstein | **Boiler room** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; crates, hoppers; hazard signs | |
| 4 | 6 blue | steel | 18 | lightning, 2 field, ray gun, teleport | **Power station** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; targets, weapon rack | |
| 5 | 8 orange | wood | 8 | 6 field | **Library / study** | warning signs, capacitors | |
| 6 | 4 purple | stone | 13 | 5 field, lock | **Castle gate** | warning signs, capacitors | |
| 7 | 5 green | verdigris copper | 13 | lightning, key, 2 ray gun, teleport, conveyor | **Alchemy laboratory** | Tesla coil, spark gap; radio valves, antenna; targets, weapon rack; crates, hoppers | |
| 8 | 10 light red | bricks | 9 | 3 lightning, 3 field, key, teleport, 2 trapdoor, 2 conveyor | **Boiler room** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; crates, hoppers; hazard signs | |
| 9 | 14 light blue | marble | 8 | 4 lightning, 2 field, key, 2 teleport, 4 trapdoor | **Mausoleum** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; hazard signs | |
| 10 | 10 light red | bricks | 12 | 2 lightning, 2 mummy, key, teleport, 4 trapdoor, 2 conveyor, 2 Frankenstein | **Egyptian crypt** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; crates, hoppers; hazard signs | |
| 11 | 5 green | verdigris copper | 8 | 2 lightning, 2 field, key, teleport, 3 trapdoor, 2 conveyor, Frankenstein | **Alchemy laboratory** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; crates, hoppers; hazard signs | |
| 12 | 12 grey | cobblestones | 10 | 4 lightning, field, key, 4 trapdoor | **Dungeon** | Tesla coil, spark gap; warning signs, capacitors; hazard signs | |
| 13 | 8 orange | wood | 9 | lightning, 4 trapdoor, 2 conveyor, 3 Frankenstein | **Library / study** | green tanks, operating table; Tesla coil, spark gap; crates, hoppers; hazard signs | |
| 14 | 6 blue | steel | 7 | 4 lightning, ray gun, 7 trapdoor | **Power station** | Tesla coil, spark gap; targets, weapon rack; hazard signs | |
| 15 | 10 light red | bricks | 12 | trapdoor, 2 conveyor, 6 Frankenstein | **Boiler room** | green tanks, operating table; crates, hoppers; hazard signs | |
| 16 | 6 blue | steel | 9 | 6 mummy, 2 teleport, trapdoor | **Egyptian crypt** | radio valves, antenna; hazard signs | |
| 17 | 8 orange | wood | 12 | 4 lightning, ray gun, teleport, 4 trapdoor | **Library / study** | Tesla coil, spark gap; radio valves, antenna; targets, weapon rack; hazard signs | |

## Doublecross (15 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 14 light blue | marble | 10 | key, lock, 4 teleport, 4 trapdoor, 4 conveyor, 4 Frankenstein | **Castle gate** | green tanks, operating table; radio valves, antenna; crates, hoppers; hazard signs | |
| 1 | 8 orange | wood | 14 | 2 field, teleport, 5 trapdoor, 4 Frankenstein | **Library / study** | green tanks, operating table; radio valves, antenna; warning signs, capacitors; hazard signs | |
| 2 | 12 grey | cobblestones | 10 | 2 lightning, 2 field, ray gun, teleport, conveyor, Frankenstein | **Dungeon** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; targets, weapon rack; crates, hoppers | |
| 3 | 10 light red | bricks | 9 | lightning, 5 field, 2 teleport, 4 trapdoor | **Boiler room** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; hazard signs | |
| 4 | 6 blue | steel | 10 | lightning, 3 field, ray gun, 2 trapdoor, 4 conveyor, Frankenstein | **Power station** | green tanks, operating table; Tesla coil, spark gap; warning signs, capacitors; targets, weapon rack; crates, hoppers; hazard signs | |
| 5 | 10 light red | bricks | 7 | 4 lightning, ray gun, Frankenstein | **Boiler room** | green tanks, operating table; Tesla coil, spark gap; targets, weapon rack | |
| 6 | 5 green | verdigris copper | 9 | lightning, 5 field, 3 teleport, 8 trapdoor | **Alchemy laboratory** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; hazard signs | |
| 7 | 7 yellow | brass | 17 | lightning, 2 field, key, lock, 3 ray gun, teleport, 2 trapdoor, conveyor | **Clockwork room** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; targets, weapon rack; crates, hoppers; hazard signs | |
| 8 | 14 light blue | marble | 10 | 4 lightning, ray gun, 3 trapdoor | **Mausoleum** | Tesla coil, spark gap; targets, weapon rack; hazard signs | |
| 9 | 5 green | verdigris copper | 25 | 4 field, Frankenstein | **Alchemy laboratory** | green tanks, operating table; warning signs, capacitors | |
| 10 | 8 orange | wood | 7 | 4 mummy, teleport, 4 conveyor, Frankenstein | **Egyptian crypt** | green tanks, operating table; radio valves, antenna; crates, hoppers | |
| 11 | 6 blue | steel | 13 | 2 lightning, teleport, 4 trapdoor, 2 conveyor, 4 Frankenstein | **Power station** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; crates, hoppers; hazard signs | |
| 12 | 10 light red | bricks | 11 | 3 field, 3 ray gun, 4 teleport, 3 trapdoor | **Boiler room** | radio valves, antenna; warning signs, capacitors; targets, weapon rack; hazard signs | |
| 13 | 8 orange | wood | 17 | 2 field, 2 teleport, 4 trapdoor, Frankenstein | **Library / study** | green tanks, operating table; radio valves, antenna; warning signs, capacitors; hazard signs | |
| 14 | 12 grey | cobblestones | 7 | 3 field, 3 teleport, 7 trapdoor, 3 Frankenstein | **Dungeon** | green tanks, operating table; radio valves, antenna; warning signs, capacitors; hazard signs | |

## Freedonia (5 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 6 blue | steel | 5 | - | **Castle gate** | - | |
| 1 | 3 cyan | tiles | 12 | lightning, key, lock, 3 trapdoor, 2 Frankenstein | **Tiled laboratory** | green tanks, operating table; Tesla coil, spark gap; hazard signs | |
| 2 | 5 green | verdigris copper | 10 | 5 teleport, 4 conveyor, 4 Frankenstein | **Alchemy laboratory** | green tanks, operating table; radio valves, antenna; crates, hoppers | |
| 3 | 12 grey | cobblestones | 9 | field, 2 mummy, key, lock, 2 ray gun | **Egyptian crypt** | warning signs, capacitors; targets, weapon rack | |
| 4 | 10 light red | bricks | 8 | 5 lightning, Frankenstein | **Boiler room** | green tanks, operating table; Tesla coil, spark gap | |

## Lovecraft (15 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 5 green | verdigris copper | 14 | field, 4 conveyor | **Alchemy laboratory** | warning signs, capacitors; crates, hoppers | |
| 1 | 8 orange | wood | 16 | 3 lightning, 3 field, key, lock, 3 teleport, 3 trapdoor, conveyor | **Library / study** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; crates, hoppers; hazard signs | |
| 2 | 6 blue | steel | 10 | teleport, 4 trapdoor, conveyor, 4 Frankenstein | **Power station** | green tanks, operating table; radio valves, antenna; crates, hoppers; hazard signs | |
| 3 | 7 yellow | brass | 14 | lightning, 4 field, teleport | **Clockwork room** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors | |
| 4 | 12 grey | cobblestones | 10 | 4 lightning, 2 ray gun, 5 teleport | **Castle gate** | Tesla coil, spark gap; radio valves, antenna; targets, weapon rack | |
| 5 | 10 light red | bricks | 10 | 3 lightning, field, key, lock, teleport, 2 trapdoor, 3 conveyor, 2 Frankenstein | **Boiler room** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; crates, hoppers; hazard signs | |
| 6 | 15 light grey | iron grating | 8 | 4 lightning | **Industrial catwalks** | Tesla coil, spark gap | |
| 7 | 10 light red | bricks | 11 | 2 lightning, 3 trapdoor, 4 Frankenstein | **Boiler room** | green tanks, operating table; Tesla coil, spark gap; hazard signs | |
| 8 | 8 orange | wood | 6 | key, lock, 5 trapdoor, 4 conveyor, 4 Frankenstein | **Library / study** | green tanks, operating table; crates, hoppers; hazard signs | |
| 9 | 6 blue | steel | 9 | 4 lightning, mummy, ray gun, 3 teleport | **Egyptian crypt** | Tesla coil, spark gap; radio valves, antenna; targets, weapon rack | |
| 10 | 6 blue | steel | 9 | 2 lightning, 2 field, key, lock, ray gun, 4 trapdoor | **Power station** | Tesla coil, spark gap; warning signs, capacitors; targets, weapon rack; hazard signs | |
| 11 | 10 light red | bricks | 3 | 6 lightning, key, lock | **Boiler room** | Tesla coil, spark gap | |
| 12 | 14 light blue | marble | 10 | 5 ray gun, 2 teleport | **Mausoleum** | radio valves, antenna; targets, weapon rack | |
| 13 | 4 purple | stone | 16 | field, conveyor, 4 Frankenstein | **Gothic hall** | green tanks, operating table; warning signs, capacitors; crates, hoppers | |
| 14 | 7 yellow | brass | 6 | 2 lightning, 3 field, ray gun, teleport, 2 trapdoor, 3 conveyor | **Clockwork room** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; targets, weapon rack; crates, hoppers; hazard signs | |

## Parthenia (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 3 cyan | tiles | 4 | - | **Tiled laboratory** | - | |
| 1 | 14 light blue | marble | 4 | 4 lightning, field, 5 trapdoor | **Mausoleum** | Tesla coil, spark gap; warning signs, capacitors; hazard signs | |
| 2 | 6 blue | steel | 4 | 5 lightning, 5 trapdoor | **Power station** | Tesla coil, spark gap; hazard signs | |
| 3 | 14 light blue | marble | 4 | 5 lightning, 4 trapdoor | **Mausoleum** | Tesla coil, spark gap; hazard signs | |
| 4 | 3 cyan | tiles | 6 | 4 lightning, ray gun | **Castle gate** | Tesla coil, spark gap; targets, weapon rack | |
| 5 | 13 light green | mossy stone | 7 | 2 Frankenstein | **Flooded crypt** | green tanks, operating table | |
| 6 | 13 light green | mossy stone | 6 | 3 field, 3 mummy, key, lock | **Egyptian crypt** | warning signs, capacitors | |
| 7 | 5 green | verdigris copper | 8 | 4 Frankenstein | **Alchemy laboratory** | green tanks, operating table | |
| 8 | 5 green | verdigris copper | 7 | 6 field, key, lock | **Alchemy laboratory** | warning signs, capacitors | |
| 9 | 12 grey | cobblestones | 8 | lightning, field, 3 mummy, key, 5 trapdoor, 3 conveyor, Frankenstein | **Egyptian crypt** | green tanks, operating table; Tesla coil, spark gap; warning signs, capacitors; crates, hoppers; hazard signs | |
| 10 | 10 light red | bricks | 9 | lightning, 2 mummy, lock, trapdoor | **Egyptian crypt** | Tesla coil, spark gap; hazard signs | |
| 11 | 7 yellow | brass | 11 | 3 mummy, ray gun, teleport | **Egyptian crypt** | radio valves, antenna; targets, weapon rack | |
| 12 | 15 light grey | iron grating | 5 | ray gun | **Industrial catwalks** | targets, weapon rack | |
| 13 | 7 yellow | brass | 6 | 4 lightning, 4 teleport, 4 trapdoor | **Clockwork room** | Tesla coil, spark gap; radio valves, antenna; hazard signs | |
| 14 | 10 light red | bricks | 10 | lightning, 4 field, key, 2 lock, ray gun, teleport, 4 conveyor | **Boiler room** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; targets, weapon rack; crates, hoppers | |
| 15 | 12 grey | cobblestones | 7 | key, ray gun, 5 Frankenstein | **Dungeon** | green tanks, operating table; targets, weapon rack | |

## Rittenhouse (19 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 6 blue | steel | 10 | 4 lightning, 2 field, lock, 2 teleport | **Castle gate** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors | |
| 1 | 8 orange | wood | 11 | 5 lightning, field, key | **Library / study** | Tesla coil, spark gap; warning signs, capacitors | |
| 2 | 6 blue | steel | 9 | 6 lightning, lock, 5 teleport | **Power station** | Tesla coil, spark gap; radio valves, antenna | |
| 3 | 5 green | verdigris copper | 13 | 5 lightning, key, lock, teleport, 7 trapdoor | **Alchemy laboratory** | Tesla coil, spark gap; radio valves, antenna; hazard signs | |
| 4 | 14 light blue | marble | 8 | lightning, 5 trapdoor, conveyor, 5 Frankenstein | **Mausoleum** | green tanks, operating table; Tesla coil, spark gap; crates, hoppers; hazard signs | |
| 5 | 10 light red | bricks | 9 | lightning, 2 field, trapdoor, conveyor, 3 Frankenstein | **Boiler room** | green tanks, operating table; Tesla coil, spark gap; warning signs, capacitors; crates, hoppers; hazard signs | |
| 6 | 6 blue | steel | 13 | 6 mummy, teleport, 7 conveyor | **Egyptian crypt** | radio valves, antenna; crates, hoppers | |
| 7 | 14 light blue | marble | 15 | 6 lightning, teleport | **Mausoleum** | Tesla coil, spark gap; radio valves, antenna | |
| 8 | 10 light red | bricks | 17 | 3 lightning, key, 7 conveyor | **Boiler room** | Tesla coil, spark gap; crates, hoppers | |
| 9 | 8 orange | wood | 5 | 4 lightning, 4 trapdoor | **Library / study** | Tesla coil, spark gap; hazard signs | |
| 10 | 7 yellow | brass | 5 | 4 lightning, 4 trapdoor | **Clockwork room** | Tesla coil, spark gap; hazard signs | |
| 11 | 5 green | verdigris copper | 14 | 4 field, ray gun, 3 teleport, 3 trapdoor | **Alchemy laboratory** | radio valves, antenna; warning signs, capacitors; targets, weapon rack; hazard signs | |
| 12 | 8 orange | wood | 10 | 4 mummy, teleport | **Egyptian crypt** | radio valves, antenna | |
| 13 | 7 yellow | brass | 13 | ray gun, teleport, 8 trapdoor, conveyor | **Clockwork room** | radio valves, antenna; targets, weapon rack; crates, hoppers; hazard signs | |
| 14 | 5 green | verdigris copper | 12 | lightning, 4 field, ray gun, 6 conveyor | **Alchemy laboratory** | Tesla coil, spark gap; warning signs, capacitors; targets, weapon rack; crates, hoppers | |
| 15 | 14 light blue | marble | 11 | 3 field, 4 teleport, 3 Frankenstein | **Mausoleum** | green tanks, operating table; radio valves, antenna; warning signs, capacitors | |
| 16 | 15 light grey | iron grating | 12 | 6 field, key, lock, 9 teleport, 3 trapdoor | **Industrial catwalks** | radio valves, antenna; warning signs, capacitors; hazard signs | |
| 17 | 0 black | basalt | 4 | 8 lightning, 4 trapdoor | **Volcanic forge** | Tesla coil, spark gap; hazard signs | |
| 18 | 12 grey | cobblestones | 10 | lightning, field, ray gun, teleport, 9 trapdoor, conveyor | **Dungeon** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; targets, weapon rack; crates, hoppers; hazard signs | |

## Romania (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 7 yellow | brass | 2 | - | **Clockwork room** | - | |
| 1 | 8 orange | wood | 14 | 3 lightning, teleport, 4 trapdoor, conveyor, 3 Frankenstein | **Castle gate** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; crates, hoppers; hazard signs | |
| 2 | 5 green | verdigris copper | 10 | 3 lightning, 3 mummy, key, lock, teleport, 6 trapdoor | **Egyptian crypt** | Tesla coil, spark gap; radio valves, antenna; hazard signs | |
| 3 | 10 light red | bricks | 11 | 3 lightning, 3 field, trapdoor, conveyor | **Boiler room** | Tesla coil, spark gap; warning signs, capacitors; crates, hoppers; hazard signs | |
| 4 | 14 light blue | marble | 9 | 3 lightning, key, lock, ray gun, trapdoor, 3 conveyor | **Mausoleum** | Tesla coil, spark gap; targets, weapon rack; crates, hoppers; hazard signs | |
| 5 | 12 grey | cobblestones | 12 | 3 lightning, 3 field, 4 teleport | **Dungeon** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors | |
| 6 | 6 blue | steel | 11 | 4 lightning, 2 field, conveyor | **Power station** | Tesla coil, spark gap; warning signs, capacitors; crates, hoppers | |
| 7 | 7 yellow | brass | 8 | lightning, field, teleport, 4 conveyor, 4 Frankenstein | **Clockwork room** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; crates, hoppers | |
| 8 | 15 light grey | iron grating | 11 | lightning, field, ray gun, 3 Frankenstein | **Industrial catwalks** | green tanks, operating table; Tesla coil, spark gap; warning signs, capacitors; targets, weapon rack | |
| 9 | 8 orange | wood | 11 | 2 lightning, teleport, trapdoor, 2 conveyor, 4 Frankenstein | **Library / study** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; crates, hoppers; hazard signs | |
| 10 | 10 light red | bricks | 8 | field, 3 mummy, ray gun, teleport, 2 trapdoor, conveyor, Frankenstein | **Egyptian crypt** | green tanks, operating table; radio valves, antenna; warning signs, capacitors; targets, weapon rack; crates, hoppers; hazard signs | |
| 11 | 10 light red | bricks | 8 | 4 lightning, field, 4 trapdoor, 4 conveyor | **Boiler room** | Tesla coil, spark gap; warning signs, capacitors; crates, hoppers; hazard signs | |
| 12 | 8 orange | wood | 14 | lightning, 5 field, 5 teleport, 4 conveyor | **Library / study** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; crates, hoppers | |
| 13 | 12 grey | cobblestones | 14 | 6 lightning, teleport, conveyor | **Dungeon** | Tesla coil, spark gap; radio valves, antenna; crates, hoppers | |
| 14 | 6 blue | steel | 12 | 4 mummy, ray gun, 9 teleport, 4 conveyor | **Egyptian crypt** | radio valves, antenna; targets, weapon rack; crates, hoppers | |
| 15 | 5 green | verdigris copper | 13 | ray gun, 4 trapdoor | **Alchemy laboratory** | targets, weapon rack; hazard signs | |

## Sylvania (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 10 light red | bricks | 4 | - | **Boiler room** | - | |
| 1 | 5 green | verdigris copper | 8 | 2 lightning, key, lock, ray gun, 2 teleport | **Alchemy laboratory** | Tesla coil, spark gap; radio valves, antenna; targets, weapon rack | |
| 2 | 14 light blue | marble | 11 | - | **Mausoleum** | - | |
| 3 | 14 light blue | marble | 14 | - | **Mausoleum** | - | |
| 4 | 14 light blue | marble | 17 | - | **Mausoleum** | - | |
| 5 | 14 light blue | marble | 13 | - | **Mausoleum** | - | |
| 6 | 14 light blue | marble | 16 | - | **Mausoleum** | - | |
| 7 | 14 light blue | marble | 14 | - | **Mausoleum** | - | |
| 8 | 4 purple | stone | 11 | 4 lightning, field, key, 3 trapdoor, Frankenstein | **Gothic hall** | green tanks, operating table; Tesla coil, spark gap; warning signs, capacitors; hazard signs | |
| 9 | 6 blue | steel | 12 | 3 trapdoor, 3 Frankenstein | **Power station** | green tanks, operating table; hazard signs | |
| 10 | 3 cyan | tiles | 8 | lightning, field, 3 mummy, ray gun, conveyor | **Egyptian crypt** | Tesla coil, spark gap; warning signs, capacitors; targets, weapon rack; crates, hoppers | |
| 11 | 12 grey | cobblestones | 7 | Frankenstein | **Dungeon** | green tanks, operating table | |
| 12 | 13 light green | mossy stone | 8 | 2 lightning, lock, 2 trapdoor, 2 conveyor | **Flooded crypt** | Tesla coil, spark gap; crates, hoppers; hazard signs | |
| 13 | 14 light blue | marble | 7 | 4 mummy, 4 trapdoor, 5 conveyor | **Egyptian crypt** | crates, hoppers; hazard signs | |
| 14 | 4 purple | stone | 11 | lightning, field, mummy, key, lock, 2 Frankenstein | **Egyptian crypt** | green tanks, operating table; Tesla coil, spark gap; warning signs, capacitors | |
| 15 | 7 yellow | brass | 9 | lightning, 2 mummy, ray gun, teleport | **Castle gate** | Tesla coil, spark gap; radio valves, antenna; targets, weapon rack | |

## Tannenbaum (10 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 12 grey | cobblestones | 7 | 7 key | **Dungeon** | - | |
| 1 | 3 cyan | tiles | 9 | 5 lightning, ray gun, conveyor | **Tiled laboratory** | Tesla coil, spark gap; targets, weapon rack; crates, hoppers | |
| 2 | 15 light grey | iron grating | 9 | 6 mummy, 2 lock, 6 trapdoor | **Egyptian crypt** | hazard signs | |
| 3 | 4 purple | stone | 11 | 9 teleport, 9 trapdoor | **Gothic hall** | radio valves, antenna; hazard signs | |
| 4 | 6 blue | steel | 10 | 6 field, 2 lock, 7 teleport, trapdoor | **Power station** | radio valves, antenna; warning signs, capacitors; hazard signs | |
| 5 | 7 yellow | brass | 8 | 2 lightning, 3 lock, 4 teleport, 3 trapdoor, 3 Frankenstein | **Clockwork room** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; hazard signs | |
| 6 | 10 light red | bricks | 6 | 4 lightning, ray gun, trapdoor, 4 conveyor | **Boiler room** | Tesla coil, spark gap; targets, weapon rack; crates, hoppers; hazard signs | |
| 7 | 13 light green | mossy stone | 10 | lightning, ray gun, trapdoor, 3 conveyor, 3 Frankenstein | **Flooded crypt** | green tanks, operating table; Tesla coil, spark gap; targets, weapon rack; crates, hoppers; hazard signs | |
| 8 | 14 light blue | marble | 11 | lightning, 4 trapdoor, conveyor, 4 Frankenstein | **Mausoleum** | green tanks, operating table; Tesla coil, spark gap; crates, hoppers; hazard signs | |
| 9 | 5 green | verdigris copper | 11 | 6 lightning, 3 teleport, 4 trapdoor, 2 conveyor | **Castle gate** | Tesla coil, spark gap; radio valves, antenna; crates, hoppers; hazard signs | |

## Teasdale (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Accents from the objects | Chosen |
|---|---|---|---|---|---|---|---|
| 0 | 12 grey | cobblestones | 3 | lock | **Castle gate** | - | |
| 1 | 10 light red | bricks | 9 | 5 mummy, Frankenstein | **Egyptian crypt** | green tanks, operating table | |
| 2 | 13 light green | mossy stone | 12 | 5 field, 4 trapdoor | **Flooded crypt** | warning signs, capacitors; hazard signs | |
| 3 | 3 cyan | tiles | 10 | lock, 4 trapdoor, 3 conveyor, 6 Frankenstein | **Tiled laboratory** | green tanks, operating table; crates, hoppers; hazard signs | |
| 4 | 4 purple | stone | 11 | 3 lightning, 3 field, 6 teleport, 5 trapdoor, conveyor | **Gothic hall** | Tesla coil, spark gap; radio valves, antenna; warning signs, capacitors; crates, hoppers; hazard signs | |
| 5 | 10 light red | bricks | 10 | 8 lightning | **Boiler room** | Tesla coil, spark gap | |
| 6 | 14 light blue | marble | 14 | 4 lightning, 2 field, 6 trapdoor | **Mausoleum** | Tesla coil, spark gap; warning signs, capacitors; hazard signs | |
| 7 | 5 green | verdigris copper | 14 | 2 lightning, 3 trapdoor, conveyor, 3 Frankenstein | **Alchemy laboratory** | green tanks, operating table; Tesla coil, spark gap; crates, hoppers; hazard signs | |
| 8 | 15 light grey | iron grating | 5 | 2 lightning, 3 mummy, ray gun, 5 trapdoor | **Egyptian crypt** | Tesla coil, spark gap; targets, weapon rack; hazard signs | |
| 9 | 6 blue | steel | 12 | 6 field, 2 trapdoor | **Power station** | warning signs, capacitors; hazard signs | |
| 10 | 7 yellow | brass | 6 | 3 lightning, 3 teleport, 3 Frankenstein | **Clockwork room** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna | |
| 11 | 5 green | verdigris copper | 16 | 6 field, 6 teleport | **Alchemy laboratory** | radio valves, antenna; warning signs, capacitors | |
| 12 | 8 orange | wood | 7 | 2 lightning, 4 mummy, 4 teleport, 2 conveyor | **Egyptian crypt** | Tesla coil, spark gap; radio valves, antenna; crates, hoppers | |
| 13 | 10 light red | bricks | 9 | 5 lightning, key, teleport | **Boiler room** | Tesla coil, spark gap; radio valves, antenna | |
| 14 | 13 light green | mossy stone | 13 | 5 lightning, key, ray gun | **Flooded crypt** | Tesla coil, spark gap; targets, weapon rack | |
| 15 | 8 orange | wood | 11 | 3 lightning, 5 teleport, 5 trapdoor, conveyor, 3 Frankenstein | **Library / study** | green tanks, operating table; Tesla coil, spark gap; radio valves, antenna; crates, hoppers; hazard signs | |

## Totals of the suggested themes

- Egyptian crypt: 28
- Boiler room: 26
- Mausoleum: 21
- Alchemy laboratory: 20
- Power station: 20
- Dungeon: 17
- Clockwork room: 16
- Library / study: 15
- Castle gate: 14
- Gothic hall: 12
- Flooded crypt: 11
- Tiled laboratory: 8
- Industrial catwalks: 6
- Volcanic forge: 3
