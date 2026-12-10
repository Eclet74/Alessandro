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
tanks near Frankenstein coffins). Each room lists one light source (torches, candelabra, lamps
...) and 3 to 5 backdrop elements: 5 when the room has few walkways (more free wall), 3 when it
is crowded; elements tied to the game objects come first, the others rotate through the theme
pool so rooms with the same theme differ. The object-driven themes below can be used instead where the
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

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 3 cyan | tiles | 1 | - | **Tiled laboratory** | caged green lab lamps | iron lung; specimen jars with creature silhouettes; brain in a jar wired to a meter; anatomical chart of a monster; operating table with leather straps | |
| 1 | 4 purple | stone | 3 | - | **Gothic hall** | iron candelabra | torn tapestry with a bat crest; grandfather clock stopped at midnight; suit of armour holding an axe; cobwebbed pipe organ; portrait whose eyes follow you | |
| 2 | 5 green | verdigris copper | 3 | - | **Alchemy laboratory** | candles in skull holders | shelf of potion bottles and skulls; Bunsen burner under a boiling flask; homunculus in a bell jar; dusty grimoire on a lectern; bubbling alembics with creature silhouettes | |
| 3 | 10 light red | bricks | 2 | 4 lightning | **Boiler room** | caged bulbs | Tesla coil with purple arcs; pipes with dripping water; warning sign on a boiler; riveted boiler with pressure gauges; furnace mouth with glowing coals | |
| 4 | 7 yellow | brass | 1 | field | **Clockwork room** | caged bulbs | danger high voltage sign; steam valve wheel; automaton figure on a stand; clock face seen from behind; giant gears turning | |
| 5 | 8 orange | wood | 2 | mummy | **Egyptian crypt** | wall torches | statue of Anubis; scattered gold and scarabs; tana leaves brewing in a bowl; wall of hieroglyphs; canopic jars | |
| 6 | 6 blue | steel | 1 | key, lock | **Power station** | flickering industrial lamps | thick cables and porcelain insulators; danger high voltage sign; oscilloscope with a green trace; Tesla coil with purple arcs; marble switchboard with brass gauges | |
| 7 | 12 grey | cobblestones | 1 | ray gun | **Dungeon** | wall torches | target dummies with scorch marks; rats near a drain; scratch marks counting days; straw and an empty bowl; barred cell with a skeleton | |
| 8 | 13 light green | mossy stone | 5 | teleport | **Flooded crypt** | pale moonlight from a grate | radio valves and a radar screen; dripping cracks and puddles; mouldy burial niches; roots breaking through the wall | |
| 9 | 14 light blue | marble | 2 | trapdoor | **Mausoleum** | votive candles | pit warning sign; marble statue of a weeping angel; funeral urns; sealed sarcophagus; stone columns | |
| 10 | 15 light grey | iron grating | 2 | conveyor | **Industrial catwalks** | swinging hanging lamp | crates stamped with skulls; fuse boxes; large ventilation fan; crane hook and chains; steam vents | |
| 11 | 3 cyan | tiles | 5 | Frankenstein | **Tiled laboratory** | caged green lab lamps | tank with a floating figure in green liquid; iron lung; specimen jars with creature silhouettes; brain in a jar wired to a meter | |
| 12 | 4 purple | stone | 1 | - | **Castle gate** | lanterns beside the gate | moon and bats over the battlements; stone gargoyles; creeping fog at the threshold; iron-bound gate with skull knocker; portcullis and night sky | |

## Alternation (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 8 orange | wood | 7 | 4 lock, teleport | **Library / study** | green banker lamps | radio valves and a radar screen; gramophone; bookshelves with old tomes; globe and telescope | |
| 1 | 3 cyan | tiles | 10 | 5 field, lock | **Tiled laboratory** | caged green lab lamps | danger high voltage sign; operating table with leather straps; glass cabinet of surgical tools | |
| 2 | 0 black | basalt | 7 | lightning, 6 conveyor | **Volcanic forge** | lava glow and braziers | Tesla coil with purple arcs; crates stamped with skulls; hanging chains and hooks; iron maiden | |
| 3 | 12 grey | cobblestones | 14 | 4 lightning, 2 field, lock, 6 trapdoor | **Dungeon** | a single lantern on a hook | Tesla coil with purple arcs; danger high voltage sign; scratch marks counting days | |
| 4 | 6 blue | steel | 8 | 3 mummy, key, 3 trapdoor, 3 conveyor | **Egyptian crypt** | oil braziers | crates stamped with skulls; pit warning sign; statue of Anubis | |
| 5 | 0 black | basalt | 13 | 12 trapdoor | **Volcanic forge** | lava glow and braziers | pit warning sign; cracked wall with glowing lava veins; anvil with half-forged shackles | |
| 6 | 4 purple | stone | 13 | lightning, lock, ray gun, 8 trapdoor, conveyor, 4 Frankenstein | **Gothic hall** | moonlight through gothic windows | tank with a floating figure in green liquid; Tesla coil with purple arcs; cobwebbed pipe organ | |
| 7 | 4 purple | stone | 20 | 4 lightning, key, trapdoor | **Gothic hall** | moonlight through gothic windows | Tesla coil with purple arcs; pit warning sign; suit of armour holding an axe | |
| 8 | 7 yellow | brass | 7 | 4 lightning, field, key, ray gun | **Clockwork room** | caged bulbs | Tesla coil with purple arcs; danger high voltage sign; automaton figure on a stand; clock face seen from behind | |
| 9 | 15 light grey | iron grating | 8 | lightning, 4 field, key, 9 trapdoor | **Industrial catwalks** | caged bulbs | Tesla coil with purple arcs; danger high voltage sign; large ventilation fan | |
| 10 | 5 green | verdigris copper | 8 | 4 lightning, field, conveyor | **Alchemy laboratory** | oil lamps and Bunsen flames | Tesla coil with purple arcs; danger high voltage sign; homunculus in a bell jar | |
| 11 | 5 green | verdigris copper | 12 | 6 lightning | **Alchemy laboratory** | oil lamps and Bunsen flames | Tesla coil with purple arcs; homunculus in a bell jar; dusty grimoire on a lectern | |
| 12 | 6 blue | steel | 9 | lightning, key, 2 trapdoor, 3 conveyor, 3 Frankenstein | **Power station** | flickering industrial lamps | tank with a floating figure in green liquid; Tesla coil with purple arcs; danger high voltage sign | |
| 13 | 14 light blue | marble | 9 | 3 lightning, 2 mummy, ray gun | **Castle gate** | wall torches | Tesla coil with purple arcs; target dummies with scorch marks; creeping fog at the threshold | |
| 14 | 3 cyan | tiles | 6 | field, key, ray gun, 4 trapdoor, Frankenstein | **Tiled laboratory** | surgical lamp on a swing arm | tank with a floating figure in green liquid; danger high voltage sign; iron lung; specimen jars with creature silhouettes | |
| 15 | 13 light green | mossy stone | 11 | key, 2 ray gun, 13 trapdoor | **Flooded crypt** | candles on the niches | target dummies with scorch marks; pit warning sign; low creeping fog | |

