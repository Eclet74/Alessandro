# Grafica da generare — tipo ideale (bitmap / vettoriale / 3D) e strumenti

Richiesta utente (2/1/2027): elencare gli **elementi grafici da generare** specificando per ognuno il
**tipo ideale** (bitmap raster, vettoriale SVG o 3D), **cosa posso produrre in autonomia**, **quali
strumenti ho già** e **quali andrebbero integrati/collegati**.

Consolida `ASSET_DA_GENERARE.md`, `PIANO_3D.md`, `VALUTAZIONI_GRAFICHE.md` e la strategia fondali. Ora
abbiamo anche l'**inventario canonico** (136 PNG estratti dall'ADF: barra icone, 16 schermate, moduli
base, etichette reparti, pianeti/lune, 6 volti alieni, 14 schede tecniche blu, finestre, radar,
veicoli) come **riferimento di forma** — non da copiare (sono a 16 colori, coperti da copyright), ma
da usare come guida a cosa serve.

**Vincolo trasversale:** gioco **single-file** (asset inline base64), build ~7 MB, budget ~12–15 MB →
preferire SVG/CSS dove possibile e WebP compressi per i raster; pochi asset riusati.

---

## 1. Regola di scelta del tipo

| Tipo | Quando | Peso | Chi lo fa |
|---|---|---|---|
| **Vettoriale (SVG + CSS)** | UI: icone, badge, barre, cornici, spie, mappa schematica, effetti luce/scanline/orbite | minimo (KB), nitido a ogni scala | **io, a codice** |
| **Bitmap raster (WebP/JPEG)** | scene fotorealistiche: fondali settori, hub, vittoria/sconfitta, hero-render dei componenti, sprite pianeti/navi | medio (decine–centinaia KB/immagine) | **io + Magnific/SpriteCook**, poi ottimizzo e inlino |
| **3D pre-renderizzato → bitmap** | oggetti "ruotabili" dell'originale resi come hero-render o flipbook 3–4 angoli | come bitmap (×1 o ×3–4) | **io + generazione** (o render di modelli CC0) |
| **3D real-time (Canvas/WebGL procedurale, NESSUna libreria)** | pianeta che ruota (già fatto), BattleGrid olografica | quasi nullo (KB di codice) | **io, a codice** |
| **3D real-time (libreria Three.js + modelli)** | solo se si vuole una BattleGrid navigabile con modelli veri | +150–600 KB + modelli | da **integrare** |

Principio confermato (`PIANO_3D.md`): nell'originale il 3D è quasi tutto **presentazione** (lo guardi),
quindi si riproduce la *resa* con **pre-render bitmap** + **procedurale leggero**, senza motore 3D
pesante nel file.

---

## 2. Elementi grafici, tipo ideale e stato

### 2.1 UI micro (icone, indicatori, cornici) → **Vettoriale SVG/CSS**
| Elemento | Tipo | Animazione | Stato |
|---|---|---|---|
| Minerali (15: H,O,H₂O,N,CH₄,S,Ti,Al,Cu,Si,Fe,Ag,Cr,Pt,U) | SVG | hover glow (CSS) | gran parte già resa; **CH₄/Ag/Cr/Pt/U** da completare col set a 15 |
| Navigazione 7 stazioni + Spazio | SVG | glow attivo | ✅ in gran parte |
| Icona SolaGen + badge Mk I–X | SVG | scarica elettrica (CSS) | da rifinire |
| Icone navi (Probe, Grazer, Waverider, Carrack, S.I.O.S., Fleet Carrier, Juggernaut, Fighter, Laser, Terraformer, Nodule, Bunker, Vaccine) | SVG (mini) | scie motore | parziale |
| Ricerche/tech | SVG | nodo sbloccato (CSS) | ✅ |
| Spie stato, barre (terraform/salute/morale/energia), cornici, divisori | SVG/CSS | pulsazioni, riempimento | ✅ |
| Logo Millennium Beyond | SVG | bagliore | ✅ |

→ **Tutto io, a codice.** Nitido, leggerissimo, animabile in CSS.

### 2.2 Fondali e scene dei settori → **Bitmap raster fotoreale (WebP)**
| Scena | Tipo | Stato |
|---|---|---|
| Hub base lunare (vista aerea tre quarti, rami per funzione) | WebP (16:9 + 9:16) | ✅ fatto e integrato (Hub B) |
| Sala reattori (Energia) | WebP | reference scelta, **da integrare** |
| Superficie/estrattori (Risorse) | WebP | da generare |
| Hangar/cantiere (Produzione) | WebP | da generare |
| Laboratorio/olo-schermi (Ricerca) | WebP | da generare |
| Habitat/serre (Supporto vitale) | WebP | da generare |
| Cupola/torrette (Difesa) | WebP | da generare |
| Terra terraformata (Vittoria), Base in rovina (Sconfitta) | WebP | da generare |
| Cornice "console" condivisa dei settori | SVG/CSS (non bitmap) | da rifinire |

