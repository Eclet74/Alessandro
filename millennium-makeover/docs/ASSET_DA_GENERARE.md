# Millennium Beyond — Inventario asset grafici da generare

Distinzione **Macro** (scene/sfondi ampi, ~1920×1080 o grandi porzioni) vs **Micro**
(icone, badge, sprite piccoli, texture, decori UI). La colonna **Animabile** indica
dove ha senso un'animazione **minima**: pulsazioni di luce/colore, piccoli loop, gif
leggere o particelle. Molti effetti leggeri convengono **in-engine** (CSS/SVG, zero peso);
le gif/spritesheet si riservano a ciò che non si rende bene a codice.

Legenda animazione: **CSS** = fattibile a codice (consigliato, leggero) · **GIF/sheet** =
meglio come clip/spritesheet generata · **—** = statico.

---

## MACRO — sfondi e scene

| # | Asset | Dove | Animabile |
|---|---|---|---|
| 1 | Campo stellare + Terra "morta" (pianeta rosso) | Intro / sfondo globale | Stelle in parallasse/twinkle (CSS); alone atmosferico (CSS) |
| 2 | Campo stellare + base lunare in lontananza | Menu / Nuova partita | Luci base che pulsano (CSS) |
| 3 | **Vista Base Lunare (hub)** — spaccato con moduli | Schermata centrale | Spie moduli, luci finestre, micro-lampeggii (CSS); polvere lunare (GIF/sheet) |
| 4 | Cornice "console" condivisa dei 6 settori | Overlay dei settori | Scanline/flicker CRT, glow bordi (CSS) |
| 5 | Sala generatori / reattori | Settore Energia | Core del reattore pulsante, bagliore caldo (CSS/GIF) |
| 6 | Superficie lunare con estrattori/derrick | Settore Risorse | Luci trivelle, polvere di scavo (GIF/sheet) |
| 7 | Hangar / cantiere con navi in costruzione | Settore Produzione | Scintille di saldatura, bracci robotici (GIF/sheet) |
| 8 | Laboratorio / olo-schermi | Settore Ricerca | Ologrammi e schermi che sfarfallano (CSS/GIF) |
| 9 | Habitat / serre con coloni | Settore Supporto vitale | Luci, vegetazione, vapori (CSS/GIF) |
| 10 | Cupola di difesa / torrette / hangar | Settore Difesa | Radar sweep, luci d'allarme (CSS) |
| 11 | Mappa del Sistema Solare (oggi SVG) | Settore Spazio | Orbite che ruotano, Sole pulsante, sonde in moto (CSS/SVG) |
| 12 | Primo piano del corpo celeste + dati | Rapporto geologico | Rotazione lenta del pianeta (GIF/sheet) |
| 13 | Rampa di lancio / piattaforma | Flotta / Lancio | Scarichi motori, fumi, countdown (GIF/sheet) |
| 14 | Vista colonia (template ritinto per atmosfera) | Colonie | Cielo, luci ambientali (CSS) |
| 15 | Scena di battaglia (placeholder 2D; 3D rinviato) | Combattimento | Laser, esplosioni, flash (GIF/sheet) |
| 16 | **Terra terraformata** (blu/verde, nuvole) | Vittoria | Nuvole che scorrono, luci città, transizione colore (GIF/CSS) |
| 17 | Base in rovina / buia | Sconfitta | Fiamme, fumo, spie che si spengono (GIF/CSS) |
| 18 | Set sprite pianeti (Sistema Solare) | Mappa / rapporti | Rotazione; anelli di Saturno (GIF/sheet) |

---

## MICRO — icone, sprite, decori UI

### Icone funzionali
| Gruppo | Elementi | Animabile |
|---|---|---|
| Minerali (11) | H, O, H₂O, N, CH₄, S, Ti, Al, Cu, Si, Fe | Luccichio leggero on-hover (CSS) |
| Navigazione settori (8) | Base, Energia, Risorse, Produzione, Ricerca, Vita, Difesa, Spazio | Glow su attivo (CSS) |
| Generatori SolaGen | Icona generatore + badge livello Mk I–X | Scarica elettrica sul Mk installato (CSS) |
| Navi (≈9) | probe, grazer, carrack, waverider, fighter, carrier, laser platform, terraformer, SIOS | Scie motore in miniatura (CSS/GIF) |
| Strutture | modulo abitativo, bunker, terraformer | — |
| Ricerche/tech (10) | probe, grazer, carrack, fighter, laser, shield, reactor, fusion, habitat, terra | Nodo "sbloccato" che si illumina (CSS) |
| Eventi/modali | epidemia, guasto, bollettino marziano, allarme | Icona pulsante d'allarme (CSS) |
| Tempo | +1H, +6H, +1D, EVENT | — |

