# Dati meccaniche da *Deuteros Resurrected* (riferimento numerico)

Estratti il 27/12/2026 dal remake open-source **Deuteros Resurrected** (`github.com/DeuterosOrg/Deuteros-Resurrected`, licenza **CC0 1.0** / pubblico dominio; gioco originale di Ian Bird). I numeri vengono da `Godot/Code/CoreData.cs` e dalle classi dominio in `Godot/Code/Objects/`.

> ⚠️ **Natura dei dati.** Sono valori **di Deuteros** (il seguito), non di Millennium 2.2. Sono la **spina dorsale per l'evoluzione** (Atto 1 gestionale + Atto 2 spazio profondo), non un drop-in per gli oggetti di Millennium. Gli oggetti **specifici di Millennium** (Probe, Grazer, Carrack, Waverider, Carrier, Terraformer, Fleet Carrier, Mk V, conquista di Marte) **non** sono in questo dataset: per quelli servono ancora i dati di gioco di Millennium. Vedi `PIANO_DEUTEROS.md` e `feedback-fedelta-originale-100`.

---

## Come funzionano le meccaniche (dai modelli C#)

- **Produzione**: avanza in **4 stadi** (`Production_Complete` 1→4; completo a 4). Velocità guidata dal team (grado leader × staff) — vedi manuale. Ogni oggetto ha una **ricetta** di materiali interi e un **Tech Level** (grado minimo del leader).
- **Ricerca**: progresso **0–100%** (`ResearchLimit=100`), moltiplicatore base **64**. Codice colore rosso/giallo/verde.
- **Magazzini** (dal manuale): materie prime max **50.000 T**/minerale; equipaggiamento max **15** pezzi/tipo.
- **Carburante**: **MeH** (idrogeno 2 + metano 2) e **HeD** (elio 2 + deuterio 2) sono `AutoProduce` dove disponibili i componenti.
- **Automazione**: **ACC** (Auto Cargo Computer) e **AOC** (Auto Operations Computer) sono **oggetti da ricercare** → l'auto-trasporto/auto-produzione è una tecnologia sbloccabile, non gratuita.

## Minerali (14) — estrazione

`ResourceRate_Per_Derrick` = tonnellate per derrick per ciclo; `Survey_Multiplier` = rarità (più alto = survey più lunga per un nuovo filone).

| Minerale | T/derrick | Rarità survey |
|---|---|---|
| iron, titanium, aluminium, carbon, copper, silica | **2** | 1 |
| hydrogen, deuterium, methane | 1 | 1 |
| helium | 1 | **4** |
| paladium | 1 | 1 |
| platinum | 1 | **2** |
| silver | 1 | **2** |
| gold | 1 | **3** |

Max **8 derrick per stazione** di risorse (manuale). Più rig = recupero più veloce.

## Oggetti — ricette, massa, tech level, ordine di ricerca

`Recipe` = materiale:quantità. `TL` = Tech Level. `ROrdine` = ordine in cui diventano ricercabili. `Massa` in tonnellate.

