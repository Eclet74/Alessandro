# Revisione fedeltà 100% — piano maestro

Obiettivo (richiesta utente 2/1/2027): rivedere il remake perché **meccaniche, modalità di gioco e
sezioni corrispondano al 100% all'originale** Millennium 2.2, ora che disponiamo del **codice
decompilato** del disco Amiga (vedi sotto). Documento di lavoro: elenca i divari reali, li risolve coi
valori canonici, segnala le decisioni che richiedono il tuo ok ed esegue a tappe con verifica.

Legenda: ✅ già fedele · 🔧 da correggere (valore canonico certo) · 🟡 decisione tua · ⚠️ invasivo.

---

## 0. Ambito e principi (da confermare)

Dalle note di progetto concordate con te, "fedeltà 100%" finora significa:
- **Contenuti + meccaniche** identici all'originale, ma **nella nostra interfaccia moderna HD**
  (niente doppia barra / barra icone retrò). *→ Confermi che la UI resta la nostra e NON si clona
  quella Amiga?* (se vuoi anche la UI identica all'originale, cambia radicalmente il lavoro).
- Progetto evolve **verso Deuteros** (atto 2): le meccaniche si possono **approfondire/aggiungere**,
  non sostituire; i **contenuti** di Millennium restano protetti.
- Pilastro **curva di apprendimento** ("facile iniziare, difficile padroneggiare, mai perso"):
  ogni meccanica resa più fedele va introdotta senza travolgere il giocatore.

Questa revisione tratta quindi la **fedeltà di meccaniche/numeri**; la UI resta la nostra.

---

## 1. La fonte canonica (nuova, definitiva)

Dall'ADF Amiga (crack Razor) hai estratto il **programma decompilato** (68000 → C), il disassemblato
completo, la **tabella di produzione reale** (23 oggetti), i **tempi** canonici, le **meccaniche**
(motore del tempo, energia, popolazione, viaggi) e **tutte le 419 stringhe** di testo. Questo
**scioglie i dubbi** rimasti e risolve le divergenze D6.

> ⚠️ **Copyright:** grafica, musica, codice decompilato e testi originali sono materiale Electric
> Dreams ("solo studio personale, non ridistribuire, non in repository pubblici"). **NON li committo
> nel repo.** Uso solo i **valori/fatti** (tempi, costi, output, regole) per correggere i nostri dati,
> che sono rielaborazioni nostre. I dump restano in locale sul tuo PC.

---

## 2. Correzioni dati CERTE (valori canonici dal codice) — 🔧

Queste non sono opinioni: sono i numeri reali del gioco. Propongo di applicarle (con tua conferma in
blocco, perché alcune toccano il bilanciamento).

### 2.1 Divergenze D6 — RISOLTE
| Elemento | Nostro dato | Canonico (codice) | Azione |
|---|---|---|---|
| Probe massa | 6 | **6** | ok (il "25" a schermo era il Grazer letto male) |
| Probe energia build | 50 | **50** | ok (il "200" era il Grazer) |
| Probe tempo | 4d15h | **5g 4h** (prod) / 5g 2h (ric) | 🔧 allungare |
| SolaGen Mk I tempo | 4d | **4g 11h** / 4g 10h | 🔧 allungare |

### 2.2 Tempi di costruzione (tutta la tabella) — 🔧 ⚠️bilanciamento
Formula canonica dal codice: **ore_produzione = ⌈25600 / velocità⌉**, **ore_ricerca = ⌈25344 /
velocità⌉**; la "velocità" è un dato fisso per oggetto (NON cambia con la difficoltà). I **nostri
tempi del remake sono ~10% più corti** per quasi tutto, e **Vaccine/Terraformer sono proprio diversi**
(Terraformer reale **66g**, nostro 45g; Vaccine reale 11g, nostro ~15g). Adottarli allunga la partita
~10% e va ritarato con l'endgame Difficile già calibrato (Marte~900 → vittoria~1293).
→ 🟡 **Decisione:** passare ai tempi canonici esatti (consigliato per il 100%) e poi ritarare
l'endgame, oppure tenere i tempi attuali "arrotondati".

### 2.3 Potenza dei SolaGen — 🔧
Output reali (base, alla Luna): Mk I **100** · II 230 · III 460 · IV 940 · V 1875 · VI 3750 · VII 7500
· VIII 15000 · IX **30000** · X **35010** kW. Il nostro `solagen_potenza.csv` ha **Mk IX = 35000**
(sbagliato, va **30000**). → 🔧 correggere Mk IX.

### 2.4 Massa SolaGen Mk V — 🔧
Canonico **70** t; nostro CSV "**60\***" (marcato incerto). → 🔧 mettere 70.

### 2.5 "Power" = consumo del cantiere, non output — 🔧verifica
Nel record la colonna +26 ("Power") è l'**energia che il cantiere assorbe mentre costruisce**
l'oggetto, **non** l'energia prodotta. Per i SolaGen vale lo stesso (il "3 kW" del Mk I è quanto costa
costruirlo, non quanto genera: l'output è la tabella 2.3). → 🔧 **verificare nel nostro codice** che
non confondiamo le due cose (che l'energia di build sia un *costo* durante la produzione e l'output
del generatore venga dalla tabella potenza).

### 2.6 Cromo sul corpo giusto — 🔧
Canonico: il Cromo (per il Terraformer, 220) è su **Tritone** (luna di Nettuno) e Terra. Ora che il
SYSTEM ha le 38 lune, il Cromo va messo su **Tritone**, non su Urano/Nettuno generici. → 🔧 allineare
`BODYDATA`.

### 2.7 Juggernaut e Metano mancanti nei nostri dati — 🔧
`produzione.csv` nostro **non ha il Juggernaut** (canonico: massa 20000, energia 200, velocità 48) né
la colonna **Metano** (minerale canonico). → 🔧 completare i dati.

---

## 3. Meccaniche da rendere fedeli (dal motore decompilato)

### 3.1 Motore del tempo — 🟡
Canonico: crescita a **virgola fissa** `incremento = (velocità×moltiplicatore + resto) / 256`;
"**Avanza giorno**" = **un solo scatto ×24**, non 24 scatti orari (quindi non equivalgono). Verificare
che il nostro tick segua questa logica (impatta su quando le cose "finiscono" e su alcuni eventi solo
giornalieri).

### 3.2 Step di Ricerca sonda (Probe → Ricerca → Colonia) — 🟡
Canonico: l'arrivo della sonda **non** rivela subito tutto; il corpo va poi **ricercato** (0=non
disp., 1=parte dall'1%, 100=completa). Oggi da noi l'arrivo rivela subito risorse/abitabilità
(semplificazione accettata). → Reintrodurre lo step di ricerca dedicato (coerente con D2 "verde =
pre-scansione" e col pannello Research→Probe Data).

### 3.3 Viaggi fedeli — 🟡 ⚠️
Canonico: **dentro lo stesso sistema** ore = |posA − posB| con tabelle per-luna (Terra→Luna **83h**);
**tra pianeti** distanza in linea retta tra le **posizioni orbitali correnti** → il viaggio **dipende
dalla data**; **Waverider a velocità doppia**. Oggi usiamo **giorni fissi per corpo**. Adottare il
modello canonico è fedele ma invasivo (ETA variabili). → 🟡 decidere se adottarlo ora o tenerlo in
"atto 2".

### 3.4 Popolazione ed estrazione per-colonia — 🟡 (era semplificazione rimandata #3)
Canonico: tetto **2000** (o **Nodule×100**); crescita a velocità/resto; **estrazione solo con ≥50
persone**; **produzione si ferma con <7 persone** o energia insufficiente; ogni minerale estrae a
**velocità/4**, tetto 50.000. Oggi le colonie estraggono senza modello di popolazione individuale.
→ 🟡 modellare la popolazione per colonia (riapre una semplificazione che avevi lasciato lì).

### 3.5 Limiti canonici al completamento — 🔧
Orbital Laser **max 16**, Fighter **max 100**, Nodule **max 6** (+100 pop ciascuno), Vaccine/
Terraformer **max 50**, SolaGen **max 40/modello**, **hangar 8 posti**. → Allineare i tetti.

### 3.6 Cargo / equipaggio navi — 🔧 (collegato a `GESTIONE_VEICOLI_FEDELE.md`)
Grazer **250 t** (crew 4), Waverider **50 t** (10), Carrack **1000 t** (80), Probe 0. → Allineare
`SHIP_CAP`/`SHIP_CREW`.

### 3.7 Albero di ricerca multi-livello — 🟡 (era semplificazione rimandata #1) ⚠️
L'originale ha molte ricerche multi-livello con bonus % (NanoSyphon, Assembler, OreRefine, NoMiss,
scudi, inerzia…). Il nostro è ridotto a ~12 voci. → 🟡 espandere (invasivo; si sposa bene con l'atto
Deuteros che ha ACC/AOC ricercabili).

### 3.8 Propagazione epidemia — 🟡 (era semplificazione rimandata #2)
Canonico: si propaga via **navi in arrivo** (da Leda); da noi è un focolaio lunare semplice. → 🟡
modellare la propagazione per navi.

### 3.9 Evento casuale giornaliero sui Grazer — 🔧
Canonico: ogni giorno il gioco può assegnare a un Grazer attivo un evento casuale (1–16). Da noi manca.
→ aggiungere (completa il sottosistema Grazer).

### 3.10 Finale drammatico — 🟡 (audit #7, narrativo)
Canonico: dopo Marte+Terraformer, **armata di 240 Fighter**, colonie che dichiarano **indipendenza**
una a una, poi vittoria (SFX `Independance.mp3` già presente, inutilizzato). → 🟡 implementare la
sequenza finale.

### 3.11 Fighter iniziali — 🟡
Canonico (Normale): si parte con **5 Fighter** già pronti; da noi 0. → 🟡 piccola aggiunta.

---

## 4. Modalità di gioco e sezioni — verifica di struttura

Le 419 stringhe confermano la struttura canonica, da riscontrare con le nostre sezioni (tenendo la
nostra UI):
- **7 stazioni** (Life Support, Energy, Defence, Resource, Research, Production, Flight Bays) ✅
- **Database / Bulletin Board / Craft Roster / Log / File Access / Zoom / Advance Hour/Day**: da noi
  integrate nei pannelli (D4). Da verificare che **tutte le funzioni** esistano (es. il **Bulletin
  Board** come feed eventi, il **Log/C.T.R.** ✅, la gestione **File Access** = salva/carica).
- **Gestione veicoli fedele** (Flight Bays 8 dock, Assign Crew, LAUNCH FLEET/AUTO LAND, Transfer
  Cargo minerali+equipaggiamento): è il sottosistema mappato in `GESTIONE_VEICOLI_FEDELE.md` (da
  implementare). Ora abbiamo anche le **stringhe esatte** di ogni flusso.
- **Quarantena / Martian Flu / Medical Supplies / Vaccine**: stringhe canoniche disponibili → rendere
  fedele il ciclo vaccino/quarantena (#6 dei frame).

---

## 5. Aspetti "frustranti" del giocatore (dalla trascrizione) — da migliorare senza tradire la fedeltà

Raccolti in `CONFRONTO_TRASCRIZIONE_MIGLIORIE.md` dalla partita trascritta. Per ognuno, la leva di
miglioramento che **non** viola l'originale (aiuti/feedback, non cambio di regole):
1. **Estrazione da riattivare a mano su ogni colonia** → nudge "Colonia X pronta a minare: ATTIVA"
   (l'interruttore resta, aggiungiamo il promemoria).
2. **Coda di produzione** poco gestibile → feedback su coda vuota / riordino chiaro.
3. **Scarico/atterraggio dimenticati** → promemoria "nave in orbita con carico da scaricare".
4. **Click nome-nave vs baia cargo** (ambiguità) → la nostra UI a colonne è già più chiara; rifinire.
5. **Troppe lune / disorientamento mappa** → navigazione per pianeta-padre + pannello lune (D3 orrery).
6. **Feedback di combattimento poco chiaro** → **Damage Report** (cosa hai perso davvero) + BattleGrid
   più leggibile (vedi `BATTLEGRID_CINEMATICA.md`).
7. **Bisogno-vs-scorta risorse** non evidente → indicatori richiesta/scorta per minerale.
Tutti questi sono **aiuti alla leggibilità**, coerenti col pilastro "mai perso" e con la fedeltà
(non cambiano le meccaniche, le rendono comprensibili).

---

## 6. Decisioni che servono da te (prima di eseguire)

| # | Decisione | Opzioni |
|---|---|---|
| A | **UI** | Teniamo la nostra moderna (come da note) ✅ / vuoi clonare quella Amiga ❌ |
| B | **Tempi canonici** (2.2) | Adotto esatti + ritaro endgame / tengo gli attuali |
| C | **Modello viaggi** (3.3) | Canonico data-dipendente ora / rimando all'atto 2 |
| D | **Popolazione per-colonia** (3.4) | Modello ora / resta semplificato |
| E | **Albero ricerca multi-livello** (3.7) | Espando ora / rimando (si lega a Deuteros) |
| F | **Propagazione epidemia** (3.8) | Modello ora / resta semplificato |
| G | **Finale drammatico** (3.10) | Implemento ora / più avanti |
| H | **Correzioni dati certe** (2.x, 3.5, 3.6, 3.9, 3.11) | Applico in blocco (consigliato) |

Le **correzioni dati certe** (riga H) le consiglio subito: sono i numeri reali e a basso rischio. Le
meccaniche invasive (B–G) le faccio una alla volta, con verifica, nell'ordine che scegli.

---

## 7. Esecuzione a tappe (proposta, con verifica a ciascuna)

1. **Dati canonici certi** (§2 + §3.5/3.6/3.9/3.11): produzione, tempi, potenze, tetti, cargo/crew,
   Cromo→Tritone, Juggernaut/Metano, evento Grazer, 5 Fighter iniziali. `chk.js` + Playwright.
2. **Step Ricerca sonda** (§3.2) fedele.
3. **Gestione veicoli fedele** (§4 + `GESTIONE_VEICOLI_FEDELE.md`): Flight Bays, Assign Crew, LAUNCH/
   AUTO LAND, Transfer cargo+equip, ciclo vaccino/quarantena.
4. **Meccaniche invasive scelte** (B–G sopra): una per tappa, con ritaratura bilanciamento.
5. **Aspetti frustranti** (§5): aiuti/feedback, integrati lungo le tappe pertinenti.
6. Build single-file + commit + push + invio a ogni tappa.

Ogni tappa: verifico il valore attuale nel codice, applico il canonico, `node chk.js` ("nessun errore
di parsing"), render Playwright (0 errori console), e ti segnalo ogni ulteriore deviazione che emerge
invece di correggerla in silenzio.

---

## 8. Collegamenti
- Dati canonici (locali, non nel repo): tabella produzione, tempi, `MECCANICHE.md` del codice.
- `AUDIT_MECCANICHE.md` (stato fedeltà attuale), `divergenze_dati.md` (D6, ora risolte),
  `GESTIONE_VEICOLI_FEDELE.md`, `CONFRONTO_TRASCRIZIONE_MIGLIORIE.md`, `BATTLEGRID_CINEMATICA.md`,
  `PIANO_DEUTEROS.md`, `DATI_DEUTEROS_RESURRECTED.md`, `REGOLE.md`.
