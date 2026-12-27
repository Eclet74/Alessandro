# Referto di bilanciamento — partita autonoma (Normale)

> Esito di una **partita giocata in autonomia** da uno script headless (Playwright)
> che pilota il gioco a livello **Normale** con euristiche sensate: gestione
> energia, coda di ricerca completa, addestramento team, difesa (Caccia/Bunker),
> avanzamento tempo a passi di 24h. Scopo: verificare che le meccaniche girino,
> che non ci siano logiche che rompono la partita, e raccogliere numeri di
> bilanciamento. Nessuna modifica al gioco: solo osservazione.

Data: 2026-12-27 · Build: Tappa 1b · File dati: `scratchpad/autoplay_result.json`.

---

## 1. Esito in breve

- ✅ **Nessun crash, nessun errore di console** in ~332 giorni simulati.
- ✅ **Nessun deadlock energetico**: la catena generatori regge, l'energia
  resta ampiamente positiva (anzi, **troppo**: vedi §3).
- ✅ Produzione, ricerca, addestramento team, attacchi: tutto avanza senza
  bloccarsi.
- ❌ **La partita è PERSA al giorno 332 per MORALE → 0**, pur con salute 100,
  energia enorme, tutte le 12 ricerche completate, 10 Caccia e Bunker attivi.

Il risultato è prezioso: **esiste un timer di sconfitta nascosto** che colpisce
anche un giocatore che fa "tutto giusto" sul piano economico/difensivo.

---

## 2. Il problema principale: il morale cala senza contromisure chiare

### Come funziona (dal codice)

- Ogni **attacco marziano che sfonda** toglie morale: `through × 4` (`ATK_MOR=4`).
  Ma i Caccia sono difesa permanente: con **Caccia ≥ ampiezza dell'ondata**
  (cap 10) gli incursori **non passano più** (`through=0`) → da lì gli attacchi
  **non tolgono più morale**. Questo funziona correttamente.
- Il vero drenaggio dopo quel punto è l'**evento casuale SABOTAGGIO**:
  `morale −= round(5 × prog)` ad ogni occorrenza. Il pool eventi è
  `['sabotage','sabotage', (+epidemic se il Vaccino non è ancora fatto), (+signal se ci sono sonde in volo)]`:
  una volta ricercato il **Vaccino**, l'epidemia esce dal pool e **quasi ogni
  evento è un sabotaggio**.
- L'intervallo tra eventi **si accorcia nel tempo** (`eventGap`) e l'intensità
  (`prog`) **cresce** → i sabotaggi diventano più frequenti e più dolorosi.
- Il **recupero** del morale è minimo: **+0,1 al giorno** (solo senza deficit).

### Conseguenza