| Oggetto | Nome | TL | ROrdine | Massa | Ricetta |
|---|---|---|---|---|---|
| Derrick | Resource Mining Rig | 1 | 2 | 8 | iron 3, titanium 4, carbon 1 |
| MeH Fuel | Hydrogen Methanol | 1 | 5 | 3 | hydrogen 2, methane 2 *(auto)* |
| S Chassis | Shuttle Chassis | 1 | 3 | 130 | iron 20, titanium 50, aluminium 35, carbon 10, copper 15 |
| S Drive | Shuttle Drive Unit | 1 | 4 | 20 | iron 6, titanium 10, aluminium 4 |
| OF Frame | Orbital Factory Section | 1 | 6 | 250 | iron 55, titanium 80, aluminium 50, carbon 25, copper 40 |
| Supply Pod | Supply Pod | 1 | 7 | 4 | titanium 2, aluminium 1, copper 1 |
| Tool Pod | Tool/Equipment Mounting | 1 | 8 | 4 | titanium 2, aluminium 1, copper 1 |
| Cryo Pod | Cryogenic Holding Pod | 1 | 9 | 4 | titanium 2, aluminium 1, copper 1 |
| I Chassis | I.O.S. Chassis | 2 | 11 | 650 | iron 100, titanium 250, aluminium 175, carbon 50, copper 75 |
| I Drive | I.O.S. Drive Unit | 2 | 12 | 95 | iron 30, titanium 50, copper 15 |
| HeD Fuel | Helium-Deuterium | 3 | 15 | 3 | helium 2, deuterium 2 *(auto)* |
| ACC | Auto Cargo Computer | 3 | 16 | 8 | titanium 2, aluminium 1, carbon 1, copper 1 |
| AOC | Auto Operations Computer | 3 | 17 | 8 | titanium 4, aluminium 1, carbon 2, silver 1 |
| Grapple | Hydraulic Grapple (asteroidi ≤250T) | 3 | 20 | 5 | iron 2, titanium 2, copper 1 |
| AMA | Asteroid Mining Attachment | 3 | 22 | 124 | iron 6, titanium 70, aluminium 10, carbon 30, copper 2, platinum 5, silver 1 |
| Bandaid | Installation Repair Equip | 3 | 18 | 150 | iron 30, titanium 30, aluminium 30, carbon 30, copper 30 |
| R Frame | Resource Station Section | 3 | 26 | 200 | iron 35, titanium 50, aluminium 20, carbon 15, copper 30, platinum 25, silver 10, silica 15 |
| SDM | Self Destruct Mechanism | 3 | 19 | 9 | aluminium 5, copper 1, paladium 1, platinum 2 |
| CommsPod | Communication Adapter | 3 | 28 | 5 | aluminium 2, carbon 1, copper 1, gold 1 |
| Prison Pod | Prison Pod | 3 | 31 | 7 | titanium 2, aluminium 1, copper 1, platinum 2 |
| DFCC | Drone Fleet Control Computer | 3 | 21 | 8 | titanium 2, aluminium 1, carbon 1, copper 1, platinum 2, gold 1 |
| Hyperlight | Hyperlight Travel | 3 | 23 | 124 | *(da ricerca, nessun materiale)* |
| MTX | Mass Tranceiver | 3 | 24 | 722 | titanium 500, copper 82, paladium 100, gold 40 |
| G Chassis | S.C.G. Chassis (Star Class Galleon) | 3 | 13 | 1685 | iron 250, titanium 600, aluminium 400, copper 185, platinum 100, silver 100, gold 50 |
| SCG Drive | S.C.G. Drive Unit | 3 | 14 | 265 | iron 50, titanium 100, copper 30, paladium 50, platinum 25, silver 10 |
| IOS Drone | IOS Battle Drone | 3 | 29 | 490 | iron 120, titanium 120, aluminium 120, carbon 15, copper 55, paladium 30, platinum 30 |
| Star Drone | SCG Battle Drone | 3 | 30 | 1015 | iron 300, titanium 300, aluminium 300, copper 100, paladium 90, platinum 80, silver 95, gold 50 |
| Blaser | Pulse Blast Laser | 3 | 10 | 750 | paladium 120, platinum 30, hed_fuel 600 |
| FuzLaser | Methanoid Fusion Laser | 3 | 25 | 25 | copper 5, paladium 10, platinum 10 |
| PTL | Prejudice Torpedo Launcher | 3 | 27 | 151 | titanium 96, aluminium 45, copper 10 |
| Blaster | Sonic Blaster | 3 | 32 | 1065 | titanium 1000, aluminium 1500, copper 800, paladium 1200, silver 3000, gold 3000 |

**Letture utili:** la progressione naturale (ROrdine) conferma la sequenza del manuale: Derrick → Shuttle Chassis/Drive → MeH Fuel → OF Frame → Pod → (poi IOS, automazioni ACC/AOC, mining asteroidi, armi, droni, SCG, endgame Hyperlight/MTX). I Tech Level salgono da 1 (base shuttle/OF) a 2 (IOS) a 3 (tutto il resto avanzato).

---

### Attribuzione
Dati di pubblico dominio (CC0 1.0) dal progetto *Deuteros Resurrected* (DeuterosOrg). Gioco originale *Deuteros: The Next Millennium* © Ian Bird 1991. Estrazione a scopo di riferimento di design.