### Ritratti ed emblemi
| Asset | Note | Animabile |
|---|---|---|
| Ritratto/emblema Umani | per bollettini e colonie | Occhi/luce (opzionale, GIF) |
| Ritratto/emblema Marziani | minaccia, news marziane | Sguardo/alone (opzionale, GIF) |
| Logo **MB / Millennium Beyond** | emblema grafico oltre al testo Orbitron | Bagliore di comparsa (CSS) |

### Indicatori, cornici, texture
| Asset | Note | Animabile |
|---|---|---|
| Lampada stato NOMINALE/ATTENZIONE/CRITICO + dot | già CSS | Pulsazione colore (CSS) |
| Barre: terraform, salute, morale, energia (load) | già CSS | Riempimento + glow (CSS) |
| Cornici/bracket d'angolo, divisori, bottoni | stile plancia | Glow/scansione (CSS) |
| Texture: pannelli metallici, griglie, rumore stellare | sfondi riusabili | — |
| Cursore/puntatore a tema (opzionale) | — | — |

---

## Note operative

- **Stato attuale:** quasi tutta la UI "micro" è già resa in **SVG/CSS** (icone nav, spie,
  barre, cornici). La generazione serve soprattutto per il **salto fotorealistico** dei
  **Macro** e per arricchire alcune icone (minerali, navi, ritratti).
- **Priorità suggerita (quando si torna alla grafica):** 3 (hub) → 4 (cornice settori) →
  16/17 (vittoria/sconfitta) → 11/18 (Sistema Solare e pianeti) → settori 5–10.
- **Riuso:** la cornice "console" (4) è condivisa dai 6 settori; la colonia (14) riusa un
  unico template ritinto. Pochi render unici coprono molte schermate.
- **Animazioni:** preferire **CSS/SVG** per luci, pulsazioni, scanline, orbite e glow
  (leggere, nitide a ogni scala). Riservare **GIF/spritesheet** a fumi, scintille, fiamme,
  esplosioni, nuvole e rotazioni di pianeti.
- **Vincolo:** il gioco resta **single-file stand-alone**; ogni asset va inlinato o tenuto
  molto leggero (preferibile SVG, o raster compressi/base64) per non appesantire `index.html`.
- **Formato:** riferimento **1920×1080 (16:9)**; i Macro a piena scena, i Micro come set
  coerenti (stessa palette/illuminazione) per uniformità visiva.

---

## Cosa posso generare in autonomia (da qui)

**Sì, in autonomia:**
- **Icone/sprite vettoriali (SVG)**: minerali, settori/nav, generatori SolaGen, navi,
  strutture, ricerche, indicatori, cornici e decori UI. Nitidi a ogni scala, pesano poco.
- **Animazioni minime in CSS/SVG**: pulsazioni di luce, glow, scanline/flicker CRT,
  orbite rotanti, Sole pulsante, sonde in movimento, barre con riempimento animato,
  transizione colore della Terra (vittoria). Zero file esterni.
- **Immagini raster tramite i tool di generazione** a mia disposizione (Magnific/SpriteCook):
  i **Macro** fotorealistici (hub, settori, vittoria/sconfitta) e gli **sprite** di
  pianeti/navi; poi le ottimizzo (compressione/ridimensionamento) e le **inlino** nel
  single-file in base64.
- **GIF/spritesheet leggere** per fumi, scintille, fiamme, esplosioni, nuvole, rotazioni
  pianeti — generate e poi integrate.
- **Elaborazione immagini** (ricolorazione, duotone, rimozione sfondo, ritaglio, come già
  fatto per il pianeta rosso dell'intro).

**No / serve il tuo contributo:**
- **Scelte artistiche definitive** (direzione stilistica, stile dei ritratti delle razze,
  identità visiva finale): te le propongo in varianti, ma la scelta è tua.
- **Asset/licenze di terzi specifici** (HDRI, kit 3D Kenney/NASA, texture PBR particolari):
  vanno reperiti e attribuiti; posso predisporre l'integrazione, non "crearli".
- **Vedere girare il 3D** (quando ci arriveremo): richiede GPU/editor sul tuo PC.
- **Approvazione di peso/stile** sul risultato inlinato nel single-file: decidi tu il
  compromesso qualità/peso.
