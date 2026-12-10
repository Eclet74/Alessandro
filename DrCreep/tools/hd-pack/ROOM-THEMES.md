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
...) and 3 to 5 candidate backdrop elements: 5 when the room has few walkways (more free wall),
3 when it is crowded; elements tied to the game objects come first, the others rotate through
the theme pool so rooms with the same theme differ.

Placement rules (user, 10/12/2026): the elements sit mainly in niches cut into the wall. The
candidates are a menu, not a must: a room shows only those that fit in the free wall between
walkways, ladders, poles, doors and game objects, never overlapping or hiding them. Only some
elements are animated (e.g. torches); most stay static, and many animated ones are occasional
rather than continuous. Tags in the room tables: [L] continuous loop, [O] occasional event.

The object-driven themes below can be used instead where the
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

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 3 cyan | tiles | 1 | - | **Tiled laboratory** | caged green lab lamps [O] | iron lung; specimen jars with creature silhouettes [L]; brain in a jar wired to a meter [O]; anatomical chart of a monster; operating table with leather straps | |
| 1 | 4 purple | stone | 3 | - | **Gothic hall** | iron candelabra [L] | torn tapestry with a bat crest [O]; grandfather clock stopped at midnight [O]; suit of armour holding an axe; cobwebbed pipe organ; portrait whose eyes follow you [O] | |
| 2 | 5 green | verdigris copper | 3 | - | **Alchemy laboratory** | candles in skull holders [L] | shelf of potion bottles and skulls; Bunsen burner under a boiling flask [L]; homunculus in a bell jar [O]; dusty grimoire on a lectern [O]; bubbling alembics with creature silhouettes [L] | |
| 3 | 10 light red | bricks | 2 | 4 lightning | **Boiler room** | caged bulbs [O] | Tesla coil with purple arcs [O]; pipes with dripping water [O]; warning sign on a boiler; riveted boiler with pressure gauges [O]; furnace mouth with glowing coals [L] | |
| 4 | 7 yellow | brass | 1 | field | **Clockwork room** | caged bulbs [O] | danger high voltage sign; steam valve wheel; automaton figure on a stand [O]; clock face seen from behind [O]; giant gears turning [L] | |
| 5 | 8 orange | wood | 2 | mummy | **Egyptian crypt** | wall torches [L] | statue of Anubis; scattered gold and scarabs [O]; tana leaves brewing in a bowl [L]; wall of hieroglyphs; canopic jars | |
| 6 | 6 blue | steel | 1 | key, lock | **Power station** | flickering industrial lamps [O] | thick cables and porcelain insulators; danger high voltage sign; oscilloscope with a green trace [L]; Tesla coil with purple arcs [O]; marble switchboard with brass gauges [O] | |
| 7 | 12 grey | cobblestones | 1 | ray gun | **Dungeon** | wall torches [L] | target dummies with scorch marks; rats near a drain [O]; scratch marks counting days; straw and an empty bowl; barred cell with a skeleton | |
| 8 | 13 light green | mossy stone | 5 | teleport | **Flooded crypt** | pale moonlight from a grate | radio valves and a radar screen [L]; dripping cracks and puddles [O]; mouldy burial niches; roots breaking through the wall | |
| 9 | 14 light blue | marble | 2 | trapdoor | **Mausoleum** | votive candles [L] | pit warning sign; marble statue of a weeping angel; funeral urns; sealed sarcophagus; stone columns | |
| 10 | 15 light grey | iron grating | 2 | conveyor | **Industrial catwalks** | swinging hanging lamp [L] | crates stamped with skulls; fuse boxes [O]; large ventilation fan [L]; crane hook and chains [O]; steam vents [O] | |
| 11 | 3 cyan | tiles | 5 | Frankenstein | **Tiled laboratory** | caged green lab lamps [O] | tank with a floating figure in green liquid [L]; iron lung; specimen jars with creature silhouettes [L]; brain in a jar wired to a meter [O] | |
| 12 | 4 purple | stone | 1 | - | **Castle gate** | lanterns beside the gate [L] | moon and bats over the battlements [O]; stone gargoyles; creeping fog at the threshold [L]; iron-bound gate with skull knocker; portcullis and night sky [O] | |

## Alternation (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 8 orange | wood | 7 | 4 lock, teleport | **Library / study** | green banker lamps | radio valves and a radar screen [L]; gramophone [O]; bookshelves with old tomes; globe and telescope | |
| 1 | 3 cyan | tiles | 10 | 5 field, lock | **Tiled laboratory** | caged green lab lamps [O] | danger high voltage sign; operating table with leather straps; glass cabinet of surgical tools | |
| 2 | 0 black | basalt | 7 | lightning, 6 conveyor | **Volcanic forge** | lava glow and braziers [L] | Tesla coil with purple arcs [O]; crates stamped with skulls; hanging chains and hooks [O]; iron maiden | |
| 3 | 12 grey | cobblestones | 14 | 4 lightning, 2 field, lock, 6 trapdoor | **Dungeon** | a single lantern on a hook [L] | Tesla coil with purple arcs [O]; danger high voltage sign; scratch marks counting days | |
| 4 | 6 blue | steel | 8 | 3 mummy, key, 3 trapdoor, 3 conveyor | **Egyptian crypt** | oil braziers [L] | crates stamped with skulls; pit warning sign; statue of Anubis | |
| 5 | 0 black | basalt | 13 | 12 trapdoor | **Volcanic forge** | lava glow and braziers [L] | pit warning sign; cracked wall with glowing lava veins [L]; anvil with half-forged shackles | |
| 6 | 4 purple | stone | 13 | lightning, lock, ray gun, 8 trapdoor, conveyor, 4 Frankenstein | **Gothic hall** | moonlight through gothic windows | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; cobwebbed pipe organ | |
| 7 | 4 purple | stone | 20 | 4 lightning, key, trapdoor | **Gothic hall** | moonlight through gothic windows | Tesla coil with purple arcs [O]; pit warning sign; suit of armour holding an axe | |
| 8 | 7 yellow | brass | 7 | 4 lightning, field, key, ray gun | **Clockwork room** | caged bulbs [O] | Tesla coil with purple arcs [O]; danger high voltage sign; automaton figure on a stand [O]; clock face seen from behind [O] | |
| 9 | 15 light grey | iron grating | 8 | lightning, 4 field, key, 9 trapdoor | **Industrial catwalks** | caged bulbs [O] | Tesla coil with purple arcs [O]; danger high voltage sign; large ventilation fan [L] | |
| 10 | 5 green | verdigris copper | 8 | 4 lightning, field, conveyor | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | Tesla coil with purple arcs [O]; danger high voltage sign; homunculus in a bell jar [O] | |
| 11 | 5 green | verdigris copper | 12 | 6 lightning | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | Tesla coil with purple arcs [O]; homunculus in a bell jar [O]; dusty grimoire on a lectern [O] | |
| 12 | 6 blue | steel | 9 | lightning, key, 2 trapdoor, 3 conveyor, 3 Frankenstein | **Power station** | flickering industrial lamps [O] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; danger high voltage sign | |
| 13 | 14 light blue | marble | 9 | 3 lightning, 2 mummy, ray gun | **Castle gate** | wall torches [L] | Tesla coil with purple arcs [O]; target dummies with scorch marks; creeping fog at the threshold [L] | |
| 14 | 3 cyan | tiles | 6 | field, key, ray gun, 4 trapdoor, Frankenstein | **Tiled laboratory** | surgical lamp on a swing arm | tank with a floating figure in green liquid [L]; danger high voltage sign; iron lung; specimen jars with creature silhouettes [L] | |
| 15 | 13 light green | mossy stone | 11 | key, 2 ray gun, 13 trapdoor | **Flooded crypt** | candles on the niches [L] | target dummies with scorch marks; pit warning sign; low creeping fog [L] | |