→ **Io + Magnific** (text→image fotoreale, pipeline già usata), poi ottimizzo (PIL/WebP) e inlino.
Effetti luce/scanline sopra = **CSS/SVG** (non raster).

### 2.3 Componenti costruibili "ruotabili" → **3D pre-render → bitmap (hero-render)**
I 14 "schede tecniche blu" dell'originale (Probe, Grazer, Fighter, Waverider, Orbital Laser, Nodule,
Bunker, Carrack, S.I.O.S., Fleet Carrier, Terraformer, SolaGen, Vaccine, Planet Research).
→ **Opzione consigliata:** hero-render fotoreale statico per oggetto (studio-lit, fondo neutro/alpha),
mostrato in Production/Stores/Service Bay. Flipbook 3–4 angoli o rotazione vera solo in un secondo
tempo. **Io + Magnific** (o render di modelli CC0). ~30 item × 40–80 KB WebP ≈ 1,2–2,4 MB.

### 2.4 Pianeti e lune → **Bitmap sprite + 3D real-time procedurale**
| Elemento | Tipo | Stato |
|---|---|---|
| Sprite dei corpi sulla mappa (38) | SVG o mini-WebP | parziale |
| Primo piano corpo + rotazione (rapporto geologico) | **WebGL procedurale** (sfera shader, nessuna libreria; Saturno su Canvas per gli anelli) | ✅ fatto |
| Mappa Sistema Solare (orrery) | SVG + CSS (orbite, Sole pulsante) | ✅ SVG; evolvere a orrery D3 |

→ **Io, a codice** (procedurale) + texture generate dove serve.

