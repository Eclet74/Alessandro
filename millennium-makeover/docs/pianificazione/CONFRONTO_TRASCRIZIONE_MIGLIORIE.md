# Confronto trascrizione ↔ nostra interfaccia/dinamica — migliorie possibili

> Passata approfondita della trascrizione gameplay (`M2.2_Gameplay_Transcription.txt`, 8 video)
> confrontata con il nostro `game/index.html`, per individuare migliorie di **interfaccia** e di
> **dinamica di gioco**. Dove dalla trascrizione non è chiaro *come* il giocatore interagisce a
> schermo, c'è un rimando **Video (1–8) + minutaggio** per recuperare i fotogrammi.
> Principio guida: restare fedeli ai contenuti (`feedback_fedelta_originale_100`), ma possiamo
> migliorare ergonomia e leggibilità (pilastro `design_curva_apprendimento` "mai sentirsi perso").

## Confini video (per ritrovare i fotogrammi)
V1 r2–558 · V2 r559–1186 · V3 r1187–1822 · V4 r1823–2454 · V5 r2455–2963 · V6 r2964–3691 ·
V7 r3692–4289 · V8 r4290–4682. (Il minutaggio citato è quello interno al video.)

---

## A. MIGLIORIE DI INTERFACCIA

### A1. I "mi sono dimenticato di…" — il problema n°1 (manca il promemoria)
Il giocatore dimentica in continuazione azioni manuali. Esempi:
- **Accendere il mining** dopo i 50 abitanti: *"I forgot to turn the mine on right after we got to 50
  pop... forgot to click the switch"* [V3 29:05–29:13].
- **Rimettere in coda** una sonda/un laser: [V3 40:25], [V6 43:11], [V7 33:21].
- **Riaccendere il generatore**: *"I forgot... I wish it automatically turned back on"* [V8 31:50–32:05].
- **Scaricare una nave** arrivata / **farla atterrare**: *"forgot to even unload it"* [V4 1:21:35];
  *"I forgot to land this guy, it's been sitting in orbit"* [V3 59:16].
- **Costruire più potenza** / dimenticare l'energia: [V2 50:26].