Dopo che le difese sono complete (≈ giorno 120 nel test), il morale **non ha
più modo di risalire**: scende da ~78 a **0** in ~210 giorni (≈ −0,35/giorno
netto), e la partita è persa al **giorno 332** senza che il giocatore possa fare
nulla di evidente per impedirlo. Il Vaccino, oltretutto, **peggiora** la curva
del morale (toglie l'epidemia dal pool lasciando solo sabotaggi).

### Perché è un problema di design

1. Contraddice il principio **"mai sentirsi perso"**: si perde per un timer
   invisibile, senza una contromisura chiara. L'unico vero "stop" al morale
   sarebbe **conquistare Marte** (fine attacchi) — ma il sabotaggio continua
   comunque, e non c'è un consiglio che spieghi la dinamica.
2. Penalizza lo stile "prudente" (consolida, poi espandi) che è proprio quello
   che un neofita adotta mentre impara: **turtle = sconfitta garantita**.

### Proposte di ritocco (da valutare)

- **Dare una leva anti-sabotaggio**: p.es. morale che **recupera più in fretta**
  quando salute/energia sono ok (es. +0,4–0,6/giorno), oppure una struttura/
  ricerca "Sicurezza/Controspionaggio" che riduce frequenza o danno dei
  sabotaggi, o il **Bunker/colonie** che danno un bonus morale.
- **Bilanciare il pool eventi**: dopo il Vaccino, non lasciare che il sabotaggio
  diventi quasi-unico; introdurre anche eventi neutri/positivi, o ridurre
  `prog`/frequenza.
- **Rendere esplicita la dinamica**: SOLACORE e PROSSIMO PASSO dovrebbero
  avvisare quando il morale è in calo strutturale e indicare la contromisura
  (difese complete + espansione verso Marte), così il giocatore non resta al
  buio (legame con [[design-curva-apprendimento]]).

---

## 3. Altre osservazioni di bilanciamento

- **Energia troppo abbondante.** Lo script ha costruito tutti i 10 generatori
  arrivando a **~100.000 kW** di saldo: i generatori costano pochissimo
  (Al/Si a due cifre) e si costruiscono in fretta rispetto alla domanda. La
  tensione energetica (uno dei cuori di Millennium) **svanisce presto**: forse
  i costi/tempi dei generatori alti andrebbero rivisti, o la domanda alzata.
- **Instabilità Mk III**: non ha morso nel test (le riserve Al/Si erano ampie
  grazie alle miniere). Con risorse scarse sarebbe più sentita.
- **Scorte lunari in accumulo** (Ti ~6500, Si ~4350 a fine run) senza sbocco:
  mancando l'uso (navi grandi, S.I.O.S., Terraformer richiedono minerali rari
  che sulla Luna non ci sono), l'economia lunare **satura**. È il segnale che
  il gioco **spinge verso lo spazio** — ma vedi §4.
- **Team**: lo script ha riempito solo il team Ricerca (bacino reclute = 40,
  esaurito lì). Con il bacino fisso a 40 il bonus massimo è modesto; quando il
  bacino crescerà (tappe successive) il peso dei team andrà ribilanciato.

---

## 4. Punto aperto critico: la partita è vincibile *in tempo*?

Lo script ha giocato **l'apertura economica/difensiva ma non il gioco spaziale**
(sonde → analisi → colonie → minerali rari → Fleet Carrier → conquista di Marte
→ Terraformer → consegna sulla Terra). La vittoria passa tutta da lì.

Il dubbio di bilanciamento, alla luce del timer-morale (~330 giorni su Normale):

- il **Fleet Carrier** da solo costa **60 giorni** di costruzione + **400
  Argento** (solo da colonie) + 2000 Fe + 900 Ti;
- prima servono: ricerca navi, sonde, analisi, **S.I.O.S.** (30 giorni), viaggi,
  colonie che producano Argento, Carrack per il trasporto;
- poi Terraformer (45 giorni, **Cromo** da Tritone) e consegna.

Sommato, **sembra molto difficile rientrare entro il collasso del morale** a
~330 giorni. **Va verificato** con una seconda partita autonoma che giochi
davvero il percorso spaziale: è la prossima misura da fare. Se confermato, il
timer-morale va allentato (vedi §2) o la via alla vittoria accorciata.

---

## 5. Varietà e rigiocabilità: stato degli elementi casuali

Verifica diretta nel codice sulla domanda "ci sono variabili random per
partita?".

**Casuale PER PARTITA (rigiocabilità strategica): assente.**
- **Scorte iniziali** `seedStock()`: **fisse per difficoltà**, non casuali.
  Normale = `Al 30 · Si 30 · Fe 20 · Ti 12`; Difficile = 0; Facile = ×1,6.
  → la "**risorsa a caso disponibile a inizio partita**" che desideri **non è
  implementata**.
- **Posizione del Cromo e degli altri minerali**: **fissa** (`BODYDATA`), non
  randomizzata. Il Cromo è sempre su Tritone. → contrariamente a quanto descrive
  `docs/REGOLE.md` §2/§12 per l'originale ("posizione Cromo casuale in
  Normal/Expert"), nella build **non è casuale**.

**Casuale DURANTE la partita (varietà tattica): presente ma limitata.**
- Quale evento casuale scatta (sabotaggio/epidemia/segnale), con tempi variabili.
- Colpi del Laser (3–10), probabilità che un incursore distrugga un generatore
  (50% senza Bunker), istante di cedimento del Mk III (3–6 giorni), ritardo
  rientro sonde, minerale colpito dal sabotaggio.