## Baskerville (18 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 8 orange | wood | 12 | 4 lightning, field, key, lock, ray gun, 4 trapdoor | **Library / study** | oil lanterns | Tesla coil with purple arcs; danger high voltage sign; human skull on the desk | |
| 1 | 8 orange | wood | 7 | 3 mummy, lock, ray gun, 3 teleport | **Castle gate** | wall torches | radio valves and a radar screen; target dummies with scorch marks; iron-bound gate with skull knocker; portcullis and night sky | |
| 2 | 7 yellow | brass | 21 | 3 ray gun | **Clockwork room** | gas lamps | target dummies with scorch marks; automaton figure on a stand; clock face seen from behind | |
| 3 | 10 light red | bricks | 8 | 2 lightning, 4 field, trapdoor, 5 conveyor | **Boiler room** | wall torches | Tesla coil with purple arcs; danger high voltage sign; coal heap and shovel | |
| 4 | 5 green | verdigris copper | 18 | teleport, 5 trapdoor, conveyor, 5 Frankenstein | **Alchemy laboratory** | oil lamps and Bunsen flames | tank with a floating figure in green liquid; radio valves and a radar screen; dusty grimoire on a lectern | |
| 5 | 10 light red | bricks | 7 | 5 trapdoor, Frankenstein | **Boiler room** | furnace glow | tank with a floating figure in green liquid; pit warning sign; steam valve venting; pipes with dripping water | |
| 6 | 14 light blue | marble | 7 | 2 trapdoor, Frankenstein | **Mausoleum** | candelabra | tank with a floating figure in green liquid; pit warning sign; epitaph plaque; marble statue of a weeping angel | |
| 7 | 12 grey | cobblestones | 7 | lightning, 3 teleport, 6 trapdoor, 3 conveyor, 3 Frankenstein | **Dungeon** | a single lantern on a hook | tank with a floating figure in green liquid; Tesla coil with purple arcs; straw and an empty bowl; barred cell with a skeleton | |
| 8 | 13 light green | mossy stone | 15 | 4 lightning, key, 3 trapdoor, 3 conveyor | **Flooded crypt** | wall torches | Tesla coil with purple arcs; crates stamped with skulls; roots breaking through the wall | |
| 9 | 14 light blue | marble | 12 | lightning, field, key, 2 lock, ray gun, teleport, conveyor, 3 Frankenstein | **Mausoleum** | votive candles | tank with a floating figure in green liquid; Tesla coil with purple arcs; dead flower wreath | |
| 10 | 12 grey | cobblestones | 12 | 4 lightning, 3 teleport, 2 Frankenstein | **Dungeon** | wall torches | tank with a floating figure in green liquid; Tesla coil with purple arcs; scratch marks counting days | |
| 11 | 4 purple | stone | 8 | 6 lightning | **Gothic hall** | iron candelabra | Tesla coil with purple arcs; suit of armour holding an axe; cobwebbed pipe organ | |
| 12 | 6 blue | steel | 13 | lightning, key, lock, ray gun, 4 trapdoor, conveyor, 4 Frankenstein | **Power station** | caged bulbs | tank with a floating figure in green liquid; Tesla coil with purple arcs; danger high voltage sign | |
| 13 | 6 blue | steel | 10 | ray gun, 3 teleport, 5 trapdoor, 4 Frankenstein | **Power station** | flickering industrial lamps | tank with a floating figure in green liquid; radio valves and a radar screen; danger high voltage sign | |
| 14 | 8 orange | wood | 10 | 3 lightning, 2 teleport, 3 Frankenstein | **Library / study** | oil lanterns | tank with a floating figure in green liquid; Tesla coil with purple arcs; portrait of Dr. Creep | |
| 15 | 4 purple | stone | 6 | 6 field, 9 trapdoor | **Gothic hall** | wall torches | danger high voltage sign; pit warning sign; portrait whose eyes follow you; stuffed wolf head trophy | |
| 16 | 6 blue | steel | 17 | 2 lightning, 2 field, 2 trapdoor, 2 Frankenstein | **Power station** | caged bulbs | tank with a floating figure in green liquid; Tesla coil with purple arcs; marble switchboard with brass gauges | |
| 17 | 7 yellow | brass | 7 | 2 lightning, 4 mummy, trapdoor, 4 conveyor | **Egyptian crypt** | oil braziers | Tesla coil with purple arcs; crates stamped with skulls; canopic jars; upright sarcophagus | |