→ **Nostra situazione**: notifichiamo (advNote) costruzione/ricerca/colonia/deficit ecc., ma **non**:
mining pronto, coda produzione vuota, nave ferma in orbita, carico da scaricare.
→ **Miglioria**: nudge non invadenti (bollettino/advisor):
1. "Colonia X ha raggiunto 50 abitanti: puoi **avviare l'estrazione**" (+ eventuale auto-on opzionale).
2. "Coda di produzione **vuota** su Luna."
3. "Nave <nome> **in orbita, non atterrata**" / "Nave <nome> **carica, pronta a scaricare**."
4. Opzione **auto-restart** del generatore quando torna energia.
*(Il mining resta un toggle fedele; aggiungiamo solo l'avviso e un auto-on opzionale.)*

### A2. Selezione nave: nome vs stiva
*"I wish you could click their names, you have to click the cargo bay rather than the name, weird old
game"* [V4 56:53].
→ **Noi già meglio**: nel roster i nomi sono cliccabili (`shiplink`). Da mantenere; verificare che
apra direttamente il Service Bay.

### A3. Troppi corpi, nomi poco distinguibili
*"there's too many moons out there"* [V2 12:55]; *"I don't know the difference between most of
Jupiter's moons"* [V1 1:07:06].
→ **Miglioria**: nella mappa/lista mostrare icona + mini-stato (sondato/ricercato/colonia) e
abbondanza minerali chiave, così la scelta del bersaglio è informata (oggi la "rail"/orrery mostra poco).

### A4. Feedback di combattimento poco chiaro
*"you can't tell if I win or not; if you see the enemy ship blow up into little pieces..."* [V4 12:12].
→ **Noi già meglio**: la BattleGrid dà esito esplicito (ONDATA/FERMATI/SFONDATI). Da mantenere e
rendere più cinematico (vedi `BATTLEGRID_CINEMATICA.md`).

### A5. Stato risorse/fabbisogno poco leggibile
*"how I don't know what we need for silver or platinum right now"* [V6 12:40]; distribuzione risorse
"random" [V1 49:21].
→ **Miglioria**: pannello risorse con **fabbisogno vs scorta** per minerale e "colli di bottiglia"
evidenziati (es. Argento/Cromo), già suggerito dal giocatore come dato mancante.

### A6. Micro-gestione dei trasporti
*"wish there was a way to auto pick up stuff"* [V6 53:02]; *"we have to distribute it manually"*
[V6 1:18:16]; *"wish I was just transporting Carricks with 1000 tons of ore"* [V4 1:15:28].
→ **Noi già meglio**: trasporto Carrack **automatico** (rari prima) + trasporto manuale ibrido. Da
valorizzare/spiegare nel tutorial.

---

## B. DINAMICA DI GIOCO

### B1. Combattimento a "reaction-timer" (click frenetico)
*"I don't like how there's a timer on clicking the buttons... all down to your mouse reaction speed"*
[V3 55:41–56:05]; *"the only real-time quick-time event you have to [react to]"* [V6 25:54];
~15 s per reagire (REGOLE §8).
→ **Noi già meglio (scelta fatta)**: combattimento **si guarda, non si pilota** (BattleGrid
auto-risolta). Elimina il frustrante QTE dell'originale. **Da mantenere**; semmai renderlo più
cinematico. *(Nota: è una divergenza voluta dall'originale — segnalata.)*

### B2. Ritmo che rallenta a fine partita
*"it would be nice if this got faster over time"* [V6 12:06]; *"the more bases you get the harder...
we have to let 100 days go by"* [V6 43:56]; lunghi **periodi di attesa** [V5 1:01:10]; grazer
*"44 day roundtrip"* [V2 1:00:17].
→ **Nostra situazione**: abbiamo i moltiplicatori di difficoltà (tempo) e `advEvent` (salta
all'evento). → **Miglioria dinamica**: ricerche di **velocità** (viaggio/produzione) più incisive nel
late-game; eventuale **velocità di gioco** regolabile; evitare i "muri d'attesa" con più eventi/obiettivi
intermedi. Da bilanciare con la fedeltà.

### B3. Carico cognitivo / bookkeeping
Il grosso della frustrazione è **gestionale manuale** (A1). → **Miglioria dinamica**: spostare parte
del lavoro ripetitivo su **automazioni opzionali ricercabili** (coerente con la direzione Deuteros:
ACC/AOC auto-cargo — vedi `direzione_evoluzione_deuteros`), lasciando il controllo a chi lo vuole.

### B4. Escalation delle ondate marziane
*"the Martian waves get bigger and bigger, pretty annoying"* [V3 45:51]; *"now they're sending two
ships per wave"* [V2 1:11:51]; finale **240 Fighter**.
→ **Nostra situazione**: ondate +1 fino a 10 (REGOLE §8). → **Miglioria dinamica**: telegrafare
l'escalation (preavviso/radar), così l'attacco non sorprende quando sei lontano dalla base; dare
senso di progressione difensiva (più laser/bunker = meno ansia).

### B5. Colli di bottiglia strategici (Uranio→laser, Cromo→Terraformer, Argento)
*"need 10 per laser"* [V5 1:02:23]; *"get that chromium"* [V6 36:20]; Argento come collo di bottiglia
[V8 7:54].
→ **Noi già fedeli** (Carrack dà priorità ai rari). → **Miglioria**: rendere **visibili** questi colli
di bottiglia nell'UI (A5), così la strategia è leggibile.

### B6. Vaccino / epidemie come ciclo
*"you just have to have the vaccine here, was it consumed? it was consumed, so you want a backup in
each base"* [V6 1:21:51–1:22:39].
→ **Miglioria**: mostrare scorta vaccino per base e avvisare quando manca dove serve.

---

## C. DOVE GIÀ MIGLIORIAMO L'ORIGINALE (non regredire)
- Combattimento auto-risolto (no QTE) [B1]. · Nomi nave cliccabili [A2]. · Trasporto automatico [A6].
- Esito di battaglia esplicito [A4]. · Step Probe→Research reso chiaro. · Avvisi di deficit/costi.
- "Advance to next event" presente. · Difficoltà con moltiplicatori. · Pilastro "mai sentirsi perso".

---

## D. FOTOGRAMMI DA RECUPERARE (interazioni non chiare dalla trascrizione)
Per capire *come* il giocatore interagisce a schermo in questi punti — se decidi di recuperarli:
1. **Attivazione laser orbitale vs lancio caccia** (flusso di click sulla griglia radar):
   **V3 ~57:00–58:00** (orbital laser deployment) e **V7 ~1:03:00–1:04:30** (griglia "TARGETS LOCKED").
2. **Transfer Minerals / Transfer Cargo** (click sulla "cargo bay", non sul nome): **V4 ~56:30–57:10**.
3. **Assegnazione equipaggio (Assign Crew)** in Service Bay: **V8 ~17:40–18:10**; anche **V2 ~1:07:00**.
4. **Interruttore del mining** (dove si clicca per accenderlo dopo i 50 pop): **V3 ~29:00–29:20**.
5. **Riordino coda di produzione** (Units on Order, portare in cima): cercare in **V1 ~17–24** o
   **V4 ~1:19–1:21** (parla di "production ... moved").
6. **Uso/consumo del vaccino** su una colonia: **V6 ~1:21:30–1:22:00**.
7. **Grazer: attivazione del computer in orbita** sulla fascia: **V6 ~15:00–16:00**.
8. **Schermata Database/Log (CTR)** e come si legge il punteggio: **V5 ~1:01:00–1:01:30**.

---

## E. RACCOMANDAZIONI PRIORITIZZATE
1. **Promemoria/nudge anti-dimenticanza** (A1): mining pronto, coda vuota, nave in orbita/da scaricare,
   auto-restart generatore. *Alto impatto, basso rischio, perfettamente in linea con "mai sentirsi perso".*
2. **Pannello risorse con fabbisogno vs scorta e colli di bottiglia** (A5/B5).
3. **Mappa/lista corpi più informativa** (A3): stato + minerali chiave a colpo d'occhio.
4. **Telegrafare l'escalation delle ondate** (B4).
5. **Automazioni opzionali ricercabili** per il bookkeeping dei trasporti (B3, direzione Deuteros).
6. **Ritmo late-game** (B2): ricerche di velocità più incisive / velocità di gioco, senza tradire la fedeltà.

## F. Collegamenti
Codice: `game/index.html` (advNote, `mining`, `advEvent`, `fleetRoster`). Fonti: trascrizione +
`docs/REGOLE.md`. Correlati: `BATTLEGRID_CINEMATICA.md`, `GESTIONE_VEICOLI_FEDELE.md`,
memoria `design_curva_apprendimento`, `direzione_evoluzione_deuteros`, `feedback_fedelta_originale_100`.