**Conclusione.** Hai ragione: **senza random strategico per partita, ogni
partita a un dato livello si affronta e si risolve con lo stesso approccio** una
volta capito il percorso. La leva di rigiocabilità (risorsa iniziale casuale,
posizioni dei minerali rari casuali — soprattutto il Cromo) è **descritta nei
docs ma non nel gioco**: è una feature da implementare, idealmente graduata per
livello (Facile: tutto noto/fisso; Normale: Cromo casuale; Difficile: tutti i
rari casuali), così la curva di apprendimento resta gentile all'inizio e la
rigiocabilità cresce con la difficoltà.

---

## 6. Prossime misure consigliate

1. **Seconda partita autonoma che gioca lo spazio** (sonde→colonie→Marte→
   Terraformer) per stabilire se la vittoria è raggiungibile entro il
   timer-morale su Normale. *(Priorità alta: decide se §2 è un bug o una
   feature troppo severa.)*
2. **Ritocco morale/sabotaggio** (§2) per non punire lo stile prudente e non
   violare il "mai perso".
3. **Random strategico per partita** (§5) come leva di rigiocabilità per livello.
4. **Revisione economia energetica** (§3): rendere la tensione energetica
   duratura.

*Referto generato da una partita simulata; i numeri possono variare tra partite
per via degli eventi casuali. Il file `autoplay_result.json` contiene la
cronologia completa.*

---

## Addendum 2026-12-27 — Seconda partita autonoma: la VIA SPAZIALE (Normale)

Secondo autoplay (`scratchpad/autoplay_space3.js`) con un pilota che persegue
esplicitamente la **catena di vittoria**: difesa → esplorazione → colonie →
Cromo da Tritone → Terraformer → conquista di Marte → consegna → terraformazione.

**ESITO: VITTORIA al giorno ~634** (Normale, salute finale 100). La catena
completa funziona end-to-end, nessuna logica rotta. Milestone registrate:

| Evento | Giorno |
|---|---|
| Fascia di asteroidi minata (Cu/Pt per le S.I.O.S.) | 157 |
| Colonia Miranda (Argento) | 242 |
| Colonia Titano (Argento) | 279 |
| **Marte conquistato** (fine attacchi) | 407 |
| Colonia Tritone (**Cromo**) | 527 |
| Terraformer costruito | 555 |
| Terraformer consegnato + terraformazione avviata | 600 |
| **Terra terraformata — vittoria** | ~634 |

### Osservazioni critiche

1. **Il morale è il vero collo di bottiglia, non la salute.** Con difesa
   adeguata la salute è rimasta a **100 per tutta la partita**, ma il morale è
   sceso da 100 a **25** (minimi 25–33 nel finale): la vittoria è arrivata **al
   limite**. Un giocatore meno ottimale perderebbe per morale prima di vincere.
2. **Il sabotaggio da solo erode il morale anche a pericoli spenti.** Dopo la
   conquista di Marte (giorno 407) gli attacchi cessano, eppure il morale cala
   ancora di **~38 punti in ~227 giorni** per soli eventi di sabotaggio, contro
   un recupero di appena +0,25/giorno. Conferma il findings del referto
   principale: la clessidra morale/sabotaggio è la difficoltà dominante.