## Baskerville (18 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 8 orange | wood | 12 | 4 lightning, field, key, lock, ray gun, 4 trapdoor | **Library / study** | oil lanterns [L] | Tesla coil with purple arcs [O]; danger high voltage sign; human skull on the desk | |
| 1 | 8 orange | wood | 7 | 3 mummy, lock, ray gun, 3 teleport | **Castle gate** | wall torches [L] | radio valves and a radar screen [L]; target dummies with scorch marks; iron-bound gate with skull knocker; portcullis and night sky [O] | |
| 2 | 7 yellow | brass | 21 | 3 ray gun | **Clockwork room** | gas lamps [L] | target dummies with scorch marks; automaton figure on a stand [O]; clock face seen from behind [O] | |
| 3 | 10 light red | bricks | 8 | 2 lightning, 4 field, trapdoor, 5 conveyor | **Boiler room** | wall torches [L] | Tesla coil with purple arcs [O]; danger high voltage sign; coal heap and shovel | |
| 4 | 5 green | verdigris copper | 18 | teleport, 5 trapdoor, conveyor, 5 Frankenstein | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; dusty grimoire on a lectern [O] | |
| 5 | 10 light red | bricks | 7 | 5 trapdoor, Frankenstein | **Boiler room** | furnace glow [L] | tank with a floating figure in green liquid [L]; pit warning sign; steam valve venting [O]; pipes with dripping water [O] | |
| 6 | 14 light blue | marble | 7 | 2 trapdoor, Frankenstein | **Mausoleum** | candelabra [L] | tank with a floating figure in green liquid [L]; pit warning sign; epitaph plaque; marble statue of a weeping angel | |
| 7 | 12 grey | cobblestones | 7 | lightning, 3 teleport, 6 trapdoor, 3 conveyor, 3 Frankenstein | **Dungeon** | a single lantern on a hook [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; straw and an empty bowl; barred cell with a skeleton | |
| 8 | 13 light green | mossy stone | 15 | 4 lightning, key, 3 trapdoor, 3 conveyor | **Flooded crypt** | wall torches [L] | Tesla coil with purple arcs [O]; crates stamped with skulls; roots breaking through the wall | |
| 9 | 14 light blue | marble | 12 | lightning, field, key, 2 lock, ray gun, teleport, conveyor, 3 Frankenstein | **Mausoleum** | votive candles [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; dead flower wreath | |
| 10 | 12 grey | cobblestones | 12 | 4 lightning, 3 teleport, 2 Frankenstein | **Dungeon** | wall torches [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; scratch marks counting days | |
| 11 | 4 purple | stone | 8 | 6 lightning | **Gothic hall** | iron candelabra [L] | Tesla coil with purple arcs [O]; suit of armour holding an axe; cobwebbed pipe organ | |
| 12 | 6 blue | steel | 13 | lightning, key, lock, ray gun, 4 trapdoor, conveyor, 4 Frankenstein | **Power station** | caged bulbs [O] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; danger high voltage sign | |
| 13 | 6 blue | steel | 10 | ray gun, 3 teleport, 5 trapdoor, 4 Frankenstein | **Power station** | flickering industrial lamps [O] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; danger high voltage sign | |
| 14 | 8 orange | wood | 10 | 3 lightning, 2 teleport, 3 Frankenstein | **Library / study** | oil lanterns [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; portrait of Dr. Creep [O] | |
| 15 | 4 purple | stone | 6 | 6 field, 9 trapdoor | **Gothic hall** | wall torches [L] | danger high voltage sign; pit warning sign; portrait whose eyes follow you [O]; stuffed wolf head trophy | |
| 16 | 6 blue | steel | 17 | 2 lightning, 2 field, 2 trapdoor, 2 Frankenstein | **Power station** | caged bulbs [O] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; marble switchboard with brass gauges [O] | |
| 17 | 7 yellow | brass | 7 | 2 lightning, 4 mummy, trapdoor, 4 conveyor | **Egyptian crypt** | oil braziers [L] | Tesla coil with purple arcs [O]; crates stamped with skulls; canopic jars; upright sarcophagus [O] | |

## Callanwolde (24 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 14 light blue | marble | 11 | 4 lightning, key | **Mausoleum** | moonlight from a high window [O] | Tesla coil with purple arcs [O]; marble statue of a weeping angel; funeral urns | |
| 1 | 3 cyan | tiles | 7 | 5 lightning, teleport, 5 trapdoor | **Castle gate** | lanterns beside the gate [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; creeping fog at the threshold [L]; iron-bound gate with skull knocker | |
| 2 | 10 light red | bricks | 15 | 3 field, key, 3 trapdoor | **Boiler room** | caged bulbs [O] | danger high voltage sign; pit warning sign; riveted boiler with pressure gauges [O] | |
| 3 | 7 yellow | brass | 11 | field, 3 mummy, 12 trapdoor | **Egyptian crypt** | oil braziers [L] | danger high voltage sign; pit warning sign; wall of hieroglyphs | |
| 4 | 12 grey | cobblestones | 12 | 2 lightning, lock, trapdoor, 3 conveyor | **Dungeon** | a single lantern on a hook [L] | Tesla coil with purple arcs [O]; crates stamped with skulls; straw and an empty bowl | |
| 5 | 12 grey | cobblestones | 13 | 5 lightning, conveyor | **Dungeon** | wall torches [L] | Tesla coil with purple arcs [O]; crates stamped with skulls; chains and shackles on the wall | |
| 6 | 7 yellow | brass | 15 | 6 conveyor, 5 Frankenstein | **Clockwork room** | gas lamps [L] | tank with a floating figure in green liquid [L]; crates stamped with skulls; pendulum of a tower clock [L] | |
| 7 | 10 light red | bricks | 15 | 6 lightning, key, teleport, 5 trapdoor | **Boiler room** | furnace glow [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; warning sign on a boiler | |
| 8 | 13 light green | mossy stone | 10 | ray gun, teleport, 7 trapdoor | **Flooded crypt** | candles on the niches [L] | radio valves and a radar screen [L]; target dummies with scorch marks; half-sunken coffin | |
| 9 | 5 green | verdigris copper | 6 | 5 field | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | danger high voltage sign; homunculus in a bell jar [O]; dusty grimoire on a lectern [O]; bubbling alembics with creature silhouettes [L] | |
| 10 | 6 blue | steel | 8 | 3 field, lock, 4 teleport, 3 conveyor, 3 Frankenstein | **Power station** | flickering industrial lamps [O] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; oscilloscope with a green trace [L] | |
| 11 | 10 light red | bricks | 11 | 3 lightning, 3 field, key, teleport | **Boiler room** | furnace glow [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; steam valve venting [O] | |
| 12 | 6 blue | steel | 10 | 3 lightning, lock, 3 Frankenstein | **Power station** | flickering industrial lamps [O] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; thick cables and porcelain insulators | |
| 13 | 5 green | verdigris copper | 8 | 2 field, 2 mummy, 10 trapdoor | **Egyptian crypt** | wall torches [L] | danger high voltage sign; pit warning sign; statue of Anubis | |
| 14 | 13 light green | mossy stone | 7 | lightning, 5 field, teleport, 4 trapdoor, conveyor | **Flooded crypt** | pale moonlight from a grate | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; dripping cracks and puddles [O]; mouldy burial niches | |
| 15 | 13 light green | mossy stone | 6 | lightning, 5 Frankenstein | **Flooded crypt** | pale moonlight from a grate | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; roots breaking through the wall; low creeping fog [L] | |
| 16 | 13 light green | mossy stone | 10 | 2 lightning, 2 mummy, 2 ray gun | **Egyptian crypt** | oil braziers [L] | Tesla coil with purple arcs [O]; target dummies with scorch marks; upright sarcophagus [O] | |
| 17 | 4 purple | stone | 9 | 2 lightning, lock, 2 ray gun | **Gothic hall** | wall torches [L] | Tesla coil with purple arcs [O]; target dummies with scorch marks; cobwebbed pipe organ | |
| 18 | 4 purple | stone | 19 | 2 field, lock, 2 ray gun | **Gothic hall** | wall torches [L] | danger high voltage sign; target dummies with scorch marks; portrait whose eyes follow you [O] | |
| 19 | 10 light red | bricks | 10 | 3 lightning, key, 6 trapdoor, 3 Frankenstein | **Boiler room** | furnace glow [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; furnace mouth with glowing coals [L] | |
| 20 | 7 yellow | brass | 8 | 6 lightning, trapdoor | **Clockwork room** | caged bulbs [O] | Tesla coil with purple arcs [O]; pit warning sign; steam pipes with pressure gauges [O] | |
| 21 | 12 grey | cobblestones | 7 | 8 lightning, field | **Dungeon** | wall torches [L] | Tesla coil with purple arcs [O]; danger high voltage sign; barred cell with a skeleton; chains and shackles on the wall | |
| 22 | 12 grey | cobblestones | 8 | 5 lightning, field | **Dungeon** | wall torches [L] | Tesla coil with purple arcs [O]; danger high voltage sign; scratch marks counting days | |
| 23 | 7 yellow | brass | 11 | 6 field, teleport, trapdoor | **Clockwork room** | gas lamps [L] | radio valves and a radar screen [L]; danger high voltage sign; steam pipes with pressure gauges [O] | |

## Carpathia (18 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 4 purple | stone | 6 | 5 lock | **Gothic hall** | moonlight through gothic windows | gothic window with full moon and lightning [O]; torn tapestry with a bat crest [O]; grandfather clock stopped at midnight [O]; suit of armour holding an axe | |
| 1 | 8 orange | wood | 5 | 3 lightning, 3 mummy, 9 trapdoor | **Egyptian crypt** | oil braziers [L] | Tesla coil with purple arcs [O]; pit warning sign; scattered gold and scarabs [O]; tana leaves brewing in a bowl [L] | |
| 2 | 6 blue | steel | 12 | 3 lightning, field, ray gun, 7 teleport, 4 trapdoor | **Power station** | flickering industrial lamps [O] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; danger high voltage sign | |
| 3 | 10 light red | bricks | 9 | 2 lightning, 2 teleport, 4 trapdoor, 2 conveyor, 4 Frankenstein | **Boiler room** | caged bulbs [O] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; pipes with dripping water [O] | |
| 4 | 6 blue | steel | 18 | lightning, 2 field, ray gun, teleport | **Power station** | caged bulbs [O] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; marble switchboard with brass gauges [O] | |
| 5 | 8 orange | wood | 8 | 6 field | **Library / study** | oil lanterns [L] | danger high voltage sign; globe and telescope; human skull on the desk | |
| 6 | 4 purple | stone | 13 | 5 field, lock | **Castle gate** | lanterns beside the gate [L] | danger high voltage sign; portcullis and night sky [O]; moon and bats over the battlements [O] | |
| 7 | 5 green | verdigris copper | 13 | lightning, key, 2 ray gun, teleport, conveyor | **Alchemy laboratory** | candles in skull holders [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; copper still with coiled tubes [O] | |
| 8 | 10 light red | bricks | 9 | 3 lightning, 3 field, key, teleport, 2 trapdoor, 2 conveyor | **Boiler room** | wall torches [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; coal heap and shovel | |
| 9 | 14 light blue | marble | 8 | 4 lightning, 2 field, key, 2 teleport, 4 trapdoor | **Mausoleum** | moonlight from a high window [O] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; sealed sarcophagus | |
| 10 | 10 light red | bricks | 12 | 2 lightning, 2 mummy, key, teleport, 4 trapdoor, 2 conveyor, 2 Frankenstein | **Egyptian crypt** | wall torches [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; upright sarcophagus [O] | |
| 11 | 5 green | verdigris copper | 8 | 2 lightning, 2 field, key, teleport, 3 trapdoor, 2 conveyor, Frankenstein | **Alchemy laboratory** | candles in skull holders [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; shelf of potion bottles and skulls | |
| 12 | 12 grey | cobblestones | 10 | 4 lightning, field, key, 4 trapdoor | **Dungeon** | wall torches [L] | Tesla coil with purple arcs [O]; danger high voltage sign; barred cell with a skeleton | |
| 13 | 8 orange | wood | 9 | lightning, 4 trapdoor, 2 conveyor, 3 Frankenstein | **Library / study** | green banker lamps | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; bookshelves with old tomes | |
| 14 | 6 blue | steel | 7 | 4 lightning, ray gun, 7 trapdoor | **Power station** | flickering industrial lamps [O] | Tesla coil with purple arcs [O]; target dummies with scorch marks; marble switchboard with brass gauges [O]; Jacob's ladder spark gap [L] | |
| 15 | 10 light red | bricks | 12 | trapdoor, 2 conveyor, 6 Frankenstein | **Boiler room** | caged bulbs [O] | tank with a floating figure in green liquid [L]; crates stamped with skulls; furnace mouth with glowing coals [L] | |
| 16 | 6 blue | steel | 9 | 6 mummy, 2 teleport, trapdoor | **Egyptian crypt** | oil braziers [L] | radio valves and a radar screen [L]; pit warning sign; statue of Anubis | |
| 17 | 8 orange | wood | 12 | 4 lightning, ray gun, teleport, 4 trapdoor | **Library / study** | candelabra [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; human skull on the desk | |

## Doublecross (15 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 14 light blue | marble | 10 | key, lock, 4 teleport, 4 trapdoor, 4 conveyor, 4 Frankenstein | **Castle gate** | wall torches [L] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; creeping fog at the threshold [L] | |
| 1 | 8 orange | wood | 14 | 2 field, teleport, 5 trapdoor, 4 Frankenstein | **Library / study** | oil lanterns [L] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; globe and telescope | |
| 2 | 12 grey | cobblestones | 10 | 2 lightning, 2 field, ray gun, teleport, conveyor, Frankenstein | **Dungeon** | a single lantern on a hook [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; barred cell with a skeleton | |
| 3 | 10 light red | bricks | 9 | lightning, 5 field, 2 teleport, 4 trapdoor | **Boiler room** | caged bulbs [O] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; pipes with dripping water [O] | |
| 4 | 6 blue | steel | 10 | lightning, 3 field, ray gun, 2 trapdoor, 4 conveyor, Frankenstein | **Power station** | flickering industrial lamps [O] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; oscilloscope with a green trace [L] | |
| 5 | 10 light red | bricks | 7 | 4 lightning, ray gun, Frankenstein | **Boiler room** | furnace glow [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; warning sign on a boiler; riveted boiler with pressure gauges [O] | |
| 6 | 5 green | verdigris copper | 9 | lightning, 5 field, 3 teleport, 8 trapdoor | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; dusty grimoire on a lectern [O] | |
| 7 | 7 yellow | brass | 17 | lightning, 2 field, key, lock, 3 ray gun, teleport, 2 trapdoor, conveyor | **Clockwork room** | gas lamps [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; steam valve wheel | |
| 8 | 14 light blue | marble | 10 | 4 lightning, ray gun, 3 trapdoor | **Mausoleum** | moonlight from a high window [O] | Tesla coil with purple arcs [O]; target dummies with scorch marks; marble statue of a weeping angel | |
| 9 | 5 green | verdigris copper | 25 | 4 field, Frankenstein | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | tank with a floating figure in green liquid [L]; danger high voltage sign; homunculus in a bell jar [O] | |
| 10 | 8 orange | wood | 7 | 4 mummy, teleport, 4 conveyor, Frankenstein | **Egyptian crypt** | wall torches [L] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; canopic jars; upright sarcophagus [O] | |
| 11 | 6 blue | steel | 13 | 2 lightning, teleport, 4 trapdoor, 2 conveyor, 4 Frankenstein | **Power station** | flickering industrial lamps [O] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; marble switchboard with brass gauges [O] | |
| 12 | 10 light red | bricks | 11 | 3 field, 3 ray gun, 4 teleport, 3 trapdoor | **Boiler room** | wall torches [L] | radio valves and a radar screen [L]; danger high voltage sign; warning sign on a boiler | |
| 13 | 8 orange | wood | 17 | 2 field, 2 teleport, 4 trapdoor, Frankenstein | **Library / study** | candelabra [L] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; globe and telescope | |
| 14 | 12 grey | cobblestones | 7 | 3 field, 3 teleport, 7 trapdoor, 3 Frankenstein | **Dungeon** | wall torches [L] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; scratch marks counting days; straw and an empty bowl | |

## Freedonia (5 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 6 blue | steel | 5 | - | **Castle gate** | lanterns beside the gate [L] | moon and bats over the battlements [O]; stone gargoyles; creeping fog at the threshold [L]; iron-bound gate with skull knocker | |
| 1 | 3 cyan | tiles | 12 | lightning, key, lock, 3 trapdoor, 2 Frankenstein | **Tiled laboratory** | surgical lamp on a swing arm | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; anatomical chart of a monster | |
| 2 | 5 green | verdigris copper | 10 | 5 teleport, 4 conveyor, 4 Frankenstein | **Alchemy laboratory** | candles in skull holders [L] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; Bunsen burner under a boiling flask [L] | |
| 3 | 12 grey | cobblestones | 9 | field, 2 mummy, key, lock, 2 ray gun | **Egyptian crypt** | oil braziers [L] | danger high voltage sign; target dummies with scorch marks; canopic jars | |
| 4 | 10 light red | bricks | 8 | 5 lightning, Frankenstein | **Boiler room** | caged bulbs [O] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; pipes with dripping water [O] | |

## Lovecraft (15 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 5 green | verdigris copper | 14 | field, 4 conveyor | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | danger high voltage sign; crates stamped with skulls; bubbling alembics with creature silhouettes [L] | |
| 1 | 8 orange | wood | 16 | 3 lightning, 3 field, key, lock, 3 teleport, 3 trapdoor, conveyor | **Library / study** | oil lanterns [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; schematics of a monster | |
| 2 | 6 blue | steel | 10 | teleport, 4 trapdoor, conveyor, 4 Frankenstein | **Power station** | flickering industrial lamps [O] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; Tesla coil with purple arcs [O] | |
| 3 | 7 yellow | brass | 14 | lightning, 4 field, teleport | **Clockwork room** | caged bulbs [O] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; giant gears turning [L] | |
| 4 | 12 grey | cobblestones | 10 | 4 lightning, 2 ray gun, 5 teleport | **Castle gate** | wall torches [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; stone gargoyles | |
| 5 | 10 light red | bricks | 10 | 3 lightning, field, key, lock, teleport, 2 trapdoor, 3 conveyor, 2 Frankenstein | **Boiler room** | wall torches [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; warning sign on a boiler | |
| 6 | 15 light grey | iron grating | 8 | 4 lightning | **Industrial catwalks** | swinging hanging lamp [L] | Tesla coil with purple arcs [O]; crane hook and chains [O]; steam vents [O] | |
| 7 | 10 light red | bricks | 11 | 2 lightning, 3 trapdoor, 4 Frankenstein | **Boiler room** | furnace glow [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; furnace mouth with glowing coals [L] | |
| 8 | 8 orange | wood | 6 | key, lock, 5 trapdoor, 4 conveyor, 4 Frankenstein | **Library / study** | green banker lamps | tank with a floating figure in green liquid [L]; crates stamped with skulls; map of the castle pinned to the wall; gramophone [O] | |
| 9 | 6 blue | steel | 9 | 4 lightning, mummy, ray gun, 3 teleport | **Egyptian crypt** | oil braziers [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; wall of hieroglyphs | |
| 10 | 6 blue | steel | 9 | 2 lightning, 2 field, key, lock, ray gun, 4 trapdoor | **Power station** | caged bulbs [O] | Tesla coil with purple arcs [O]; danger high voltage sign; Jacob's ladder spark gap [L] | |
| 11 | 10 light red | bricks | 3 | 6 lightning, key, lock | **Boiler room** | caged bulbs [O] | Tesla coil with purple arcs [O]; pipes with dripping water [O]; warning sign on a boiler; riveted boiler with pressure gauges [O]; furnace mouth with glowing coals [L] | |
| 12 | 14 light blue | marble | 10 | 5 ray gun, 2 teleport | **Mausoleum** | votive candles [L] | radio valves and a radar screen [L]; target dummies with scorch marks; dead flower wreath | |
| 13 | 4 purple | stone | 16 | field, conveyor, 4 Frankenstein | **Gothic hall** | moonlight through gothic windows | tank with a floating figure in green liquid [L]; danger high voltage sign; gothic window with full moon and lightning [O] | |
| 14 | 7 yellow | brass | 6 | 2 lightning, 3 field, ray gun, teleport, 2 trapdoor, 3 conveyor | **Clockwork room** | caged bulbs [O] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; clock face seen from behind [O]; giant gears turning [L] | |

## Parthenia (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 3 cyan | tiles | 4 | - | **Tiled laboratory** | surgical lamp on a swing arm | tank with a floating figure in green liquid [L]; iron lung; specimen jars with creature silhouettes [L]; brain in a jar wired to a meter [O] | |
| 1 | 14 light blue | marble | 4 | 4 lightning, field, 5 trapdoor | **Mausoleum** | moonlight from a high window [O] | Tesla coil with purple arcs [O]; danger high voltage sign; marble statue of a weeping angel; funeral urns | |
| 2 | 6 blue | steel | 4 | 5 lightning, 5 trapdoor | **Power station** | flickering industrial lamps [O] | Tesla coil with purple arcs [O]; pit warning sign; danger high voltage sign; oscilloscope with a green trace [L] | |
| 3 | 14 light blue | marble | 4 | 5 lightning, 4 trapdoor | **Mausoleum** | moonlight from a high window [O] | Tesla coil with purple arcs [O]; pit warning sign; sealed sarcophagus; stone columns | |
| 4 | 3 cyan | tiles | 6 | 4 lightning, ray gun | **Castle gate** | lanterns beside the gate [L] | Tesla coil with purple arcs [O]; target dummies with scorch marks; portcullis and night sky [O]; moon and bats over the battlements [O] | |
| 5 | 13 light green | mossy stone | 7 | 2 Frankenstein | **Flooded crypt** | pale moonlight from a grate | tank with a floating figure in green liquid [L]; mouldy burial niches; roots breaking through the wall; low creeping fog [L] | |
| 6 | 13 light green | mossy stone | 6 | 3 field, 3 mummy, key, lock | **Egyptian crypt** | wall torches [L] | danger high voltage sign; canopic jars; upright sarcophagus [O]; statue of Anubis | |
| 7 | 5 green | verdigris copper | 8 | 4 Frankenstein | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | tank with a floating figure in green liquid [L]; Bunsen burner under a boiling flask [L]; homunculus in a bell jar [O] | |
| 8 | 5 green | verdigris copper | 7 | 6 field, key, lock | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | danger high voltage sign; shelf of potion bottles and skulls; Bunsen burner under a boiling flask [L]; homunculus in a bell jar [O] | |
| 9 | 12 grey | cobblestones | 8 | lightning, field, 3 mummy, key, 5 trapdoor, 3 conveyor, Frankenstein | **Egyptian crypt** | oil braziers [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; upright sarcophagus [O] | |
| 10 | 10 light red | bricks | 9 | lightning, 2 mummy, lock, trapdoor | **Egyptian crypt** | oil braziers [L] | Tesla coil with purple arcs [O]; pit warning sign; statue of Anubis | |
| 11 | 7 yellow | brass | 11 | 3 mummy, ray gun, teleport | **Egyptian crypt** | oil braziers [L] | radio valves and a radar screen [L]; target dummies with scorch marks; statue of Anubis | |
| 12 | 15 light grey | iron grating | 5 | ray gun | **Industrial catwalks** | swinging hanging lamp [L] | target dummies with scorch marks; crane hook and chains [O]; steam vents [O]; hazard-striped barrier | |
| 13 | 7 yellow | brass | 6 | 4 lightning, 4 teleport, 4 trapdoor | **Clockwork room** | caged bulbs [O] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; clock face seen from behind [O]; giant gears turning [L] | |
| 14 | 10 light red | bricks | 10 | lightning, 4 field, key, 2 lock, ray gun, teleport, 4 conveyor | **Boiler room** | wall torches [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; coal heap and shovel | |
| 15 | 12 grey | cobblestones | 7 | key, ray gun, 5 Frankenstein | **Dungeon** | a single lantern on a hook [L] | tank with a floating figure in green liquid [L]; target dummies with scorch marks; barred cell with a skeleton; chains and shackles on the wall | |

## Rittenhouse (19 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 6 blue | steel | 10 | 4 lightning, 2 field, lock, 2 teleport | **Castle gate** | lanterns beside the gate [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; iron-bound gate with skull knocker | |
| 1 | 8 orange | wood | 11 | 5 lightning, field, key | **Library / study** | green banker lamps | Tesla coil with purple arcs [O]; danger high voltage sign; schematics of a monster | |
| 2 | 6 blue | steel | 9 | 6 lightning, lock, 5 teleport | **Power station** | caged bulbs [O] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; marble switchboard with brass gauges [O] | |
| 3 | 5 green | verdigris copper | 13 | 5 lightning, key, lock, teleport, 7 trapdoor | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; copper still with coiled tubes [O] | |
| 4 | 14 light blue | marble | 8 | lightning, 5 trapdoor, conveyor, 5 Frankenstein | **Mausoleum** | candelabra [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; sealed sarcophagus | |
| 5 | 10 light red | bricks | 9 | lightning, 2 field, trapdoor, conveyor, 3 Frankenstein | **Boiler room** | furnace glow [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; riveted boiler with pressure gauges [O] | |
| 6 | 6 blue | steel | 13 | 6 mummy, teleport, 7 conveyor | **Egyptian crypt** | oil braziers [L] | radio valves and a radar screen [L]; crates stamped with skulls; scattered gold and scarabs [O] | |
| 7 | 14 light blue | marble | 15 | 6 lightning, teleport | **Mausoleum** | moonlight from a high window [O] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; sealed sarcophagus | |
| 8 | 10 light red | bricks | 17 | 3 lightning, key, 7 conveyor | **Boiler room** | wall torches [L] | Tesla coil with purple arcs [O]; crates stamped with skulls; steam valve venting [O] | |
| 9 | 8 orange | wood | 5 | 4 lightning, 4 trapdoor | **Library / study** | green banker lamps | Tesla coil with purple arcs [O]; pit warning sign; globe and telescope; human skull on the desk | |
| 10 | 7 yellow | brass | 5 | 4 lightning, 4 trapdoor | **Clockwork room** | caged bulbs [O] | Tesla coil with purple arcs [O]; pit warning sign; automaton figure on a stand [O]; clock face seen from behind [O] | |
| 11 | 5 green | verdigris copper | 14 | 4 field, ray gun, 3 teleport, 3 trapdoor | **Alchemy laboratory** | candles in skull holders [L] | radio valves and a radar screen [L]; danger high voltage sign; bubbling alembics with creature silhouettes [L] | |
| 12 | 8 orange | wood | 10 | 4 mummy, teleport | **Egyptian crypt** | oil braziers [L] | radio valves and a radar screen [L]; scattered gold and scarabs [O]; tana leaves brewing in a bowl [L] | |
| 13 | 7 yellow | brass | 13 | ray gun, teleport, 8 trapdoor, conveyor | **Clockwork room** | caged bulbs [O] | radio valves and a radar screen [L]; target dummies with scorch marks; automaton figure on a stand [O] | |
| 14 | 5 green | verdigris copper | 12 | lightning, 4 field, ray gun, 6 conveyor | **Alchemy laboratory** | candles in skull holders [L] | Tesla coil with purple arcs [O]; danger high voltage sign; dusty grimoire on a lectern [O] | |
| 15 | 14 light blue | marble | 11 | 3 field, 4 teleport, 3 Frankenstein | **Mausoleum** | candelabra [L] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; epitaph plaque | |
| 16 | 15 light grey | iron grating | 12 | 6 field, key, lock, 9 teleport, 3 trapdoor | **Industrial catwalks** | swinging hanging lamp [L] | radio valves and a radar screen [L]; danger high voltage sign; hazard-striped barrier | |
| 17 | 0 black | basalt | 4 | 8 lightning, 4 trapdoor | **Volcanic forge** | lava glow and braziers [L] | Tesla coil with purple arcs [O]; pit warning sign; iron maiden; skull-shaped bellows [O] | |
| 18 | 12 grey | cobblestones | 10 | lightning, field, ray gun, teleport, 9 trapdoor, conveyor | **Dungeon** | wall torches [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; rack and torture tools | |

## Romania (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 7 yellow | brass | 2 | - | **Clockwork room** | gas lamps [L] | steam valve wheel; automaton figure on a stand [O]; clock face seen from behind [O]; giant gears turning [L]; pendulum of a tower clock [L] | |
| 1 | 8 orange | wood | 14 | 3 lightning, teleport, 4 trapdoor, conveyor, 3 Frankenstein | **Castle gate** | lanterns beside the gate [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; creeping fog at the threshold [L] | |
| 2 | 5 green | verdigris copper | 10 | 3 lightning, 3 mummy, key, lock, teleport, 6 trapdoor | **Egyptian crypt** | wall torches [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; tana leaves brewing in a bowl [L] | |
| 3 | 10 light red | bricks | 11 | 3 lightning, 3 field, trapdoor, conveyor | **Boiler room** | furnace glow [L] | Tesla coil with purple arcs [O]; danger high voltage sign; warning sign on a boiler | |
| 4 | 14 light blue | marble | 9 | 3 lightning, key, lock, ray gun, trapdoor, 3 conveyor | **Mausoleum** | votive candles [L] | Tesla coil with purple arcs [O]; target dummies with scorch marks; sealed sarcophagus | |
| 5 | 12 grey | cobblestones | 12 | 3 lightning, 3 field, 4 teleport | **Dungeon** | a single lantern on a hook [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; barred cell with a skeleton | |
| 6 | 6 blue | steel | 11 | 4 lightning, 2 field, conveyor | **Power station** | flickering industrial lamps [O] | Tesla coil with purple arcs [O]; danger high voltage sign; Jacob's ladder spark gap [L] | |
| 7 | 7 yellow | brass | 8 | lightning, field, teleport, 4 conveyor, 4 Frankenstein | **Clockwork room** | caged bulbs [O] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; giant gears turning [L] | |
| 8 | 15 light grey | iron grating | 11 | lightning, field, ray gun, 3 Frankenstein | **Industrial catwalks** | swinging hanging lamp [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; hazard-striped barrier | |
| 9 | 8 orange | wood | 11 | 2 lightning, teleport, trapdoor, 2 conveyor, 4 Frankenstein | **Library / study** | candelabra [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; gramophone [O] | |
| 10 | 10 light red | bricks | 8 | field, 3 mummy, ray gun, teleport, 2 trapdoor, conveyor, Frankenstein | **Egyptian crypt** | wall torches [L] | tank with a floating figure in green liquid [L]; radio valves and a radar screen [L]; upright sarcophagus [O] | |
| 11 | 10 light red | bricks | 8 | 4 lightning, field, 4 trapdoor, 4 conveyor | **Boiler room** | caged bulbs [O] | Tesla coil with purple arcs [O]; danger high voltage sign; coal heap and shovel | |
| 12 | 8 orange | wood | 14 | lightning, 5 field, 5 teleport, 4 conveyor | **Library / study** | green banker lamps | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; portrait of Dr. Creep [O] | |
| 13 | 12 grey | cobblestones | 14 | 6 lightning, teleport, conveyor | **Dungeon** | a single lantern on a hook [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; rack and torture tools | |
| 14 | 6 blue | steel | 12 | 4 mummy, ray gun, 9 teleport, 4 conveyor | **Egyptian crypt** | oil braziers [L] | radio valves and a radar screen [L]; target dummies with scorch marks; statue of Anubis | |
| 15 | 5 green | verdigris copper | 13 | ray gun, 4 trapdoor | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | target dummies with scorch marks; pit warning sign; dusty grimoire on a lectern [O] | |

## Sylvania (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 10 light red | bricks | 4 | - | **Boiler room** | wall torches [L] | riveted boiler with pressure gauges [O]; furnace mouth with glowing coals [L]; coal heap and shovel; steam valve venting [O] | |
| 1 | 5 green | verdigris copper | 8 | 2 lightning, key, lock, ray gun, 2 teleport | **Alchemy laboratory** | oil lamps and Bunsen flames [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; homunculus in a bell jar [O] | |
| 2 | 14 light blue | marble | 11 | - | **Mausoleum** | candelabra [L] | dead flower wreath; epitaph plaque; marble statue of a weeping angel | |
| 3 | 14 light blue | marble | 14 | - | **Mausoleum** | votive candles [L] | marble statue of a weeping angel; funeral urns; sealed sarcophagus | |
| 4 | 14 light blue | marble | 17 | - | **Mausoleum** | votive candles [L] | funeral urns; sealed sarcophagus; stone columns | |
| 5 | 14 light blue | marble | 13 | - | **Mausoleum** | votive candles [L] | epitaph plaque; marble statue of a weeping angel; funeral urns | |
| 6 | 14 light blue | marble | 16 | - | **Mausoleum** | candelabra [L] | stone columns; dead flower wreath; epitaph plaque | |
| 7 | 14 light blue | marble | 14 | - | **Mausoleum** | moonlight from a high window [O] | stone columns; dead flower wreath; epitaph plaque | |
| 8 | 4 purple | stone | 11 | 4 lightning, field, key, 3 trapdoor, Frankenstein | **Gothic hall** | moonlight through gothic windows | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; stuffed wolf head trophy | |
| 9 | 6 blue | steel | 12 | 3 trapdoor, 3 Frankenstein | **Power station** | flickering industrial lamps [O] | tank with a floating figure in green liquid [L]; pit warning sign; Jacob's ladder spark gap [L] | |
| 10 | 3 cyan | tiles | 8 | lightning, field, 3 mummy, ray gun, conveyor | **Egyptian crypt** | oil braziers [L] | Tesla coil with purple arcs [O]; danger high voltage sign; upright sarcophagus [O] | |
| 11 | 12 grey | cobblestones | 7 | Frankenstein | **Dungeon** | a single lantern on a hook [L] | tank with a floating figure in green liquid [L]; scratch marks counting days; straw and an empty bowl; barred cell with a skeleton | |
| 12 | 13 light green | mossy stone | 8 | 2 lightning, lock, 2 trapdoor, 2 conveyor | **Flooded crypt** | candles on the niches [L] | Tesla coil with purple arcs [O]; crates stamped with skulls; roots breaking through the wall | |
| 13 | 14 light blue | marble | 7 | 4 mummy, 4 trapdoor, 5 conveyor | **Egyptian crypt** | wall torches [L] | crates stamped with skulls; pit warning sign; upright sarcophagus [O]; statue of Anubis | |
| 14 | 4 purple | stone | 11 | lightning, field, mummy, key, lock, 2 Frankenstein | **Egyptian crypt** | oil braziers [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; statue of Anubis | |
| 15 | 7 yellow | brass | 9 | lightning, 2 mummy, ray gun, teleport | **Castle gate** | wall torches [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; portcullis and night sky [O] | |

## Tannenbaum (10 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 12 grey | cobblestones | 7 | 7 key | **Dungeon** | a single lantern on a hook [L] | barred cell with a skeleton; chains and shackles on the wall; rack and torture tools; rats near a drain [O] | |
| 1 | 3 cyan | tiles | 9 | 5 lightning, ray gun, conveyor | **Tiled laboratory** | surgical lamp on a swing arm | Tesla coil with purple arcs [O]; target dummies with scorch marks; brain in a jar wired to a meter [O] | |
| 2 | 15 light grey | iron grating | 9 | 6 mummy, 2 lock, 6 trapdoor | **Egyptian crypt** | oil braziers [L] | pit warning sign; wall of hieroglyphs; canopic jars | |
| 3 | 4 purple | stone | 11 | 9 teleport, 9 trapdoor | **Gothic hall** | iron candelabra [L] | radio valves and a radar screen [L]; pit warning sign; cobwebbed pipe organ | |
| 4 | 6 blue | steel | 10 | 6 field, 2 lock, 7 teleport, trapdoor | **Power station** | flickering industrial lamps [O] | radio valves and a radar screen [L]; danger high voltage sign; thick cables and porcelain insulators | |
| 5 | 7 yellow | brass | 8 | 2 lightning, 3 lock, 4 teleport, 3 trapdoor, 3 Frankenstein | **Clockwork room** | gas lamps [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; steam valve wheel | |
| 6 | 10 light red | bricks | 6 | 4 lightning, ray gun, trapdoor, 4 conveyor | **Boiler room** | wall torches [L] | Tesla coil with purple arcs [O]; target dummies with scorch marks; furnace mouth with glowing coals [L]; coal heap and shovel | |
| 7 | 13 light green | mossy stone | 10 | lightning, ray gun, trapdoor, 3 conveyor, 3 Frankenstein | **Flooded crypt** | candles on the niches [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; mouldy burial niches | |
| 8 | 14 light blue | marble | 11 | lightning, 4 trapdoor, conveyor, 4 Frankenstein | **Mausoleum** | moonlight from a high window [O] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; marble statue of a weeping angel | |
| 9 | 5 green | verdigris copper | 11 | 6 lightning, 3 teleport, 4 trapdoor, 2 conveyor | **Castle gate** | lanterns beside the gate [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; portcullis and night sky [O] | |

## Teasdale (16 rooms)

| Room | Colour | Walkway | Walkways | Contents | Suggested theme | Lighting | Candidate elements (3-5, use only where space allows) | Chosen |
|---|---|---|---|---|---|---|---|---|
| 0 | 12 grey | cobblestones | 3 | lock | **Castle gate** | lanterns beside the gate [L] | portcullis and night sky [O]; moon and bats over the battlements [O]; stone gargoyles; creeping fog at the threshold [L]; iron-bound gate with skull knocker | |
| 1 | 10 light red | bricks | 9 | 5 mummy, Frankenstein | **Egyptian crypt** | oil braziers [L] | tank with a floating figure in green liquid [L]; statue of Anubis; scattered gold and scarabs [O] | |
| 2 | 13 light green | mossy stone | 12 | 5 field, 4 trapdoor | **Flooded crypt** | candles on the niches [L] | danger high voltage sign; pit warning sign; mouldy burial niches | |
| 3 | 3 cyan | tiles | 10 | lock, 4 trapdoor, 3 conveyor, 6 Frankenstein | **Tiled laboratory** | surgical lamp on a swing arm | tank with a floating figure in green liquid [L]; crates stamped with skulls; anatomical chart of a monster | |
| 4 | 4 purple | stone | 11 | 3 lightning, 3 field, 6 teleport, 5 trapdoor, conveyor | **Gothic hall** | iron candelabra [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; stuffed wolf head trophy | |
| 5 | 10 light red | bricks | 10 | 8 lightning | **Boiler room** | caged bulbs [O] | Tesla coil with purple arcs [O]; pipes with dripping water [O]; warning sign on a boiler | |
| 6 | 14 light blue | marble | 14 | 4 lightning, 2 field, 6 trapdoor | **Mausoleum** | votive candles [L] | Tesla coil with purple arcs [O]; danger high voltage sign; dead flower wreath | |
| 7 | 5 green | verdigris copper | 14 | 2 lightning, 3 trapdoor, conveyor, 3 Frankenstein | **Alchemy laboratory** | candles in skull holders [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; shelf of potion bottles and skulls | |
| 8 | 15 light grey | iron grating | 5 | 2 lightning, 3 mummy, ray gun, 5 trapdoor | **Egyptian crypt** | oil braziers [L] | Tesla coil with purple arcs [O]; target dummies with scorch marks; statue of Anubis; scattered gold and scarabs [O] | |
| 9 | 6 blue | steel | 12 | 6 field, 2 trapdoor | **Power station** | flickering industrial lamps [O] | danger high voltage sign; pit warning sign; oscilloscope with a green trace [L] | |
| 10 | 7 yellow | brass | 6 | 3 lightning, 3 teleport, 3 Frankenstein | **Clockwork room** | gas lamps [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; automaton figure on a stand [O]; clock face seen from behind [O] | |
| 11 | 5 green | verdigris copper | 16 | 6 field, 6 teleport | **Alchemy laboratory** | candles in skull holders [L] | radio valves and a radar screen [L]; danger high voltage sign; shelf of potion bottles and skulls | |
| 12 | 8 orange | wood | 7 | 2 lightning, 4 mummy, 4 teleport, 2 conveyor | **Egyptian crypt** | wall torches [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; scattered gold and scarabs [O]; tana leaves brewing in a bowl [L] | |
| 13 | 10 light red | bricks | 9 | 5 lightning, key, teleport | **Boiler room** | furnace glow [L] | Tesla coil with purple arcs [O]; radio valves and a radar screen [L]; riveted boiler with pressure gauges [O] | |
| 14 | 13 light green | mossy stone | 13 | 5 lightning, key, ray gun | **Flooded crypt** | pale moonlight from a grate | Tesla coil with purple arcs [O]; target dummies with scorch marks; frog or slime on the stones [O] | |
| 15 | 8 orange | wood | 11 | 3 lightning, 5 teleport, 5 trapdoor, conveyor, 3 Frankenstein | **Library / study** | candelabra [L] | tank with a floating figure in green liquid [L]; Tesla coil with purple arcs [O]; portrait of Dr. Creep [O] | |

## Element catalogue

Every element is a painted backdrop detail in the 1940s-1950s horror style (classic monster
films, mad-scientist laboratories), lit by the room light. Placement: **niche** = arched niche
cut into the wall (the default), **alcove** = wide, deeper recess for large pieces, **wall** =
mounted on or painted into the wall face (torches, signs, windows, pipes). Animation: **loop**
= continuous subtle loop, **occasional** = still most of the time with a short event every few
seconds (randomised per instance), **static** = no animation. "Uses" counts the candidate
slots in the room tables.

### Volcanic forge

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| anvil with half-forged shackles | alcove | static | - | 1 |
| crucible pouring molten metal | alcove | loop | molten stream glowing | 0 |
| hanging chains and hooks | wall | occasional | a chain sways | 1 |
| iron maiden | alcove | static | - | 2 |
| skull-shaped bellows | niche | occasional | bellows puff, embers flare | 1 |
| cracked wall with glowing lava veins | wall | loop | slow glow pulse | 1 |

### Tiled laboratory

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| specimen jars with creature silhouettes | niche | loop | rising bubbles | 4 |
| tank with a floating figure in green liquid | alcove | loop | bubbles; the figure twitches now and then | 67 |
| operating table with leather straps | alcove | static | - | 2 |
| brain in a jar wired to a meter | niche | occasional | meter needle jumps, small spark | 4 |
| iron lung | alcove | static | - | 4 |
| glass cabinet of surgical tools | niche | static | - | 1 |
| anatomical chart of a monster | wall | static | - | 3 |

### Gothic hall

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| gothic window with full moon and lightning | wall | occasional | lightning flash lights the room | 2 |
| portrait whose eyes follow you | wall | occasional | eyes turn towards the player | 3 |
| suit of armour holding an axe | niche | static | - | 4 |
| torn tapestry with a bat crest | wall | occasional | tapestry ripples in a draught | 2 |
| stuffed wolf head trophy | wall | static | - | 3 |
| cobwebbed pipe organ | alcove | static | - | 5 |
| grandfather clock stopped at midnight | niche | occasional | pendulum gives a single swing | 2 |

### Alchemy laboratory

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| bubbling alembics with creature silhouettes | niche | loop | bubbling liquid, the silhouette shifts | 4 |
| copper still with coiled tubes | niche | occasional | a drop falls from the spout | 2 |
| shelf of potion bottles and skulls | niche | static | - | 5 |
| Bunsen burner under a boiling flask | niche | loop | blue flame and boiling flask | 4 |
| homunculus in a bell jar | niche | occasional | the homunculus blinks | 8 |
| dusty grimoire on a lectern | niche | occasional | a page turns | 7 |

### Power station

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| Tesla coil with purple arcs | alcove | occasional | arcs crackle in short bursts | 127 |
| marble switchboard with brass gauges | alcove | occasional | needles twitch | 6 |
| Jacob's ladder spark gap | niche | loop | spark climbing the rods | 4 |
| thick cables and porcelain insulators | wall | static | - | 3 |
| danger high voltage sign | wall | static | - | 49 |
| oscilloscope with a green trace | niche | loop | moving green trace | 5 |

### Clockwork room

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| giant gears turning | alcove | loop | slow rotation | 6 |
| pendulum of a tower clock | alcove | loop | slow swing | 2 |
| steam pipes with pressure gauges | wall | occasional | needle shakes, small hiss | 2 |
| steam valve wheel | wall | static | - | 4 |
| automaton figure on a stand | niche | occasional | head turns | 7 |
| clock face seen from behind | wall | occasional | hand moves one step | 8 |

### Library / study

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| bookshelves with old tomes | alcove | static | - | 2 |
| map of the castle pinned to the wall | wall | static | - | 1 |
| schematics of a monster | wall | static | - | 2 |
| globe and telescope | niche | static | - | 5 |
| gramophone | niche | occasional | record spins | 3 |
| portrait of Dr. Creep | wall | occasional | eyes glint | 3 |
| human skull on the desk | niche | static | - | 4 |

### Boiler room

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| riveted boiler with pressure gauges | alcove | occasional | gauge needle shakes | 7 |
| furnace mouth with glowing coals | alcove | loop | flickering coal glow | 7 |
| coal heap and shovel | niche | static | - | 6 |
| steam valve venting | wall | occasional | steam puff | 4 |
| pipes with dripping water | wall | occasional | a drop falls | 7 |
| warning sign on a boiler | wall | static | - | 8 |

### Dungeon

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| barred cell with a skeleton | alcove | static | - | 9 |
| chains and shackles on the wall | wall | static | - | 4 |
| rack and torture tools | alcove | static | - | 3 |
| rats near a drain | niche | occasional | a rat peeks out and hides | 2 |
| scratch marks counting days | wall | static | - | 6 |
| straw and an empty bowl | niche | static | - | 5 |

### Flooded crypt

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| dripping cracks and puddles | wall | occasional | drop and ripple | 2 |
| mouldy burial niches | niche | static | - | 5 |
| roots breaking through the wall | wall | static | - | 5 |
| low creeping fog | wall | loop | fog drifting along the floor of the niches | 3 |
| half-sunken coffin | alcove | static | - | 1 |
| frog or slime on the stones | niche | occasional | frog blinks / slime drips | 1 |

### Mausoleum

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| marble statue of a weeping angel | niche | static | - | 9 |
| funeral urns | niche | static | - | 6 |
| sealed sarcophagus | alcove | static | - | 8 |
| stone columns | wall | static | - | 5 |
| dead flower wreath | niche | static | - | 6 |
| epitaph plaque | wall | static | - | 6 |

### Industrial catwalks

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| large ventilation fan | alcove | loop | fan turning | 2 |
| crane hook and chains | wall | occasional | hook sways | 3 |
| steam vents | wall | occasional | steam puff | 3 |
| hazard-striped barrier | wall | static | - | 3 |
| gauges on a pipe manifold | wall | occasional | needle shakes | 0 |
| fuse boxes | niche | occasional | a spark from a fuse | 1 |

### Egyptian crypt

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| wall of hieroglyphs | wall | static | - | 4 |
| canopic jars | niche | static | - | 6 |
| upright sarcophagus | alcove | occasional | lid shifts slightly | 9 |
| statue of Anubis | niche | static | - | 12 |
| scattered gold and scarabs | niche | occasional | a scarab crawls | 7 |
| tana leaves brewing in a bowl | niche | loop | thin smoke rising | 5 |

### Castle gate

| Element | Placement | Animation | Note | Uses |
|---|---|---|---|---|
| portcullis and night sky | alcove | occasional | clouds pass the moon | 7 |
| stone gargoyles | wall | static | - | 4 |
| iron-bound gate with skull knocker | alcove | static | - | 6 |
| moon and bats over the battlements | wall | occasional | bats fly across | 5 |
| creeping fog at the threshold | wall | loop | fog drifting | 7 |

### Accents from the game objects

| Element | Added with | Placement | Animation | Note | Uses |
|---|---|---|---|---|---|
| tank with a floating figure in green liquid | frankenstein | alcove | loop | bubbles; the figure twitches now and then | 67 |
| Tesla coil with purple arcs | lightning | alcove | occasional | arcs crackle in short bursts | 127 |
| radio valves and a radar screen | teleport | niche | loop | radar sweep, glowing valves | 65 |
| danger high voltage sign | forcefield | wall | static | - | 49 |
| target dummies with scorch marks | raygun | niche | static | - | 25 |
| crates stamped with skulls | conveyor | niche | static | - | 16 |
| pit warning sign | trapdoor | wall | static | - | 27 |

### Light sources

| Light | Themes | Animation | Note |
|---|---|---|---|
| wall torches | Gothic hall, Boiler room, Dungeon, Flooded crypt, Egyptian crypt, Castle gate | loop | flame and moving light |
| iron candelabra | Gothic hall | loop | candle flames |
| candelabra | Library / study, Mausoleum | loop | candle flames |
| votive candles | Mausoleum | loop | candle flames |
| candles in skull holders | Alchemy laboratory | loop | candle flames |
| candles on the niches | Flooded crypt | loop | candle flames |
| oil lamps and Bunsen flames | Alchemy laboratory | loop | flame flicker |
| oil lanterns | Library / study | loop | flame flicker |
| oil braziers | Egyptian crypt | loop | flames |
| iron braziers | Volcanic forge | loop | flames and embers |
| lava glow and braziers | Volcanic forge | loop | flames, glow pulse |
| furnace glow | Boiler room | loop | glow pulse |
| lanterns beside the gate | Castle gate | loop | flame flicker |
| gas lamps | Clockwork room | loop | gentle flicker |
| caged bulbs | Power station, Clockwork room, Boiler room, Industrial catwalks | occasional | a bulb flickers now and then |
| flickering industrial lamps | Power station | occasional | flicker bursts |
| caged green lab lamps | Tiled laboratory | occasional | flicker now and then |
| surgical lamp on a swing arm | Tiled laboratory | static | - |
| green banker lamps | Library / study | static | - |
| swinging hanging lamp | Industrial catwalks | loop | slow swing, moving shadows |
| moonlight through gothic windows | Gothic hall | static | - |
| pale moonlight from a grate | Flooded crypt | static | - |
| moonlight from a high window | Mausoleum | occasional | clouds dim it |
| a single lantern on a hook | Dungeon | loop | flame flicker |

Animation classes over the 90 elements: 16 loop, 31 occasional, 43 static.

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