## Callanwolde (24 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 14 light blue | marble | 11 | 4 lightning, key | **Mausoleum** | moonlight from a high window | Tesla coil with purple arcs; marble statue of a weeping angel; funeral urns | |
| 1 | 3 cyan | tiles | 7 | 5 lightning, teleport, 5 trapdoor | **Castle gate** | lanterns beside the gate | Tesla coil with purple arcs; radio valves and a radar screen; creeping fog at the threshold; iron-bound gate with skull knocker | |
| 2 | 10 light red | bricks | 15 | 3 field, key, 3 trapdoor | **Boiler room** | caged bulbs | danger high voltage sign; pit warning sign; riveted boiler with pressure gauges | |
| 3 | 7 yellow | brass | 11 | field, 3 mummy, 12 trapdoor | **Egyptian crypt** | oil braziers | danger high voltage sign; pit warning sign; wall of hieroglyphs | |
| 4 | 12 grey | cobblestones | 12 | 2 lightning, lock, trapdoor, 3 conveyor | **Dungeon** | a single lantern on a hook | Tesla coil with purple arcs; crates stamped with skulls; straw and an empty bowl | |
| 5 | 12 grey | cobblestones | 13 | 5 lightning, conveyor | **Dungeon** | wall torches | Tesla coil with purple arcs; crates stamped with skulls; chains and shackles on the wall | |
| 6 | 7 yellow | brass | 15 | 6 conveyor, 5 Frankenstein | **Clockwork room** | gas lamps | tank with a floating figure in green liquid; crates stamped with skulls; pendulum of a tower clock | |
| 7 | 10 light red | bricks | 15 | 6 lightning, key, teleport, 5 trapdoor | **Boiler room** | furnace glow | Tesla coil with purple arcs; radio valves and a radar screen; warning sign on a boiler | |
| 8 | 13 light green | mossy stone | 10 | ray gun, teleport, 7 trapdoor | **Flooded crypt** | candles on the niches | radio valves and a radar screen; target dummies with scorch marks; half-sunken coffin | |
| 9 | 5 green | verdigris copper | 6 | 5 field | **Alchemy laboratory** | oil lamps and Bunsen flames | danger high voltage sign; homunculus in a bell jar; dusty grimoire on a lectern; bubbling alembics with creature silhouettes | |
| 10 | 6 blue | steel | 8 | 3 field, lock, 4 teleport, 3 conveyor, 3 Frankenstein | **Power station** | flickering industrial lamps | tank with a floating figure in green liquid; radio valves and a radar screen; oscilloscope with a green trace | |
| 11 | 10 light red | bricks | 11 | 3 lightning, 3 field, key, teleport | **Boiler room** | furnace glow | Tesla coil with purple arcs; radio valves and a radar screen; steam valve venting | |
| 12 | 6 blue | steel | 10 | 3 lightning, lock, 3 Frankenstein | **Power station** | flickering industrial lamps | tank with a floating figure in green liquid; Tesla coil with purple arcs; thick cables and porcelain insulators | |
| 13 | 5 green | verdigris copper | 8 | 2 field, 2 mummy, 10 trapdoor | **Egyptian crypt** | wall torches | danger high voltage sign; pit warning sign; statue of Anubis | |
| 14 | 13 light green | mossy stone | 7 | lightning, 5 field, teleport, 4 trapdoor, conveyor | **Flooded crypt** | pale moonlight from a grate | Tesla coil with purple arcs; radio valves and a radar screen; dripping cracks and puddles; mouldy burial niches | |
| 15 | 13 light green | mossy stone | 6 | lightning, 5 Frankenstein | **Flooded crypt** | pale moonlight from a grate | tank with a floating figure in green liquid; Tesla coil with purple arcs; roots breaking through the wall; low creeping fog | |
| 16 | 13 light green | mossy stone | 10 | 2 lightning, 2 mummy, 2 ray gun | **Egyptian crypt** | oil braziers | Tesla coil with purple arcs; target dummies with scorch marks; upright sarcophagus | |
| 17 | 4 purple | stone | 9 | 2 lightning, lock, 2 ray gun | **Gothic hall** | wall torches | Tesla coil with purple arcs; target dummies with scorch marks; cobwebbed pipe organ | |
| 18 | 4 purple | stone | 19 | 2 field, lock, 2 ray gun | **Gothic hall** | wall torches | danger high voltage sign; target dummies with scorch marks; portrait whose eyes follow you | |
| 19 | 10 light red | bricks | 10 | 3 lightning, key, 6 trapdoor, 3 Frankenstein | **Boiler room** | furnace glow | tank with a floating figure in green liquid; Tesla coil with purple arcs; furnace mouth with glowing coals | |
| 20 | 7 yellow | brass | 8 | 6 lightning, trapdoor | **Clockwork room** | caged bulbs | Tesla coil with purple arcs; pit warning sign; steam pipes with pressure gauges | |
| 21 | 12 grey | cobblestones | 7 | 8 lightning, field | **Dungeon** | wall torches | Tesla coil with purple arcs; danger high voltage sign; barred cell with a skeleton; chains and shackles on the wall | |
| 22 | 12 grey | cobblestones | 8 | 5 lightning, field | **Dungeon** | wall torches | Tesla coil with purple arcs; danger high voltage sign; scratch marks counting days | |
| 23 | 7 yellow | brass | 11 | 6 field, teleport, trapdoor | **Clockwork room** | gas lamps | radio valves and a radar screen; danger high voltage sign; steam pipes with pressure gauges | |

## Carpathia (18 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 4 purple | stone | 6 | 5 lock | **Gothic hall** | moonlight through gothic windows | gothic window with full moon and lightning; torn tapestry with a bat crest; grandfather clock stopped at midnight; suit of armour holding an axe | |
| 1 | 8 orange | wood | 5 | 3 lightning, 3 mummy, 9 trapdoor | **Egyptian crypt** | oil braziers | Tesla coil with purple arcs; pit warning sign; scattered gold and scarabs; tana leaves brewing in a bowl | |
| 2 | 6 blue | steel | 12 | 3 lightning, field, ray gun, 7 teleport, 4 trapdoor | **Power station** | flickering industrial lamps | Tesla coil with purple arcs; radio valves and a radar screen; danger high voltage sign | |
| 3 | 10 light red | bricks | 9 | 2 lightning, 2 teleport, 4 trapdoor, 2 conveyor, 4 Frankenstein | **Boiler room** | caged bulbs | tank with a floating figure in green liquid; Tesla coil with purple arcs; pipes with dripping water | |
| 4 | 6 blue | steel | 18 | lightning, 2 field, ray gun, teleport | **Power station** | caged bulbs | Tesla coil with purple arcs; radio valves and a radar screen; marble switchboard with brass gauges | |
| 5 | 8 orange | wood | 8 | 6 field | **Library / study** | oil lanterns | danger high voltage sign; globe and telescope; human skull on the desk | |
| 6 | 4 purple | stone | 13 | 5 field, lock | **Castle gate** | lanterns beside the gate | danger high voltage sign; portcullis and night sky; moon and bats over the battlements | |
| 7 | 5 green | verdigris copper | 13 | lightning, key, 2 ray gun, teleport, conveyor | **Alchemy laboratory** | candles in skull holders | Tesla coil with purple arcs; radio valves and a radar screen; copper still with coiled tubes | |
| 8 | 10 light red | bricks | 9 | 3 lightning, 3 field, key, teleport, 2 trapdoor, 2 conveyor | **Boiler room** | wall torches | Tesla coil with purple arcs; radio valves and a radar screen; coal heap and shovel | |
| 9 | 14 light blue | marble | 8 | 4 lightning, 2 field, key, 2 teleport, 4 trapdoor | **Mausoleum** | moonlight from a high window | Tesla coil with purple arcs; radio valves and a radar screen; sealed sarcophagus | |
| 10 | 10 light red | bricks | 12 | 2 lightning, 2 mummy, key, teleport, 4 trapdoor, 2 conveyor, 2 Frankenstein | **Egyptian crypt** | wall torches | tank with a floating figure in green liquid; Tesla coil with purple arcs; upright sarcophagus | |
| 11 | 5 green | verdigris copper | 8 | 2 lightning, 2 field, key, teleport, 3 trapdoor, 2 conveyor, Frankenstein | **Alchemy laboratory** | candles in skull holders | tank with a floating figure in green liquid; Tesla coil with purple arcs; shelf of potion bottles and skulls | |
| 12 | 12 grey | cobblestones | 10 | 4 lightning, field, key, 4 trapdoor | **Dungeon** | wall torches | Tesla coil with purple arcs; danger high voltage sign; barred cell with a skeleton | |
| 13 | 8 orange | wood | 9 | lightning, 4 trapdoor, 2 conveyor, 3 Frankenstein | **Library / study** | green banker lamps | tank with a floating figure in green liquid; Tesla coil with purple arcs; bookshelves with old tomes | |
| 14 | 6 blue | steel | 7 | 4 lightning, ray gun, 7 trapdoor | **Power station** | flickering industrial lamps | Tesla coil with purple arcs; target dummies with scorch marks; marble switchboard with brass gauges; Jacob's ladder spark gap | |
| 15 | 10 light red | bricks | 12 | trapdoor, 2 conveyor, 6 Frankenstein | **Boiler room** | caged bulbs | tank with a floating figure in green liquid; crates stamped with skulls; furnace mouth with glowing coals | |
| 16 | 6 blue | steel | 9 | 6 mummy, 2 teleport, trapdoor | **Egyptian crypt** | oil braziers | radio valves and a radar screen; pit warning sign; statue of Anubis | |
| 17 | 8 orange | wood | 12 | 4 lightning, ray gun, teleport, 4 trapdoor | **Library / study** | candelabra | Tesla coil with purple arcs; radio valves and a radar screen; human skull on the desk | |