3. **Partita molto lunga (~634 giorni) e Cromo tardivo.** Tritone (unica fonte
   di Cromo per il Terraformer) è a 150 giorni di viaggio-sonda ed è stato
   colonizzato solo al giorno 527. Il percorso è lungo soprattutto per i
   colli di bottiglia **Argento** (2 Fleet Carrier = 800 Ag dalle colonie) e
   **Ferro** (Fleet Carrier 2000 Fe l'uno, estratti quasi solo dalla Luna).
4. **Regola dura "base persa".** Un'ondata ≥5 che colpisce **senza alcuna
   difesa** (0 Caccia e 0 Laser) fa perdere la base all'istante
   (`overReason='mars'`): la difesa minima precoce è obbligatoria.

### Raccomandazioni (confermano/affinano il referto principale)
- **Ritoccare morale/sabotaggio** (priorità): recupero morale più sensibile,
  tetto al calo da sabotaggio, o leva anti-sabotaggio ricercabile/costruibile,
  così che la via lunga non sia condannata dal solo logoramento morale.
- **Accorciare/variare il pacing del Cromo** (es. una 2ª fonte di Cromo più
  vicina, o Tritone meno lontano) per non rendere obbligatoria una singola
  colonia a 150 giorni.
- **Alleggerire il collo Argento/Ferro dei Fleet Carrier**, oppure giustificarlo
  con contenuto (è anche una scelta strategica interessante).

*Pilota non perfettamente ottimale (ha colonizzato Tritone per ultimo); un
gioco umano ottimale potrebbe vincere prima (~450–500 gg), ma affronterebbe
comunque la stessa clessidra morale.*

---

## Addendum 2026-12-27 (2) — Pacing: il gioco si auto-accelera già (leve fedeli)

Dopo il ritocco morale, terza misura sul pacing. Scoperta: i due autoplay
precedenti **ignoravano due acceleratori già presenti e fedeli**:
- **Waverider** dimezza il viaggio di ogni sonda (Tritone 150→75 giorni). Va
  ricercato *prima* di lanciare le sonde a lungo raggio.
- **Addestramento team** Ricerca/Produzione (`teamSpeed`): fino a −50% sui
  tempi di ricerca/costruzione; col bacino reclute finito (40) vale ~−25%.

Rimisura con un pilota che usa entrambi (Normale): **vittoria al giorno 591**
(da 661, −70 gg) e **morale finale 93, minimo ~61** — pacing e morale
entrambi migliori **senza cambiare alcun valore canonico**. Tappe anticipate
(asteroidi g124, Titano g199, Marte g473); Cromo abbondante a fine partita.

### Conclusione
L'arco lungo (~600 gg) è **fedele** a un 4X paziente, e il gioco **premia già
il gioco esperto** con leve canoniche. Il vero divario è di **guida**: chi non
scopre «Waverider prima delle sonde lunghe» e «addestra i team» subisce l'arco
lento e stressato sul morale. Due strade (la seconda è una deviazione dalle
fonti e richiede ok esplicito, cfr. D6):
- **A (fedele, consigliata):** nessun valore cambiato; SOLACORE/tutor guidano
  verso gli acceleratori al momento giusto (addestra i team presto; ricerca
  Waverider prima di una sonda a lungo raggio). Rafforza il pilastro «mai
  sentirsi perso».
- **B (deviazione, richiede ok):** accorciare davvero l'arco cambiando valori
  canonici — es. 2ª fonte di Cromo più vicina, o costo Argento/Ferro dei Fleet
  Carrier ridotto, o viaggi/sonde più rapidi. Ogni scelta è una deviazione
  documentata dalle fonti.

---

## Addendum — Distribuzione minerali casuale per partita (27/12/2026)

Ripristinato il comportamento dell'originale previsto da REGOLE.md §2: la
posizione dei minerali non è più fissa. In **Normale** il **Cromo** (minerale
che sblocca il Terraformer, quindi la vittoria) finisce in posizione casuale su
una **luna colonizzabile** a ogni partita; gli altri minerali restano fissi. In
**Difficile** i profili minerali sono permutati tra tutti i corpi colonizzabili.
In **Facile** la distribuzione resta canonica (Cromo su Tritone, nota).

Le **quantità canoniche dai CSV non cambiano**: si sposta solo *dove* si trovano
i depositi (nessuna deviazione da D6). Il Cromo cade sempre su una luna, come
nell'originale, garantendo che la partita resti vincibile.

Impatto sul bilanciamento: la **distanza del Cromo** ora varia a ogni partita
(da una luna di Marte/Giove vicina a una di Nettuno/Plutone lontana), quindi la
lunghezza effettiva della fase «caccia al Cromo» cambia di partita in partita.
Questo introduce variabilità di difficoltà e valore di rigiocabilità senza
toccare i valori canonici — complementare alle leve di accelerazione fedeli
(Waverider, addestramento team) già presenti. Il layout è salvato nella partita
(reload-safe).
