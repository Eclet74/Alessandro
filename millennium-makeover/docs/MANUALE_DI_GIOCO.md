# Millennium Beyond — Manuale di gioco

> Guida completa al gioco, con esempi concreti. Descrive la build attuale di
> *Millennium Beyond* (remake fedele di Millennium 2.2 in evoluzione verso le
> meccaniche di Deuteros). I numeri citati sono quelli realmente cablati nel
> gioco (`game/index.html`): generatori, catalogo di produzione, albero di
> ricerca. Dove il gioco evolve a tappe, è segnalato.

Indice:
1. [Cos'è e come si vince](#1-cosè-e-come-si-vince)
2. [L'interfaccia: i settori della Base Lunare](#2-linterfaccia-i-settori-della-base-lunare)
3. [Energia](#3-energia)
4. [Risorse e minerali](#4-risorse-e-minerali)
5. [Produzione](#5-produzione)
6. [Ricerca](#6-ricerca)
7. [Personale & Team](#7-personale--team)
8. [Spazio e colonie](#8-spazio-e-colonie)
9. [Difesa e combattimento](#9-difesa-e-combattimento)
10. [La via della vittoria, passo per passo](#10-la-via-della-vittoria-passo-per-passo)
11. [Modalità di difficoltà](#11-modalità-di-difficoltà)
12. [SOLACORE, log e bollettino](#12-solacore-log-e-bollettino)
13. [Consigli di strategia](#13-consigli-di-strategia)
14. [Curva di apprendimento: non restare mai perso](#14-curva-di-apprendimento-non-restare-mai-perso)

---

## 1. Cos'è e come si vince

Nel 2200 un asteroide ha distrutto la Terra. Comandi la **Base Lunare 1**,
l'ultimo avamposto umano. Hai due compiti intrecciati:

1. **Sopravvivere** agli attacchi dei Marziani;
2. **Riconquistare la Terra**: ricercare e costruire il **Terraformer**,
   portarlo sulla Terra con un Carrier (viaggio di sola andata) e portare la
   terraformazione al **100%**. A quel punto la Terra torna abitabile e **vinci**.

La partita è un **gestionale a tempo**: non ci sono turni fissi, sei tu a far
avanzare l'orologio quando vuoi (pulsanti **+1 H**, **+6 H**, **+1 GG**,
**EVENTO**). Tutto ciò che è in coda — produzione, ricerca, addestramento,
viaggi delle navi, estrazione — avanza mentre il tempo scorre.

**Condizione di sconfitta principale:** se l'energia va in **deficit**
(produzione < domanda), la base va a batteria d'emergenza, **salute e morale
calano** e, se non rientri, si arriva alla sconfitta.

---

## 2. L'interfaccia: i settori della Base Lunare

In alto trovi sempre: **TEMPO DI MISSIONE** (giorno e ora), **ENERGIA** (saldo
in kW), **POPOLAZIONE**, **TERRAFORM** (%), **MODE** (difficoltà), lo stato
generale (NOMINALE / CRITICO) e il selettore lingua **IT / EN**.

In basso la barra dei settori:

| Settore | A cosa serve |
|---|---|
| **BASE** | panoramica/hub: stato sintetico di tutti i moduli |
| **ENERGIA** | accendi/costruisci i generatori SolaGen; vedi domanda vs produzione |
| **RISORSE** | attiva le miniere lunari; vedi scorte dei 15 minerali |
| **PRODUZIONE** | costruisci strutture e navi (coda a tempo) |
| **RICERCA** | sblocca tecnologie, navi e la via della Terraformazione |
| **VITALE** | popolazione, salute, morale, supporto vitale |
| **PERSONALE** | recluta e addestra i team (Ricerca/Produzione/Marinai) — *novità Deuteros* |
| **DIFESA** | sistemi difensivi contro gli attacchi marziani |
| **SPAZIO** | Sistema Solare: sonde, esplorazione, colonie |

In basso a destra i pulsanti di **avanzamento tempo** e **⬇ LOG** (apre il
terminale SOLACORE a tutto schermo con log e bollettino).

---

## 3. Energia

L'energia è il cuore della colonia. Ogni cosa (miniere, produzione, ricerca,
navi in cantiere) consuma potenza. Il settore **ENERGIA** mostra un confronto
tra **produzione** (i generatori attivi) e **domanda**.

### I generatori SolaGen Mk I–X

Sono solari: ognuno aggiunge capacità. Si costruiscono in sequenza (ognuno
richiede il precedente) e consumano un po' di potenza *mentre* sono in cantiere.

| Livello | Output (kW) | Costo | Tempo | Prereq. |
|---|---|---|---|---|
| Mk I | 100 | Al 1 · Si 1 | — (già installato) | — |
| Mk II | 230 | Al 8 · Si 4 | ~4,6 gg | I |
| Mk III | 460 | Al 20 · Si 10 | ~5,5 gg | II |
| Mk IV | 940 | Al 34 · Si 16 | ~6,6 gg | III |
| Mk V | 1.875 | Al 47 · Si 23 | ~9 gg | IV |
| Mk VI | 3.750 | Al 64 · Si 32 | ~12 gg | V |
| Mk VII | 7.500 | Al 80 · Si 40 | ~14 gg | VI |
| Mk VIII | 15.000 | Al 120 · Si 60 | ~20 gg | VII |
| Mk IX | 35.000 | Al 160 · Si 80 | ~24 gg | VIII |
| Mk X | 35.010 | Al 160 · Si 90 | ~30 gg | IX |

> ⚠️ **Instabilità del Mk III**: una volta installato, può cedere entro pochi
> giorni e trascinarsi dietro l'intera rete. Tieni una **riserva di Alluminio e
> Silice** per ricostruire in fretta Mk I→II→III: dopo la ricostruzione il
> Mk III è stabile.

**Esempio — primo collo di bottiglia.** Parti con il **Mk I (100 kW)**. Attivi
le miniere (che consumano energia) e metti in coda un Bunker (200 kW): il saldo
diventa **negativo** (es. −107 kW) e scatta l'allarme **CRITICO**. Due vie:
spegnere temporaneamente le miniere per liberare potenza, **oppure** costruire
subito il **Mk II** (porta la capacità a 230 kW). Regola d'oro: *non avviare un
progetto se non puoi già sostenerne il consumo*.

---

## 4. Risorse e minerali

Nel settore **RISORSE** attivi/spegni le **miniere lunari**. Con le miniere
attive e **energia in attivo**, le scorte dei minerali crescono ogni giorno.
Se l'energia va in deficit, l'estrazione **si ferma da sola**.

Ci sono **15 minerali**. La Luna è ricca solo di alcuni; gli altri si ottengono
**solo espandendosi nel Sistema Solare** (colonie e fascia di asteroidi):

| Presenti sulla Luna | Assenti sulla Luna (servono colonie/asteroidi) |
|---|---|
| Idrogeno (H), Ossigeno (O), Acqua (H₂O), Azoto (N), Titanio (Ti), Alluminio (Al), Silice (Si), Ferro (Fe) | Metano (CH₄), Zolfo (S), Rame (Cu), Argento (Ag), **Cromo (Cr)**, Platino (Pt), Uranio (U) |

Il **Titanio** è il minerale più abbondante sulla Luna; **Ossigeno, Silice,
Alluminio, Ferro** sono buoni. Mancano del tutto **Rame, Argento, Cromo,
Platino, Uranio**: tienilo a mente, perché servono per navi avanzate, laser
(Uranio) e Terraformer (**Cromo**, che si trova solo colonizzando un mondo
esterno).

**Esempio.** Attivi le miniere: dopo qualche giorno hai centinaia di tonnellate
di Titanio e Ferro, abbastanza per un **Bunker** (Ti 350 · Fe 50). Ma per un
**Laser Orbitale** (serve Uranio) le miniere lunari non bastano: dovrai prima
colonizzare un corpo che ha Uranio.

---

## 5. Produzione

Nel settore **PRODUZIONE** costruisci strutture e navi. Funziona a **coda a
tempo**: scegli un oggetto, spendi subito i minerali, e l'oggetto si costruisce
in un certo numero di ore mentre avanzi il tempo. Ogni oggetto consuma anche
**potenza** mentre è in cantiere. Alcuni oggetti richiedono prima la **ricerca**.

### Catalogo (costi e tempi reali)

| Oggetto | Gruppo | Costo | Tempo | Potenza | Richiede |
|---|---|---|---|---|---|
| Nodulo · Alloggio | struttura | O 20 · N 40 · Ti 100 · Al 20 · Si 10 · Fe 10 | 33 gg | 410 kW | — |
| Bunker | struttura | Ti 350 · Fe 50 | 10 gg | 200 kW | — |
| Sonda (Probe) | nave | Ti 2 · Al 2 · Si 1 · Fe 1 | 5 gg 5 h | 200 kW | ric. Sonda |
| Grazer | nave | O 2 · H₂O 2 · N 2 · Ti 10 · Al 5 · Si 4 | ~8 gg | 200 kW | ric. Grazer |
| Carrack | nave | H 30 · O 40 · Ti 710 · Al 320 · Cu 150 · Si 250 | 7 gg | 2.200 kW | ric. Carrack |
| Waverider | nave | O 10 · H₂O 10 · N 10 · Ti 42 · Cu 8 · Si 15 | 5 gg | 760 kW | ric. Waverider |
| Caccia (Fighter) | nave | O 2 · N 1 · Ti 24 · Al 4 · Si 3 · Fe 2 | 3 gg | 220 kW | ric. Caccia |
| Fleet Carrier | nave | Ag 400 · Fe 2000 · Ti 900 | 60 gg | 35.000 kW | ric. Carrack |
| Laser Orbitale | speciale | H 1 · H₂O 3 · Ti 1 · Al 12 · Si 23 · U 10 | 4 gg | 400 kW | ric. Laser |
| Terraformer | speciale | Cr 220 · Ti 200 · Al 150 | 45 gg | 5.000 kW | ric. Terraformazione |
| S.I.O.S. (colonizz.) | speciale | O 100 · Ti 1100 · Al 700 · Cu 100 · Si 400 · Pt 100 | 30 gg | 20.000 kW | ric. Carrack |

Nota: il **Nodulo** aumenta la capienza di popolazione; il **Bunker** mette al
riparo l'equipaggiamento dagli attacchi; la **S.I.O.S.** si smonta su un mondo
già esplorato per fondarvi una colonia.

**Esempio — costruire un Bunker.** Hai Ti 350 e Fe 50 in scorta ed energia in
attivo. Premi **COSTRUISCI** su Bunker: i minerali vengono spesi subito e parte
un cantiere di **10 giorni** (240 h). Avanzi il tempo e vedi la barra di
avanzamento salire; a fine cantiere il Bunker è pronto. Se metti in coda più
oggetti, vengono costruiti uno dopo l'altro.

> I tempi di produzione dipendono ora anche dai **team** (vedi §7): un team di
> Produzione addestrato riduce i tempi della coda.

---

## 6. Ricerca

Nel settore **RICERCA** sblocchi tecnologie. Anche la ricerca è una **coda a
tempo**. Alcune tecnologie sono subito disponibili, altre richiedono un
prerequisito. La ricerca è la spina dorsale del gioco: apre navi, difese e la
via della Terraformazione.

### Albero (tempi reali, in giorni)

**Navi**
- Sonda — 10 gg *(disponibile subito)*
- Grazer — 15 gg *(richiede Sonda)*
- Waverider — 15 gg *(richiede Sonda)*
- Carrack — 20 gg *(richiede Grazer)*

**Armi / Difesa**
- Caccia — 12,5 gg *(disponibile)*
- Laser — 17,5 gg *(disponibile)*
- Scudo — 22,5 gg *(richiede Laser)*

**Energia**
- Reattore — ~8,3 gg *(disponibile)* → primo anello verso la Terraformazione
- Fusione — 25 gg *(richiede Reattore)*

**Colonia**
- Habitat — 7,5 gg *(disponibile)*
- Vaccino — ~8,3 gg *(disponibile)* → contro l'epidemia
- **Terraformazione** — 30 gg *(richiede Reattore)*

**La catena della vittoria:** `Reattore → Terraformazione`. Serve anche la via
delle navi (`Sonda → Grazer → Carrack → Fleet Carrier`) per conquistare Marte e
per il Carrier che porta il Terraformer sulla Terra.

**Esempio.** All'inizio avvii la ricerca **Reattore** (~8 giorni): è il primo
anello. Completata, sblocca la **Terraformazione** (30 giorni). Nel frattempo
puoi ricercare **Sonda** per iniziare a esplorare. Con un **team di Ricerca**
addestrato (§7) questi tempi si accorciano.

---

## 7. Personale & Team

> **Novità** (evoluzione Deuteros, Tappa 1). Il settore **PERSONALE** aggiunge
> la gestione del personale in modo *additivo*: non blocca nulla di ciò che già
> funziona, ma rende i team un vantaggio reale.

### Come funziona

- Hai un **bacino di reclute** (parte da 40).
- Tre **aree/team**, ciascuna con un **grado** e una dimensione massima:
  - **Ricerca** — gradi Tecnico → Dottore → Professore (max 250)
  - **Produzione** — gradi Apprendista → Ingegnere → Esperto (max 200)
  - **Marinai** — gradi Pilota → Capitano → Ammiraglio (max 40)
- **Assegni** reclute a un'area (pulsante **+10**, fino a 100 in addestramento
  per area). L'addestramento **avanza con l'Avanza Tempo** e, completato un
  ciclo (~2 giorni), le reclute entrano nel team. Puoi **Annullare** un
  addestramento in corso e recuperare le reclute.

### Effetto dei team (Tappa 1b)

Un team **accelera la coda corrispondente**, senza mai bloccarla:

- **Team Produzione** → velocizza la coda di **PRODUZIONE**;
- **Team Ricerca** → velocizza la coda di **RICERCA**.

Con zero staff la velocità è quella di sempre (nessuna penalità). Più lo staff
è numeroso, più il bonus cresce (curva con rendimenti decrescenti), fino a circa
**−50% di tempo** con team molto grandi. Il **grado** darà un ulteriore
moltiplicatore (prossima tappa). I **Marinai** serviranno a equipaggiare le
navi/Service Bay (tappa successiva).

Il bonus è visibile come badge **"+X% team"** nelle teste di Produzione e
Ricerca, e come riga **"Bonus velocità"** nelle schede del settore Personale.

**Esempio.** Assegni 40 reclute all'area **Produzione** e avanzi ~2 giorni:
nasce un team di 40 Apprendisti. Ora in **PRODUZIONE** compare "+33% team" e un
Bunker che prima richiedeva 10 giorni ne richiede circa 7,5. Addestrando più
personale (serve far crescere il bacino di reclute) il bonus sale.

---

## 8. Spazio e colonie

Nel settore **SPAZIO** apri il Sistema Solare. La Luna da sola non basta: i
minerali rari (Rame, Argento, **Cromo**, Platino, Uranio) e i volatili per la
terraformazione si ottengono **esplorando e colonizzando** altri mondi.

### Il ciclo esplorazione → colonia

1. **Costruisci e lancia una Sonda** verso un corpo (pianeta o luna). La sonda
   viaggia per un tempo che dipende dalla distanza.
2. All'arrivo la sonda **scansiona** il corpo: ne rivela i minerali.
3. In **SPAZIO → destinazione**, avvii l'**analisi dati sonda** (ricerca): il
   corpo diventa **colonizzabile** e si rivela la sua forma di vita/abitabilità.
4. **Colonizzi** con una **S.I.O.S.** (si consuma fondando la colonia).
5. La colonia **estrae minerali** in un deposito locale; una nave **Carrack**
   fa la spola e li porta alle scorte della Luna.

**Stati del corpo sulla mappa:** bianco = non sondato · giallo = sonda in
viaggio · marrone = sondato, non ancora analizzato · verde = analizzato
(colonizzabile) · blu = colonia attiva.

**Fascia di asteroidi:** le sonde che la attraversano **vengono distrutte**. Si
sfrutta solo con un **Grazer** (nave mineraria), che ne estrae **Rame e
Platino**.

**Esempio — ottenere il Cromo.** Il **Cromo** (indispensabile per il
Terraformer) non è sulla Luna: si trova su un mondo esterno (es. **Tritone**,
luna di Nettuno). Sequenza: ricerchi/costruisci una Sonda → la mandi su Tritone
→ analizzi i dati → costruisci una **S.I.O.S.** e la mandi a colonizzare Tritone
→ un **Carrack** riporta il Cromo alla Luna → ora puoi costruire il Terraformer.

---

## 9. Difesa e combattimento

I **Marziani** attaccano a **ondate crescenti** (la minaccia aumpenta nel
tempo). Gli attacchi non fermati colpiscono la colonia e possono **distruggere
i generatori**. Il settore **DIFESA** mostra lo stato della minaccia e i tuoi
sistemi.

Strumenti di difesa:

- **Caccia (Fighter)** — drone da combattimento guidato dall'IA: difesa
  **permanente** contro le incursioni. Ne servono di più man mano che le ondate
  crescono.
- **Laser Orbitale** — arma **monouso** che elimina un gruppo di incursori e si
  consuma. **Richiede Uranio** (quindi una colonia che lo produce).
- **Bunker** — mette al riparo i generatori: dopo un attacco riparti più in
  fretta.

Il combattimento si gioca su una **griglia di battaglia** (BattleGrid): la
guardi, non la piloti — i droni combattono da soli, e vedi l'esito dell'ondata.

**La svolta — conquistare Marte.** Gli attacchi hanno origine da **Marte**. Per
fermarli *definitivamente* devi **conquistare Marte** con un **Fleet Carrier**
carico di **Caccia**. Conquistato Marte, gli attacchi cessano e si apre la via
alla Terraformazione.

**Esempio — prima ondata.** Poco dopo le prime attività ricevi l'avviso del
comandante marziano. Prepara difese prima che arrivino: ricerca **Caccia** e
costruiscine qualcuno (3 giorni l'uno, costo modesto), e un **Bunker** per
proteggere i generatori. Se hai Uranio, un **Laser** dà un colpo d'arresto
immediato a un'ondata numerosa.

---

## 10. La via della vittoria, passo per passo

Una partita vincente, in sintesi:

1. **Stabilizza l'energia.** Mk I attivo → attiva le miniere → tieni il saldo
   energetico ≥ 0. Costruisci il **Mk II** appena puoi.
2. **Avvia la ricerca** dalla catena energetica: **Reattore** (apre la
   Terraformazione). In parallelo ricerca **Sonda**.
3. **Metti su il personale.** Nel settore **PERSONALE** addestra team di
   **Ricerca** e **Produzione**: accorcerai tutte le code da qui in avanti.
4. **Esplora.** Costruisci Sonde, scansiona i mondi, analizza i dati. Cerca i
   mondi con **Uranio** (per i laser) e **Cromo** (per il Terraformer).
5. **Colonizza.** Con la **S.I.O.S.** fondi colonie sui mondi chiave; i
   **Carrack** riportano i minerali rari alla Luna.
6. **Difenditi.** Ricerca **Caccia** e **Laser**, costruisci **Bunker**. Reggi
   le ondate marziane crescenti.
7. **Conquista Marte.** Ricerca **Carrack**, costruisci un **Fleet Carrier** e
   caricalo di **Caccia**; lancia l'assalto a Marte. Gli attacchi cessano.
8. **Costruisci il Terraformer** (serve il **Cromo** dalle colonie) dopo aver
   completato la ricerca **Terraformazione**.
9. **Consegna il Terraformer sulla Terra** con un **Carrier** (sola andata).
10. **Avvia la terraformazione** e portala al **100%**: servono potenza
    abbondante (nell'ordine delle centinaia di kW) e volatili (O / H₂O / N).
    Al 100% **hai vinto**: l'umanità torna a casa.

---

## 11. Modalità di difficoltà

Tre livelli modificano rese, consumi, costi, tempi e crescita della popolazione:

| | Facile | Normale | Difficile |
|---|---|---|---|
| Resa mineraria | +50% | base | −30% |
| Consumi | −20% | base | +25% |
| Costi | −20% | base | +25% |
| Tempi | −20% | base | +20% |
| Crescita popolazione | +30% | base | −20% |
| Scorte iniziali | sì | no | no |

**Normale** è la modalità "fedele all'originale". In **Difficile** non puoi
riordinare la coda di ricerca.

---

## 12. SOLACORE, log e bollettino

**SOLACORE** è l'IA di bordo: ti dà consigli contestuali (pannello a lato,
trascinabile) e segnala gli eventi. Il pulsante **⬇ LOG** (o il tasto **L**)
apre il **terminale a tutto schermo**, in stile monitor CRT, con due schede:

- **LOG** — la cronologia completa degli eventi, in ordine di tempo;
- **BOLLETTINO** — solo gli eventi salienti (completamenti, allarmi, tappe).

Ora il terminale registra anche gli eventi del personale (es. *Addestramento
completato*).

---

## 13. Consigli di strategia

- **L'energia prima di tutto.** Non mettere in coda nulla che ti porti in
  deficit: salute e morale calano in fretta. Costruisci generatori *prima* di
  espandere i consumi.
- **Investi presto nel personale.** Un team di Ricerca accorcia *ogni* ricerca
  futura: addestrarlo subito si ripaga. Idem per il team di Produzione.
- **Pianifica i minerali rari.** Uranio (laser) e Cromo (Terraformer) non sono
  sulla Luna: individua presto i mondi che li hanno e mettili in cima alle tue
  colonie.
- **Tieni una riserva Al/Si** per ricostruire i generatori dopo l'instabilità
  del Mk III (e dopo gli attacchi marziani).
- **Non trascurare la difesa.** Le ondate crescono: arrivare impreparati alla
  quinta o sesta ondata può costarti i generatori. Un Bunker ti salva il
  riavvio.
- **Usa EVENTO** per saltare i tempi morti: avanza finché non succede qualcosa
  di rilevante, poi decidi.

---

## 14. Curva di apprendimento: non restare mai perso

*Millennium Beyond* ha molti pannelli, ma è pensato perché **non ci si senta
mai travolti né smarriti**. Due principi guidano l'esperienza.

### A. Si impara un pezzo alla volta

All'inizio non devi padroneggiare tutto insieme. Il gioco ti accompagna:

- **Onboarding guidato / tutorial.** La prima partita introduce i settori
  **uno alla volta**, nell'ordine in cui servono (prima Energia e Risorse, poi
  Ricerca e Produzione, quindi Spazio e Difesa), evidenziando il pulsante giusto
  al momento giusto. Puoi attivarlo o saltarlo all'avvio.
- **Complessità progressiva.** Le meccaniche più avanzate (colonie, flotta,
  conquista di Marte, Terraformer, e i team del settore Personale) entrano in
  gioco **solo quando le precedenti sono sotto controllo**. Finché stai
  imparando, la pressione resta bassa.
- **SOLACORE ti spiega.** L'IA di bordo commenta ogni settore che apri e ogni
  evento, con un linguaggio semplice: è il tuo tutor sempre presente.

### B. C'è sempre un "prossimo passo"

In cima allo schermo c'è l'indicatore **PROSSIMO PASSO**: un obiettivo corrente
chiaro, sempre visibile, che ti dice *cosa fare adesso*. Non resti mai fermo a
chiederti "e ora?":

- se l'energia va in deficit, l'indicatore diventa un **allarme** con la mossa
  da fare ("Spegni le miniere o costruisci un generatore");
- quando una tappa è compiuta, l'obiettivo **avanza** da solo al successivo;
- se ti fermi, **SOLACORE** suggerisce la mossa utile in quel momento.

Riferimento rapido **"cosa fare adesso"** per fase:

| Fase | Obiettivo corrente |
|---|---|
| Inizio | Attiva le miniere e tieni l'energia ≥ 0 |
| Energia stabile | Ricerca **Reattore**; costruisci **Mk II** |
| Prime ricerche | Addestra i team (**Personale**); ricerca **Sonda** |
| Esplorazione | Lancia Sonde; analizza i dati; cerca Uranio e Cromo |
| Espansione | Colonizza (S.I.O.S.); porta i minerali con i Carrack |
| Minaccia | Costruisci **Caccia**, **Laser**, **Bunker** |
| Svolta | **Conquista Marte** (Fleet Carrier + Caccia) |
| Finale | **Terraformer** → consegna sulla Terra → terraforma al 100% |

### C. Poi arriva la vera sfida

Quando il giocatore ha **saldamente in mano** tutte le meccaniche, la pressione
strategica sale: **attacchi marziani crescenti**, **scarsità** di risorse
chiave, **scelte irreversibili** (il Terraformer è una consegna di sola andata;
un generatore perso in un attacco va ricostruito). È qui che una **decisione
sbagliata può compromettere la partita** — ma a quel punto hai gli strumenti per
prenderla bene. L'obiettivo di design: *facile da iniziare, difficile da
padroneggiare, mai confuso*.

---

*Questo manuale descrive la build attuale e viene aggiornato man mano che il
gioco evolve (le meccaniche Deuteros entrano a tappe). I valori numerici sono
quelli cablati nel gioco al momento della stesura.*