## Doublecross (15 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 14 light blue | marble | 10 | key, lock, 4 teleport, 4 trapdoor, 4 conveyor, 4 Frankenstein | **Castle gate** | wall torches | tank with a floating figure in green liquid; radio valves and a radar screen; creeping fog at the threshold | |
| 1 | 8 orange | wood | 14 | 2 field, teleport, 5 trapdoor, 4 Frankenstein | **Library / study** | oil lanterns | tank with a floating figure in green liquid; radio valves and a radar screen; globe and telescope | |
| 2 | 12 grey | cobblestones | 10 | 2 lightning, 2 field, ray gun, teleport, conveyor, Frankenstein | **Dungeon** | a single lantern on a hook | tank with a floating figure in green liquid; Tesla coil with purple arcs; barred cell with a skeleton | |
| 3 | 10 light red | bricks | 9 | lightning, 5 field, 2 teleport, 4 trapdoor | **Boiler room** | caged bulbs | Tesla coil with purple arcs; radio valves and a radar screen; pipes with dripping water | |
| 4 | 6 blue | steel | 10 | lightning, 3 field, ray gun, 2 trapdoor, 4 conveyor, Frankenstein | **Power station** | flickering industrial lamps | tank with a floating figure in green liquid; Tesla coil with purple arcs; oscilloscope with a green trace | |
| 5 | 10 light red | bricks | 7 | 4 lightning, ray gun, Frankenstein | **Boiler room** | furnace glow | tank with a floating figure in green liquid; Tesla coil with purple arcs; warning sign on a boiler; riveted boiler with pressure gauges | |
| 6 | 5 green | verdigris copper | 9 | lightning, 5 field, 3 teleport, 8 trapdoor | **Alchemy laboratory** | oil lamps and Bunsen flames | Tesla coil with purple arcs; radio valves and a radar screen; dusty grimoire on a lectern | |
| 7 | 7 yellow | brass | 17 | lightning, 2 field, key, lock, 3 ray gun, teleport, 2 trapdoor, conveyor | **Clockwork room** | gas lamps | Tesla coil with purple arcs; radio valves and a radar screen; steam valve wheel | |
| 8 | 14 light blue | marble | 10 | 4 lightning, ray gun, 3 trapdoor | **Mausoleum** | moonlight from a high window | Tesla coil with purple arcs; target dummies with scorch marks; marble statue of a weeping angel | |
| 9 | 5 green | verdigris copper | 25 | 4 field, Frankenstein | **Alchemy laboratory** | oil lamps and Bunsen flames | tank with a floating figure in green liquid; danger high voltage sign; homunculus in a bell jar | |
| 10 | 8 orange | wood | 7 | 4 mummy, teleport, 4 conveyor, Frankenstein | **Egyptian crypt** | wall torches | tank with a floating figure in green liquid; radio valves and a radar screen; canopic jars; upright sarcophagus | |
| 11 | 6 blue | steel | 13 | 2 lightning, teleport, 4 trapdoor, 2 conveyor, 4 Frankenstein | **Power station** | flickering industrial lamps | tank with a floating figure in green liquid; Tesla coil with purple arcs; marble switchboard with brass gauges | |
| 12 | 10 light red | bricks | 11 | 3 field, 3 ray gun, 4 teleport, 3 trapdoor | **Boiler room** | wall torches | radio valves and a radar screen; danger high voltage sign; warning sign on a boiler | |
| 13 | 8 orange | wood | 17 | 2 field, 2 teleport, 4 trapdoor, Frankenstein | **Library / study** | candelabra | tank with a floating figure in green liquid; radio valves and a radar screen; globe and telescope | |
| 14 | 12 grey | cobblestones | 7 | 3 field, 3 teleport, 7 trapdoor, 3 Frankenstein | **Dungeon** | wall torches | tank with a floating figure in green liquid; radio valves and a radar screen; scratch marks counting days; straw and an empty bowl | |

## Freedonia (5 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 6 blue | steel | 5 | - | **Castle gate** | lanterns beside the gate | moon and bats over the battlements; stone gargoyles; creeping fog at the threshold; iron-bound gate with skull knocker | |
| 1 | 3 cyan | tiles | 12 | lightning, key, lock, 3 trapdoor, 2 Frankenstein | **Tiled laboratory** | surgical lamp on a swing arm | tank with a floating figure in green liquid; Tesla coil with purple arcs; anatomical chart of a monster | |
| 2 | 5 green | verdigris copper | 10 | 5 teleport, 4 conveyor, 4 Frankenstein | **Alchemy laboratory** | candles in skull holders | tank with a floating figure in green liquid; radio valves and a radar screen; Bunsen burner under a boiling flask | |
| 3 | 12 grey | cobblestones | 9 | field, 2 mummy, key, lock, 2 ray gun | **Egyptian crypt** | oil braziers | danger high voltage sign; target dummies with scorch marks; canopic jars | |
| 4 | 10 light red | bricks | 8 | 5 lightning, Frankenstein | **Boiler room** | caged bulbs | tank with a floating figure in green liquid; Tesla coil with purple arcs; pipes with dripping water | |

