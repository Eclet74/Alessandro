# Piano per le parti 3D — Millennium Beyond

Come riprodurre le sezioni 3D dell'originale (Blitz3D 2006, modelli `Models/*.b3d`) nel nostro
remake **single-file HTML**, con **asset gratuiti** e **peso contenuto**. Documento di progettazione:
nessuna implementazione ancora, serve a decidere la direzione.

---

## 1. Le parti 3D dell'originale — cosa sono e a cosa servono

Dall'inventario (`Models/*.b3d`, screen `base`/`Colony`, `BattleGrid`/`scrBattleGrid`) e da REGOLE.md:

| Sezione 3D | A cosa serve | Interattiva? |
|---|---|---|
| **Vista Base / Colonia (hub)** | Mostra i 7 moduli attorno all'hub; da qui si entra nei settori | Navigazione (clic sui moduli), ma la scena è presentazione |
| **Vista nave / volo** | Durante il viaggio: esterno con finestre e sensori che si chiudono in rotta | Poco: si guarda; azioni = espelli carico, atterra |
| **BattleGrid (combattimento)** | Griglia tattica dove i Fighter-drone combattono da soli contro i Marziani | **No**: "il giocatore guarda, non pilota" (REGOLE §8) |
| **Primo piano corpo celeste** | Rapporto geologico: pianeta che ruota + dati | No: presentazione |
| **Modelli navi** (hangar/roster) | Mostrano le navi costruite/in flotta | No: presentazione |

**Conclusione chiave:** nell'originale il 3D è quasi tutto **presentazione** (lo guardi), non gioco
interattivo. L'unico momento "vivo" è la **BattleGrid**, e anche lì si assiste. Questo ci permette di
riprodurre la *resa* senza un motore 3D pesante.

---

## 2. Vincoli

- **Single-file stand-alone**: ogni asset va inlinato o tenuto leggero (`index.html` oggi ~6,3 MB,
  per lo più audio). Three.js intero inlinato pesa ~600 KB non compresso: da evitare se non serve.
- **Asset gratuiti**: licenze CC0/dominio pubblico. Fonti raggiungibili dalla rete di questa
  sessione: **kenney.nl** (CC0, Space Kit), **opengameart.org** (CC0), più la nostra generazione
  (Magnific/SpriteCook) per i pre-render. Poly Pizza / Quaternius (CC0) non sono nell'allowlist: si
  scaricano altrove o si chiede di abilitarli.
- **Stile** (STILE.md): "base industriale reale + livello dati olografico ciano su nero". Un 3D
  **olografico/wireframe ciano** è perfettamente in linea e costa pochissimo.

---

## 3. Tre approcci possibili

### A — Pre-render in immagine (consigliato per le scene di presentazione)
Renderizzo la scena 3D **una volta** (da modelli CC0 o con la generazione fotorealistica) ed esporto
una **webp statica** o una **micro-clip/webp animata** (rotazione pianeta). A runtime nessun motore 3D.
- **Pro:** peso minimo, massima fedeltà fotorealistica, coerente con la strategia fondali già decisa
  (`asset_fondali_strategia.md`), zero rischio prestazioni.
- **Contro:** non interattivo, angolazioni fisse.
- **Adatto a:** hub base, hangar, rapporto geologico pianeta, viste colonia, navi nel roster.

### B — WebGL real-time con Three.js + modelli low-poly CC0
Una piccola scena Three.js con modelli glTF gratuiti (Kenney Space Kit: un fighter ~5–30 KB).
- **Pro:** vero 3D, telecamera libera, animazione dei droni.
- **Contro:** +~150 KB (gzip) di libreria da inlinare (molto di più non compressa), più i modelli;
  complessità e prestazioni su mobile.
- **Adatto a:** solo se si vuole una BattleGrid "vera" con modelli dettagliati.

### C — WebGL/Canvas procedurale (consigliato per la BattleGrid)
Griglia tattica **olografica** disegnata a codice: piano a griglia ciano, droni come geometrie
semplici (coni/esagoni/sprite), traccianti laser ed esplosioni a particelle. Nessun modello esterno.
- **Pro:** peso quasi nullo (poche KB di codice), **esteticamente in stile** (ologramma ciano su
  nero, RDA/Avatar), nitido a ogni scala, gira ovunque.
- **Contro:** non fotorealistico (ma la BattleGrid *deve* sembrare una plancia tattica, non una foto).
- **Adatto a:** BattleGrid, ed eventualmente una mini-vista "radar 3D" del sistema.

---

## 4. Raccomandazione per scena

| Scena 3D | Approccio consigliato | Perché |
|---|---|---|
| Base / hub | **A** (già abbiamo il render fotorealistico) | Presentazione, fedeltà alta, peso basso |
| Rapporto geologico pianeta | ✅ FATTO — **sfera 3D WebGL** (shader custom, NESSUNA libreria: ~pochi KB), con fallback automatico alla sfera Canvas procedurale dove WebGL manca; Saturno resta su Canvas per conservare gli anelli | Rotazione lenta; riusa le texture di `buildPlanetTex` |
| Hangar / navi roster | **A** — sprite/render delle navi | Statico, riusabile |
| **BattleGrid (combattimento)** | **C** — plancia olografica procedurale | È il momento "vivo"; lo stile tattico ciano la valorizza e pesa nulla |
| Vista volo/viaggio | **A** o **C** leggera (campo stellare + overlay HUD) | Oggi è già coperta da sfondo + HUD |

Risultato: **nessun motore 3D pesante nel file**. Un solo modulo Canvas/WebGL procedurale (~qualche
KB) per la BattleGrid, tutto il resto pre-renderizzato come le altre schermate.

---

## 5. Collegamento con l'audit meccaniche

La BattleGrid è anche la voce **#8** dell'audit (combattimento interattivo vs auto-risolto). Oggi gli
attacchi si risolvono in automatico (`resolveAttack`). Il piano C permette di **mostrare** la
battaglia (droni che intercettano gli incursori, Laser monouso che spara) mantenendo l'esito
calcolato dal motore: fedele all'originale ("si guarda, non si pilota") senza riscrivere la logica.

---

## 6. Prossimi passi proposti

1. **Decidere l'ambito:** solo la BattleGrid (massimo impatto, in stile), oppure anche rotazione
   pianeti e viste navi.
2. ✅ **FATTO — prototipo BattleGrid (approccio C):** overlay `#battle` con canvas procedurale che
   legge l'esito di `resolveAttack` (ondata, Caccia che intercettano, Laser sparati, incursori a
   segno) e lo mette in scena ~3,5s (griglia olografica prospettica, anello scudo, verdetto
   RESPINTO/SFONDAMENTO, pulsante Salta/Esc). Nessuna libreria, peso trascurabile. Agganciato al
   tick del tempo; `battleOn` per attivarlo/disattivarlo (manca il toggle in UI). Da rifinire: resa
   grafica (traccianti Laser, droni più leggibili), opzione per saltarla sempre.
3. Per i pianeti/navi (approccio A): valutare se generare render o usare modelli CC0 (Kenney) resi
   una volta in immagine.
4. Mantenere il vincolo single-file: ogni asset inlinato e compresso; il codice 3D isolato in un
   piccolo modulo attivato solo quando serve.
