# Valutazioni grafiche (backlog) — da decidere, non ancora in lavorazione

Due richieste messe in coda come **valutazioni** il 27/12/2026. Nessuna build finché non scegli.

**Vincolo trasversale:** il gioco è un **singolo file HTML** con asset inline in base64; la build è oggi **~7,1 MB**. Ogni immagine/libreria aggiunta pesa sul file unico. Budget di riferimento proposto: restare sotto ~12–15 MB. Per questo si privilegiano WebP compressi e, dove possibile, pochi asset riusati.

---

## A. Asset fotorealistici dei componenti costruibili

**Richiesta:** recuperare gli asset "intravisti" nelle schermate di Millennium — i **componenti costruibili** che nell'originale appaiono come **3D ruotabili** — preferibilmente a immagini **fotorealistiche** (non necessariamente modelli 3D), più che viste fotorealistiche di pianeti/satelliti.

**Fattibilità:** ✅ alta, ed è **in linea con la pipeline già usata** (generazione fotoreale con Magnific per fondali, flotta, ritratti razze).

**Cosa abbiamo già come riferimento di forma:**
- Il roster oggetti di **Deuteros** (30 item: chassis, drive, derrick, pod, OF frame, ACC/AOC, grapple, AMA, droni, armi…) con gli sprite di riferimento in `Deuteros-Resurrected/SourceMaterials/SpriteSheets/item_*.png`.
- Gli oggetti **di Millennium** nostri (probe, grazer, carrack, waverider, carrier, terraformer…).

**Opzioni per il "ruotabile":**
1. **Hero render statico** per oggetto — una resa fotoreale studio-lit su fondo neutro/trasparente, mostrata in Stores/Production/Service Bay. *Più leggera, consigliata per partire.*
2. **Flipbook 3–4 angoli** (rotazione discreta su click/hover) — peso ×3–4.
3. Rotazione continua vera → richiede 3D (vedi sezione B, stesso vincolo di peso).

**Peso stimato:** ~30 item × WebP ~40–80 KB = ~1,2–2,4 MB inline. Gestibile; eventualmente caricamento differito.

**Raccomandazione:** partire dall'opzione 1 (hero render statico) per gli oggetti più "scenici" (chassis navi, derrick, OF frame, pod), mostrarli nelle schede Production/Stores/Service Bay al posto/accanto ai placeholder attuali. Rotazione (opzione 2) in un secondo momento se piace.

---

## B. BattleGrid più drammatica

**Richiesta:** rendere più drammatica la griglia di combattimento esistente; valutare se usare **veri asset 3D** integrando **librerie gratuite**, senza appesantire troppo il gioco.

**Stato attuale:** `#battle` è un overlay olografico **2D su canvas** (`#bgCanvas`), che mette in scena l'esito di un attacco (titolo, ondate, statistiche, verdetto). È una presentazione, non una battaglia navigabile.

**Opzioni, dalla più leggera alla più pesante:**
1. **Dramma in 2D (nessuna libreria nuova).** Campo stellare in parallasse, particellari per colpi/esplosioni, *screen shake*, bagliori/bloom, timing più cinematografico, sprite navi fotoreali (riuso dall'asset A), audio dedicato. **Costo in KB minimo.** → *Massimo impatto per il peso, consigliata per prima.*
2. **2.5D pseudo-3D.** Sprite fotoreali delle navi con profondità/layer e piccoli movimenti prospettici, sempre canvas 2D. Peso moderato (solo immagini).
3. **3D reale con libreria.** **Three.js** (MIT, gratis) + modelli **low-poly CC0** (es. Kenney Space Kit). Rotazione/camera vere. **Costo:** motore ~0,2–0,6 MB inline + modelli; va tenuto low-poly, poche navi, con attenzione alle prestazioni su mobile.

**Librerie/asset gratuiti utili (host già raggiungibili):** Kenney.nl (modelli/texture CC0), OpenGameArt, three.js via npm, texture pianeti da solarsystemscope.

**Raccomandazione onesta:** fare prima l'**opzione 1** (grande salto di drammaticità a costo quasi nullo, e sfrutta gli asset dell'item A). Valutare il **3D reale (opzione 3)** solo se il 2D non basta, con un budget di peso stretto e modelli low-poly.

---

## Priorità suggerita
Entrambe si incastrano bene **dopo** l'Atto 1 gestionale, ma l'**item A** è propedeutico all'**item B** (gli sprite fotoreali delle navi servono anche alla battaglia). Ordine naturale: **A → B opzione 1 → (eventuale) B opzione 3**.