## Lovecraft (15 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 5 green | verdigris copper | 14 | field, 4 conveyor | **Alchemy laboratory** | oil lamps and Bunsen flames | danger high voltage sign; crates stamped with skulls; bubbling alembics with creature silhouettes | |
| 1 | 8 orange | wood | 16 | 3 lightning, 3 field, key, lock, 3 teleport, 3 trapdoor, conveyor | **Library / study** | oil lanterns | Tesla coil with purple arcs; radio valves and a radar screen; schematics of a monster | |
| 2 | 6 blue | steel | 10 | teleport, 4 trapdoor, conveyor, 4 Frankenstein | **Power station** | flickering industrial lamps | tank with a floating figure in green liquid; radio valves and a radar screen; Tesla coil with purple arcs | |
| 3 | 7 yellow | brass | 14 | lightning, 4 field, teleport | **Clockwork room** | caged bulbs | Tesla coil with purple arcs; radio valves and a radar screen; giant gears turning | |
| 4 | 12 grey | cobblestones | 10 | 4 lightning, 2 ray gun, 5 teleport | **Castle gate** | wall torches | Tesla coil with purple arcs; radio valves and a radar screen; stone gargoyles | |
| 5 | 10 light red | bricks | 10 | 3 lightning, field, key, lock, teleport, 2 trapdoor, 3 conveyor, 2 Frankenstein | **Boiler room** | wall torches | tank with a floating figure in green liquid; Tesla coil with purple arcs; warning sign on a boiler | |
| 6 | 15 light grey | iron grating | 8 | 4 lightning | **Industrial catwalks** | swinging hanging lamp | Tesla coil with purple arcs; crane hook and chains; steam vents | |
| 7 | 10 light red | bricks | 11 | 2 lightning, 3 trapdoor, 4 Frankenstein | **Boiler room** | furnace glow | tank with a floating figure in green liquid; Tesla coil with purple arcs; furnace mouth with glowing coals | |
| 8 | 8 orange | wood | 6 | key, lock, 5 trapdoor, 4 conveyor, 4 Frankenstein | **Library / study** | green banker lamps | tank with a floating figure in green liquid; crates stamped with skulls; map of the castle pinned to the wall; gramophone | |
| 9 | 6 blue | steel | 9 | 4 lightning, mummy, ray gun, 3 teleport | **Egyptian crypt** | oil braziers | Tesla coil with purple arcs; radio valves and a radar screen; wall of hieroglyphs | |
| 10 | 6 blue | steel | 9 | 2 lightning, 2 field, key, lock, ray gun, 4 trapdoor | **Power station** | caged bulbs | Tesla coil with purple arcs; danger high voltage sign; Jacob's ladder spark gap | |
| 11 | 10 light red | bricks | 3 | 6 lightning, key, lock | **Boiler room** | caged bulbs | Tesla coil with purple arcs; pipes with dripping water; warning sign on a boiler; riveted boiler with pressure gauges; furnace mouth with glowing coals | |
| 12 | 14 light blue | marble | 10 | 5 ray gun, 2 teleport | **Mausoleum** | votive candles | radio valves and a radar screen; target dummies with scorch marks; dead flower wreath | |
| 13 | 4 purple | stone | 16 | field, conveyor, 4 Frankenstein | **Gothic hall** | moonlight through gothic windows | tank with a floating figure in green liquid; danger high voltage sign; gothic window with full moon and lightning | |
| 14 | 7 yellow | brass | 6 | 2 lightning, 3 field, ray gun, teleport, 2 trapdoor, 3 conveyor | **Clockwork room** | caged bulbs | Tesla coil with purple arcs; radio valves and a radar screen; clock face seen from behind; giant gears turning | |

## Parthenia (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 3 cyan | tiles | 4 | - | **Tiled laboratory** | surgical lamp on a swing arm | tank with a floating figure in green liquid; iron lung; specimen jars with creature silhouettes; brain in a jar wired to a meter | |
| 1 | 14 light blue | marble | 4 | 4 lightning, field, 5 trapdoor | **Mausoleum** | moonlight from a high window | Tesla coil with purple arcs; danger high voltage sign; marble statue of a weeping angel; funeral urns | |
| 2 | 6 blue | steel | 4 | 5 lightning, 5 trapdoor | **Power station** | flickering industrial lamps | Tesla coil with purple arcs; pit warning sign; danger high voltage sign; oscilloscope with a green trace | |
| 3 | 14 light blue | marble | 4 | 5 lightning, 4 trapdoor | **Mausoleum** | moonlight from a high window | Tesla coil with purple arcs; pit warning sign; sealed sarcophagus; stone columns | |
| 4 | 3 cyan | tiles | 6 | 4 lightning, ray gun | **Castle gate** | lanterns beside the gate | Tesla coil with purple arcs; target dummies with scorch marks; portcullis and night sky; moon and bats over the battlements | |
| 5 | 13 light green | mossy stone | 7 | 2 Frankenstein | **Flooded crypt** | pale moonlight from a grate | tank with a floating figure in green liquid; mouldy burial niches; roots breaking through the wall; low creeping fog | |
| 6 | 13 light green | mossy stone | 6 | 3 field, 3 mummy, key, lock | **Egyptian crypt** | wall torches | danger high voltage sign; canopic jars; upright sarcophagus; statue of Anubis | |
| 7 | 5 green | verdigris copper | 8 | 4 Frankenstein | **Alchemy laboratory** | oil lamps and Bunsen flames | tank with a floating figure in green liquid; Bunsen burner under a boiling flask; homunculus in a bell jar | |
| 8 | 5 green | verdigris copper | 7 | 6 field, key, lock | **Alchemy laboratory** | oil lamps and Bunsen flames | danger high voltage sign; shelf of potion bottles and skulls; Bunsen burner under a boiling flask; homunculus in a bell jar | |
| 9 | 12 grey | cobblestones | 8 | lightning, field, 3 mummy, key, 5 trapdoor, 3 conveyor, Frankenstein | **Egyptian crypt** | oil braziers | tank with a floating figure in green liquid; Tesla coil with purple arcs; upright sarcophagus | |
| 10 | 10 light red | bricks | 9 | lightning, 2 mummy, lock, trapdoor | **Egyptian crypt** | oil braziers | Tesla coil with purple arcs; pit warning sign; statue of Anubis | |
| 11 | 7 yellow | brass | 11 | 3 mummy, ray gun, teleport | **Egyptian crypt** | oil braziers | radio valves and a radar screen; target dummies with scorch marks; statue of Anubis | |
| 12 | 15 light grey | iron grating | 5 | ray gun | **Industrial catwalks** | swinging hanging lamp | target dummies with scorch marks; crane hook and chains; steam vents; hazard-striped barrier | |
| 13 | 7 yellow | brass | 6 | 4 lightning, 4 teleport, 4 trapdoor | **Clockwork room** | caged bulbs | Tesla coil with purple arcs; radio valves and a radar screen; clock face seen from behind; giant gears turning | |
| 14 | 10 light red | bricks | 10 | lightning, 4 field, key, 2 lock, ray gun, teleport, 4 conveyor | **Boiler room** | wall torches | Tesla coil with purple arcs; radio valves and a radar screen; coal heap and shovel | |
| 15 | 12 grey | cobblestones | 7 | key, ray gun, 5 Frankenstein | **Dungeon** | a single lantern on a hook | tank with a floating figure in green liquid; target dummies with scorch marks; barred cell with a skeleton; chains and shackles on the wall | |