### 2.5 Ritratti delle 6 razze → **Bitmap raster (WebP con alpha)**
Human, Martian, Hydrogoid, Nitroid, Methanoid, Sulphuroid. (6 volti nell'originale, img 068–073.)
→ **Io + Magnific** (già generati i v2 in sessione precedente). Mostrati nella scheda Research→Probe
Data con etichetta "Mutazione/Lifeform" (D1).

### 2.6 BattleGrid e combattimento → **3D/2.5D procedurale (Canvas/WebGL, nessuna libreria)**
→ **Io, a codice.** Opzione 1 (dramma 2D: parallasse, particellari, screen-shake, bloom, sprite
fotoreali riusati da 2.3, Damage Report) consigliata per prima. Three.js reale solo se necessario
(da integrare).

### 2.8 Movimento/animazione orbitale (livello di interattività da mantenere e ampliare) → **Vettoriale SVG/CSS o Canvas, procedurale**
Nell'originale pianeti e satelliti si **muovono sulle loro orbite al passare del tempo**. Vogliamo
**mantenerlo e ampliarlo** per dare senso di vita/interattività. Tutto fattibile **procedurale**, a
peso ~nullo:
- **Orrery animato:** i 38 corpi posizionati per angolo orbitale, che **avanzano** quando scorre il
  tempo di gioco (Advance Hour/Day); Sole pulsante, fascia di asteroidi che ruota lentamente.
- **Navi/sonde in moto:** marker che si spostano **davvero** lungo la traiettoria verso il corpo di
  destinazione, con scia; le sonde dirette a una luna compaiono sul pianeta padre e nel pannello lune.
- **Satellite-chart per pianeta** (come l'originale): lune su anelli che orbitano attorno al pianeta
  selezionato.
- **Rotazione dei corpi** nel rapporto geologico (sfera WebGL) ✅ già fatta.
- Coerente col modello viaggi canonico (posizioni orbitali date-dipendenti, §3.3 di
  `REVISIONE_FEDELTA_100.md`): l'angolo del pianeta che determina l'ETA è lo **stesso** che ne fissa
  la posizione sull'orrery → animazione e meccanica restano allineate.

→ **Io, a codice** (SVG/CSS per le orbite, eventuale Canvas per molti corpi/particelle). Nessuna
immagine pesante, nitido a ogni scala, animato sul tempo di gioco.

### 2.7 Effetti (fumi, scintille, fiamme, esplosioni, nuvole) → **Bitmap spritesheet/WebP animata** o **CSS/SVG**
→ Luci/pulsazioni/scanline/orbite/glow = **CSS/SVG (io)**. Fumi/scintille/fiamme/esplosioni/rotazioni
= spritesheet/GIF leggere generate e integrate (io + generazione).

---

## 3. Cosa posso produrre in AUTONOMIA (adesso, senza nulla da integrare)

- **Tutta la UI vettoriale (SVG) e le animazioni CSS/SVG**: icone, badge, barre, cornici, spie,
  mappa/orrery, scanline, glow, orbite, transizioni. Zero peso, nessun tool esterno.
- **Le scene 3D procedurali a codice**: sfera pianeta WebGL (fatta), BattleGrid olografica, mini-radar.
  Nessuna libreria.
- **Immagini raster fotorealistiche** via **Magnific** (text→image) e **sprite/pixel** via
  **SpriteCook**: fondali settori, hero-render componenti, sprite pianeti/navi, ritratti razze.
- **Post-produzione locale** (Python PIL/numpy, già usata): compressione WebP/JPEG con ricetta
  anti-banding, ridimensionamento Lanczos+unsharp, ricolorazione/duotone, rimozione sfondo, ritaglio,
  vignetta/grana/aberrazione per l'effetto "foto vera", assemblaggio spritesheet, inline base64.
- **Verifica resa** via Playwright (screenshot a deviceScaleFactor 2) a ogni integrazione.

**Serve il tuo contributo (non autonomo):** scelte artistiche definitive (direzione/stile/identità),
approvazione del compromesso peso/qualità sul single-file, licenze di terzi specifici, e "vedere
girare" un eventuale 3D real-time pesante (serve GPU/editor sul tuo PC).

---

## 4. Strumenti che HO GIÀ a disposizione

| Strumento | Cosa fa | Uso per noi | Limiti noti |
|---|---|---|---|
| **Magnific (Freepik)** | generazione immagini (text→image fotoreale), **upscale/espansione**, **modelli 3D** (`models3d_*`: testo/immagine→3D, rig, anima, retexture), **video**, **audio** (musica/sfx/tts), scene 3D, design | fondali, hero-render, ritratti, sprite; potenzialmente 3D/video | sul **piano gratuito** risulta solo **text→image**; upscale/espansione/3D/video erano **a pagamento** → da verificare il piano/credito prima di contarci |
| **SpriteCook** | sprite/pixel art, **tileset**, personaggi + **animazioni**, **UI kit**, export Godot, rimozione sfondo | icone/sprite di gioco, spritesheet, eventuali kit UI | 2D; consuma crediti |
| **Pixelify** | pixelate immagini (resa retro/8-bit) | accenti retrò o versioni a bassa risoluzione, non per il fotoreale | solo effetto pixel, non genera |
| **Strumenti locali** (Python PIL/numpy, Playwright, Bash) | post-produzione, compressione, spritesheet, screenshot, inline | tutta la pipeline di ottimizzazione e integrazione | nessun rendering GPU 3D |
| **Codice browser** (SVG, CSS, Canvas2D, WebGL shader) | UI vettoriale + 3D procedurale a runtime | UI, sfera pianeti, BattleGrid | lo scrivo io, nessun costo |

**Host raggiungibili per asset CC0** (già in allowlist): **kenney.nl** (Space Kit, texture),
**opengameart.org**, **solarsystemscope** (texture pianeti), **upload.wikimedia/commons**. Utili per
modelli/texture gratuiti da pre-renderizzare.

---

## 5. Strumenti da INTEGRARE / COLLEGARE (e per cosa)

| Da integrare | Serve per | Note |
|---|---|---|
| **Credito/piano Magnific a pagamento** | upscale ad alta risoluzione, espansione inquadrature, **generazione 3D** dei componenti, clip video per intro/vittoria | oggi sul free solo text→image; se vuoi i "ruotabili" 3D veri o upscale spinto serve abilitarlo |
| **Three.js (MIT)** in-game | BattleGrid *navigabile* o viste navi in 3D real-time | ~150 KB gzip inline + modelli low-poly; solo se il 2.5D non basta |
| **Blender headless** (installabile qui su Linux) | renderizzare **modelli CC0** (Kenney/altri) in **hero-render** e flipbook, in autonomia e senza piano a pagamento | alternativa gratuita a Magnific-3D per i componenti ruotabili; lo posso installare e scriptare io |
| **Host CC0 fuori allowlist** (Poly Pizza, Quaternius, Sketchfab-CC0, Poly Haven per HDRI/PBR) | più scelta di **modelli 3D** e **texture/HDRI** gratuiti | vanno **abilitati** nella rete della sessione (me li apri tu) |
| **(non serve più) Emulatore Amiga** | catturare la grafica originale | superato: i 136 PNG sono già estratti dall'ADF |

**Raccomandazione sul 3D (onesta):**
1. Restiamo sul **procedurale a codice** (sfera pianeti ✅, BattleGrid) + **pre-render bitmap** per i
   componenti → zero peso libreria, massima compatibilità, costo ~nullo.
2. Per i **componenti ruotabili** fotoreali: prima provo **Magnific text→image** (hero-render statici,
   gratis); se vuoi rotazione vera o coerenza maggiore, **installo Blender headless** e renderizzo
   modelli **CC0** (Kenney) — tutto in autonomia, senza piano a pagamento.
3. **Three.js in-game** e **Magnific 3D/upscale a pagamento** solo se decidi che servono davvero
   (budget peso e credito da valutare insieme).

---

## 6. Ordine proposto (quando torniamo alla grafica, dopo l'atto 1 gestionale)
Hub ✅ → cornice settori → Energia (reference pronta) → resto dei 6 settori → vittoria/sconfitta →
hero-render componenti (propedeutici alla BattleGrid) → BattleGrid drammatica → Sistema Solare/pianeti.
Collegato a `ASSET_DA_GENERARE.md`, `PIANO_3D.md`, `VALUTAZIONI_GRAFICHE.md`, `asset_fondali_strategia`.