## Rittenhouse (19 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 6 blue | steel | 10 | 4 lightning, 2 field, lock, 2 teleport | **Castle gate** | lanterns beside the gate | Tesla coil with purple arcs; radio valves and a radar screen; iron-bound gate with skull knocker | |
| 1 | 8 orange | wood | 11 | 5 lightning, field, key | **Library / study** | green banker lamps | Tesla coil with purple arcs; danger high voltage sign; schematics of a monster | |
| 2 | 6 blue | steel | 9 | 6 lightning, lock, 5 teleport | **Power station** | caged bulbs | Tesla coil with purple arcs; radio valves and a radar screen; marble switchboard with brass gauges | |
| 3 | 5 green | verdigris copper | 13 | 5 lightning, key, lock, teleport, 7 trapdoor | **Alchemy laboratory** | oil lamps and Bunsen flames | Tesla coil with purple arcs; radio valves and a radar screen; copper still with coiled tubes | |
| 4 | 14 light blue | marble | 8 | lightning, 5 trapdoor, conveyor, 5 Frankenstein | **Mausoleum** | candelabra | tank with a floating figure in green liquid; Tesla coil with purple arcs; sealed sarcophagus | |
| 5 | 10 light red | bricks | 9 | lightning, 2 field, trapdoor, conveyor, 3 Frankenstein | **Boiler room** | furnace glow | tank with a floating figure in green liquid; Tesla coil with purple arcs; riveted boiler with pressure gauges | |
| 6 | 6 blue | steel | 13 | 6 mummy, teleport, 7 conveyor | **Egyptian crypt** | oil braziers | radio valves and a radar screen; crates stamped with skulls; scattered gold and scarabs | |
| 7 | 14 light blue | marble | 15 | 6 lightning, teleport | **Mausoleum** | moonlight from a high window | Tesla coil with purple arcs; radio valves and a radar screen; sealed sarcophagus | |
| 8 | 10 light red | bricks | 17 | 3 lightning, key, 7 conveyor | **Boiler room** | wall torches | Tesla coil with purple arcs; crates stamped with skulls; steam valve venting | |
| 9 | 8 orange | wood | 5 | 4 lightning, 4 trapdoor | **Library / study** | green banker lamps | Tesla coil with purple arcs; pit warning sign; globe and telescope; human skull on the desk | |
| 10 | 7 yellow | brass | 5 | 4 lightning, 4 trapdoor | **Clockwork room** | caged bulbs | Tesla coil with purple arcs; pit warning sign; automaton figure on a stand; clock face seen from behind | |
| 11 | 5 green | verdigris copper | 14 | 4 field, ray gun, 3 teleport, 3 trapdoor | **Alchemy laboratory** | candles in skull holders | radio valves and a radar screen; danger high voltage sign; bubbling alembics with creature silhouettes | |
| 12 | 8 orange | wood | 10 | 4 mummy, teleport | **Egyptian crypt** | oil braziers | radio valves and a radar screen; scattered gold and scarabs; tana leaves brewing in a bowl | |
| 13 | 7 yellow | brass | 13 | ray gun, teleport, 8 trapdoor, conveyor | **Clockwork room** | caged bulbs | radio valves and a radar screen; target dummies with scorch marks; automaton figure on a stand | |
| 14 | 5 green | verdigris copper | 12 | lightning, 4 field, ray gun, 6 conveyor | **Alchemy laboratory** | candles in skull holders | Tesla coil with purple arcs; danger high voltage sign; dusty grimoire on a lectern | |
| 15 | 14 light blue | marble | 11 | 3 field, 4 teleport, 3 Frankenstein | **Mausoleum** | candelabra | tank with a floating figure in green liquid; radio valves and a radar screen; epitaph plaque | |
| 16 | 15 light grey | iron grating | 12 | 6 field, key, lock, 9 teleport, 3 trapdoor | **Industrial catwalks** | swinging hanging lamp | radio valves and a radar screen; danger high voltage sign; hazard-striped barrier | |
| 17 | 0 black | basalt | 4 | 8 lightning, 4 trapdoor | **Volcanic forge** | lava glow and braziers | Tesla coil with purple arcs; pit warning sign; iron maiden; skull-shaped bellows | |
| 18 | 12 grey | cobblestones | 10 | lightning, field, ray gun, teleport, 9 trapdoor, conveyor | **Dungeon** | wall torches | Tesla coil with purple arcs; radio valves and a radar screen; rack and torture tools | |

## Romania (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 7 yellow | brass | 2 | - | **Clockwork room** | gas lamps | steam valve wheel; automaton figure on a stand; clock face seen from behind; giant gears turning; pendulum of a tower clock | |
| 1 | 8 orange | wood | 14 | 3 lightning, teleport, 4 trapdoor, conveyor, 3 Frankenstein | **Castle gate** | lanterns beside the gate | tank with a floating figure in green liquid; Tesla coil with purple arcs; creeping fog at the threshold | |
| 2 | 5 green | verdigris copper | 10 | 3 lightning, 3 mummy, key, lock, teleport, 6 trapdoor | **Egyptian crypt** | wall torches | Tesla coil with purple arcs; radio valves and a radar screen; tana leaves brewing in a bowl | |
| 3 | 10 light red | bricks | 11 | 3 lightning, 3 field, trapdoor, conveyor | **Boiler room** | furnace glow | Tesla coil with purple arcs; danger high voltage sign; warning sign on a boiler | |
| 4 | 14 light blue | marble | 9 | 3 lightning, key, lock, ray gun, trapdoor, 3 conveyor | **Mausoleum** | votive candles | Tesla coil with purple arcs; target dummies with scorch marks; sealed sarcophagus | |
| 5 | 12 grey | cobblestones | 12 | 3 lightning, 3 field, 4 teleport | **Dungeon** | a single lantern on a hook | Tesla coil with purple arcs; radio valves and a radar screen; barred cell with a skeleton | |
| 6 | 6 blue | steel | 11 | 4 lightning, 2 field, conveyor | **Power station** | flickering industrial lamps | Tesla coil with purple arcs; danger high voltage sign; Jacob's ladder spark gap | |
| 7 | 7 yellow | brass | 8 | lightning, field, teleport, 4 conveyor, 4 Frankenstein | **Clockwork room** | caged bulbs | tank with a floating figure in green liquid; Tesla coil with purple arcs; giant gears turning | |
| 8 | 15 light grey | iron grating | 11 | lightning, field, ray gun, 3 Frankenstein | **Industrial catwalks** | swinging hanging lamp | tank with a floating figure in green liquid; Tesla coil with purple arcs; hazard-striped barrier | |
| 9 | 8 orange | wood | 11 | 2 lightning, teleport, trapdoor, 2 conveyor, 4 Frankenstein | **Library / study** | candelabra | tank with a floating figure in green liquid; Tesla coil with purple arcs; gramophone | |
| 10 | 10 light red | bricks | 8 | field, 3 mummy, ray gun, teleport, 2 trapdoor, conveyor, Frankenstein | **Egyptian crypt** | wall torches | tank with a floating figure in green liquid; radio valves and a radar screen; upright sarcophagus | |
| 11 | 10 light red | bricks | 8 | 4 lightning, field, 4 trapdoor, 4 conveyor | **Boiler room** | caged bulbs | Tesla coil with purple arcs; danger high voltage sign; coal heap and shovel | |
| 12 | 8 orange | wood | 14 | lightning, 5 field, 5 teleport, 4 conveyor | **Library / study** | green banker lamps | Tesla coil with purple arcs; radio valves and a radar screen; portrait of Dr. Creep | |
| 13 | 12 grey | cobblestones | 14 | 6 lightning, teleport, conveyor | **Dungeon** | a single lantern on a hook | Tesla coil with purple arcs; radio valves and a radar screen; rack and torture tools | |
| 14 | 6 blue | steel | 12 | 4 mummy, ray gun, 9 teleport, 4 conveyor | **Egyptian crypt** | oil braziers | radio valves and a radar screen; target dummies with scorch marks; statue of Anubis | |
| 15 | 5 green | verdigris copper | 13 | ray gun, 4 trapdoor | **Alchemy laboratory** | oil lamps and Bunsen flames | target dummies with scorch marks; pit warning sign; dusty grimoire on a lectern | |

## Sylvania (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 10 light red | bricks | 4 | - | **Boiler room** | wall torches | riveted boiler with pressure gauges; furnace mouth with glowing coals; coal heap and shovel; steam valve venting | |
| 1 | 5 green | verdigris copper | 8 | 2 lightning, key, lock, ray gun, 2 teleport | **Alchemy laboratory** | oil lamps and Bunsen flames | Tesla coil with purple arcs; radio valves and a radar screen; homunculus in a bell jar | |
| 2 | 14 light blue | marble | 11 | - | **Mausoleum** | candelabra | dead flower wreath; epitaph plaque; marble statue of a weeping angel | |
| 3 | 14 light blue | marble | 14 | - | **Mausoleum** | votive candles | marble statue of a weeping angel; funeral urns; sealed sarcophagus | |
| 4 | 14 light blue | marble | 17 | - | **Mausoleum** | votive candles | funeral urns; sealed sarcophagus; stone columns | |
| 5 | 14 light blue | marble | 13 | - | **Mausoleum** | votive candles | epitaph plaque; marble statue of a weeping angel; funeral urns | |
| 6 | 14 light blue | marble | 16 | - | **Mausoleum** | candelabra | stone columns; dead flower wreath; epitaph plaque | |
| 7 | 14 light blue | marble | 14 | - | **Mausoleum** | moonlight from a high window | stone columns; dead flower wreath; epitaph plaque | |
| 8 | 4 purple | stone | 11 | 4 lightning, field, key, 3 trapdoor, Frankenstein | **Gothic hall** | moonlight through gothic windows | tank with a floating figure in green liquid; Tesla coil with purple arcs; stuffed wolf head trophy | |
| 9 | 6 blue | steel | 12 | 3 trapdoor, 3 Frankenstein | **Power station** | flickering industrial lamps | tank with a floating figure in green liquid; pit warning sign; Jacob's ladder spark gap | |
| 10 | 3 cyan | tiles | 8 | lightning, field, 3 mummy, ray gun, conveyor | **Egyptian crypt** | oil braziers | Tesla coil with purple arcs; danger high voltage sign; upright sarcophagus | |
| 11 | 12 grey | cobblestones | 7 | Frankenstein | **Dungeon** | a single lantern on a hook | tank with a floating figure in green liquid; scratch marks counting days; straw and an empty bowl; barred cell with a skeleton | |
| 12 | 13 light green | mossy stone | 8 | 2 lightning, lock, 2 trapdoor, 2 conveyor | **Flooded crypt** | candles on the niches | Tesla coil with purple arcs; crates stamped with skulls; roots breaking through the wall | |
| 13 | 14 light blue | marble | 7 | 4 mummy, 4 trapdoor, 5 conveyor | **Egyptian crypt** | wall torches | crates stamped with skulls; pit warning sign; upright sarcophagus; statue of Anubis | |
| 14 | 4 purple | stone | 11 | lightning, field, mummy, key, lock, 2 Frankenstein | **Egyptian crypt** | oil braziers | tank with a floating figure in green liquid; Tesla coil with purple arcs; statue of Anubis | |
| 15 | 7 yellow | brass | 9 | lightning, 2 mummy, ray gun, teleport | **Castle gate** | wall torches | Tesla coil with purple arcs; radio valves and a radar screen; portcullis and night sky | |

## Tannenbaum (10 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 12 grey | cobblestones | 7 | 7 key | **Dungeon** | a single lantern on a hook | barred cell with a skeleton; chains and shackles on the wall; rack and torture tools; rats near a drain | |
| 1 | 3 cyan | tiles | 9 | 5 lightning, ray gun, conveyor | **Tiled laboratory** | surgical lamp on a swing arm | Tesla coil with purple arcs; target dummies with scorch marks; brain in a jar wired to a meter | |
| 2 | 15 light grey | iron grating | 9 | 6 mummy, 2 lock, 6 trapdoor | **Egyptian crypt** | oil braziers | pit warning sign; wall of hieroglyphs; canopic jars | |
| 3 | 4 purple | stone | 11 | 9 teleport, 9 trapdoor | **Gothic hall** | iron candelabra | radio valves and a radar screen; pit warning sign; cobwebbed pipe organ | |
| 4 | 6 blue | steel | 10 | 6 field, 2 lock, 7 teleport, trapdoor | **Power station** | flickering industrial lamps | radio valves and a radar screen; danger high voltage sign; thick cables and porcelain insulators | |
| 5 | 7 yellow | brass | 8 | 2 lightning, 3 lock, 4 teleport, 3 trapdoor, 3 Frankenstein | **Clockwork room** | gas lamps | tank with a floating figure in green liquid; Tesla coil with purple arcs; steam valve wheel | |
| 6 | 10 light red | bricks | 6 | 4 lightning, ray gun, trapdoor, 4 conveyor | **Boiler room** | wall torches | Tesla coil with purple arcs; target dummies with scorch marks; furnace mouth with glowing coals; coal heap and shovel | |
| 7 | 13 light green | mossy stone | 10 | lightning, ray gun, trapdoor, 3 conveyor, 3 Frankenstein | **Flooded crypt** | candles on the niches | tank with a floating figure in green liquid; Tesla coil with purple arcs; mouldy burial niches | |
| 8 | 14 light blue | marble | 11 | lightning, 4 trapdoor, conveyor, 4 Frankenstein | **Mausoleum** | moonlight from a high window | tank with a floating figure in green liquid; Tesla coil with purple arcs; marble statue of a weeping angel | |
| 9 | 5 green | verdigris copper | 11 | 6 lightning, 3 teleport, 4 trapdoor, 2 conveyor | **Castle gate** | lanterns beside the gate | Tesla coil with purple arcs; radio valves and a radar screen; portcullis and night sky | |

## Teasdale (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Backdrop elements (3-5) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 12 grey | cobblestones | 3 | lock | **Castle gate** | lanterns beside the gate | portcullis and night sky; moon and bats over the battlements; stone gargoyles; creeping fog at the threshold; iron-bound gate with skull knocker | |
| 1 | 10 light red | bricks | 9 | 5 mummy, Frankenstein | **Egyptian crypt** | oil braziers | tank with a floating figure in green liquid; statue of Anubis; scattered gold and scarabs | |
| 2 | 13 light green | mossy stone | 12 | 5 field, 4 trapdoor | **Flooded crypt** | candles on the niches | danger high voltage sign; pit warning sign; mouldy burial niches | |
| 3 | 3 cyan | tiles | 10 | lock, 4 trapdoor, 3 conveyor, 6 Frankenstein | **Tiled laboratory** | surgical lamp on a swing arm | tank with a floating figure in green liquid; crates stamped with skulls; anatomical chart of a monster | |
| 4 | 4 purple | stone | 11 | 3 lightning, 3 field, 6 teleport, 5 trapdoor, conveyor | **Gothic hall** | iron candelabra | Tesla coil with purple arcs; radio valves and a radar screen; stuffed wolf head trophy | |
| 5 | 10 light red | bricks | 10 | 8 lightning | **Boiler room** | caged bulbs | Tesla coil with purple arcs; pipes with dripping water; warning sign on a boiler | |
| 6 | 14 light blue | marble | 14 | 4 lightning, 2 field, 6 trapdoor | **Mausoleum** | votive candles | Tesla coil with purple arcs; danger high voltage sign; dead flower wreath | |
| 7 | 5 green | verdigris copper | 14 | 2 lightning, 3 trapdoor, conveyor, 3 Frankenstein | **Alchemy laboratory** | candles in skull holders | tank with a floating figure in green liquid; Tesla coil with purple arcs; shelf of potion bottles and skulls | |
| 8 | 15 light grey | iron grating | 5 | 2 lightning, 3 mummy, ray gun, 5 trapdoor | **Egyptian crypt** | oil braziers | Tesla coil with purple arcs; target dummies with scorch marks; statue of Anubis; scattered gold and scarabs | |
| 9 | 6 blue | steel | 12 | 6 field, 2 trapdoor | **Power station** | flickering industrial lamps | danger high voltage sign; pit warning sign; oscilloscope with a green trace | |
| 10 | 7 yellow | brass | 6 | 3 lightning, 3 teleport, 3 Frankenstein | **Clockwork room** | gas lamps | tank with a floating figure in green liquid; Tesla coil with purple arcs; automaton figure on a stand; clock face seen from behind | |
| 11 | 5 green | verdigris copper | 16 | 6 field, 6 teleport | **Alchemy laboratory** | candles in skull holders | radio valves and a radar screen; danger high voltage sign; shelf of potion bottles and skulls | |
| 12 | 8 orange | wood | 7 | 2 lightning, 4 mummy, 4 teleport, 2 conveyor | **Egyptian crypt** | wall torches | Tesla coil with purple arcs; radio valves and a radar screen; scattered gold and scarabs; tana leaves brewing in a bowl | |
| 13 | 10 light red | bricks | 9 | 5 lightning, key, teleport | **Boiler room** | furnace glow | Tesla coil with purple arcs; radio valves and a radar screen; riveted boiler with pressure gauges | |
| 14 | 13 light green | mossy stone | 13 | 5 lightning, key, ray gun | **Flooded crypt** | pale moonlight from a grate | Tesla coil with purple arcs; target dummies with scorch marks; frog or slime on the stones | |
| 15 | 8 orange | wood | 11 | 3 lightning, 5 teleport, 5 trapdoor, conveyor, 3 Frankenstein | **Library / study** | candelabra | tank with a floating figure in green liquid; Tesla coil with purple arcs; portrait of Dr. Creep | |

## Element catalogue (usage count)

Every element is meant as a painted backdrop detail in the 1940s-1950s horror style (Universal
monster films, mad-scientist laboratories), lit by the room light; the animated ones follow the
"Minimal animated details" item in TODO-GRAFICA.md and never interact with the game.

- **Volcanic forge**: anvil with half-forged shackles (1), crucible pouring molten metal (0), hanging chains and hooks (1), iron maiden (2), skull-shaped bellows (1), cracked wall with glowing lava veins (1); lighting: lava glow and braziers, iron braziers.
- **Tiled laboratory**: specimen jars with creature silhouettes (4), tank with a floating figure in green liquid (67), operating table with leather straps (2), brain in a jar wired to a meter (4), iron lung (4), glass cabinet of surgical tools (1), anatomical chart of a monster (3); lighting: caged green lab lamps, surgical lamp on a swing arm.
- **Gothic hall**: gothic window with full moon and lightning (2), portrait whose eyes follow you (3), suit of armour holding an axe (4), torn tapestry with a bat crest (2), stuffed wolf head trophy (3), cobwebbed pipe organ (5), grandfather clock stopped at midnight (2); lighting: wall torches, iron candelabra, moonlight through gothic windows.
- **Alchemy laboratory**: bubbling alembics with creature silhouettes (4), copper still with coiled tubes (2), shelf of potion bottles and skulls (5), Bunsen burner under a boiling flask (4), homunculus in a bell jar (8), dusty grimoire on a lectern (7); lighting: oil lamps and Bunsen flames, candles in skull holders.
- **Power station**: Tesla coil with purple arcs (127), marble switchboard with brass gauges (6), Jacob's ladder spark gap (4), thick cables and porcelain insulators (3), danger high voltage sign (49), oscilloscope with a green trace (5); lighting: caged bulbs, flickering industrial lamps.
- **Clockwork room**: giant gears turning (6), pendulum of a tower clock (2), steam pipes with pressure gauges (2), steam valve wheel (4), automaton figure on a stand (7), clock face seen from behind (8); lighting: gas lamps, caged bulbs.
- **Library / study**: bookshelves with old tomes (2), map of the castle pinned to the wall (1), schematics of a monster (2), globe and telescope (5), gramophone (3), portrait of Dr. Creep (3), human skull on the desk (4); lighting: oil lanterns, green banker lamps, candelabra.
- **Boiler room**: riveted boiler with pressure gauges (7), furnace mouth with glowing coals (7), coal heap and shovel (6), steam valve venting (4), pipes with dripping water (7), warning sign on a boiler (8); lighting: furnace glow, caged bulbs, wall torches.
- **Dungeon**: barred cell with a skeleton (9), chains and shackles on the wall (4), rack and torture tools (3), rats near a drain (2), scratch marks counting days (6), straw and an empty bowl (5); lighting: wall torches, a single lantern on a hook.
- **Flooded crypt**: dripping cracks and puddles (2), mouldy burial niches (5), roots breaking through the wall (5), low creeping fog (3), half-sunken coffin (1), frog or slime on the stones (1); lighting: wall torches, candles on the niches, pale moonlight from a grate.
- **Mausoleum**: marble statue of a weeping angel (9), funeral urns (6), sealed sarcophagus (8), stone columns (5), dead flower wreath (6), epitaph plaque (6); lighting: candelabra, votive candles, moonlight from a high window.
- **Industrial catwalks**: large ventilation fan (2), crane hook and chains (3), steam vents (3), hazard-striped barrier (3), gauges on a pipe manifold (0), fuse boxes (1); lighting: caged bulbs, swinging hanging lamp.
- **Egyptian crypt**: wall of hieroglyphs (4), canopic jars (6), upright sarcophagus (9), statue of Anubis (12), scattered gold and scarabs (7), tana leaves brewing in a bowl (5); lighting: wall torches, oil braziers.
- **Castle gate**: portcullis and night sky (7), stone gargoyles (4), iron-bound gate with skull knocker (6), moon and bats over the battlements (5), creeping fog at the threshold (7); lighting: wall torches, lanterns beside the gate.
- **Accents from the game objects**: tank with a floating figure in green liquid (with frankenstein), Tesla coil with purple arcs (with lightning), radio valves and a radar screen (with teleport), danger high voltage sign (with forcefield), target dummies with scorch marks (with raygun), crates stamped with skulls (with conveyor), pit warning sign (with trapdoor).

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
