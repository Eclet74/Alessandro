# Millennium – ricostruzione del sistema di regole

Specifica del funzionamento di gioco, ricavata da fonti dirette:

- `readme.txt` del remake (primer e modalità);
- le **stringhe di testo dentro `millennium.exe`**, che contengono in chiaro tutte le
  descrizioni delle ricerche, i messaggi degli eventi e i testi d'aiuto;
- l'inventario di modelli 3D (`Models/*.b3d`), texture e schermate.

Non è una copia del codice (che non esiste in chiaro): è il *design* ricostruito dall'esterno,
sufficiente per rifare un gioco equivalente. Le percentuali citate sono quelle scritte nell'exe;
dove un valore non compare nel testo è segnalato con «n.d.».

---

## 1. Obiettivo e vittoria

Un asteroide ha distrutto la Terra nel 2200. Il giocatore comanda la **Base Lunare 1**, ultimo
avamposto umano. Scopo doppio:

1. **sopravvivere** agli attacchi dei Marziani;
2. **riconquistare la Terra**: ricercare il **Terraformer**, trasportarlo sulla Terra con un
   Carrier (atterraggio di sola andata) e avviare la terraformazione; a processo concluso la Terra
   torna colonizzabile e la partita è vinta.

**Punteggio** (Log Book): proporzionale a quante colonie si mantengono e a quanto sono sviluppate.
Punteggio pieno = tutti i pianeti abitabili colonizzati e pienamente sviluppati.

---

## 2. Modalità di gioco

| | Easy | Normal | Expert |
|---|---|---|---|
| Colonisti sulla Luna | 100 (+ colonia extra) | 100 | 50 |
| Minerali iniziali | scorta | nessuno | nessuno |
| Tecnologia nota | Mark III + varie | solo base | solo Probe + Mark I |
| Flotta iniziale | 5 Fighter, 1 Grazer, 1 Waverider, 5 Probe | nessuna | nessuna |
| Difese | 5 Fighter | nessuna | nessuna |
| Posizione Cromo | fissa su Tritone | fissa su Tritone | fissa su Tritone |
| Altri minerali | fissi | fissi | fissi |

Normal è la modalità "fedele all'originale".

> **Correzione (27/12/2026).** Una versione precedente di questa tabella indicava la
> «posizione Cromo: casuale» in Normal/Expert e «altri minerali: tutti casuali» in Expert.
> È un **errore**: nell'originale la distribuzione dei minerali è **fissa** e il **Cromo è
> solo su Tritone**. Lo confermano, all'unanimità, il **manuale** del gioco ("Triton is the
> only place that has Chromium"), la **guida di benchill** ("Triton is the only place to get
> this", e la sua tabella dati assegna il Cromo — 3187 — solo a Tritone), la *Ami Cheats Page*
> e il longplay/diario Detarame. Nessuna randomizzazione delle risorse nell'originale.

---

## 3. Risorse e minerali

Le colonie estraggono minerali dal suolo. Regole di estrazione:

- per far funzionare le miniere servono energia e personale: **30 Kw e 50 colonisti**
  nell'originale Atari ST (guida di Ben Hill); il remake Blitz3D 2006 ha alzato le soglie a
  **70 Kw e 7 addetti**. Se una delle due scende sotto, la raccolta si ferma da sola;
- ogni minerale ha una resa in **kg/giorno** (dipende dal sito) e una **scorta** accumulata;
- **15 minerali** (dalla tabella originale): Idrogeno, Ossigeno, Acqua, Azoto, Metano, Zolfo,
  Titanio, Alluminio, Rame, Silice, Ferro, Argento, Cromo, Platino, Uranio;
- minerali **comuni**: Idrogeno, Azoto (quasi ovunque);
- minerali **rari**: tra cui il **Cromo** (posizione casuale in Normal/Expert) – si fondano colonie
  apposta per raggiungerli;
- la **quantità di ogni minerale per corpo celeste** è in [`risorse_pianeti.csv`](risorse_pianeti.csv)
  (dati dell'originale Amiga). 21 corpi su 38 hanno risorse; i giganti gassosi e molte lune minori
  sono vuoti. La Terra è ricca di tutto (è l'obiettivo finale), la Luna ha molto Titanio.

Indicatore RISORSE della colonia: **verde** tutte le miniere attive · **giallo** alcune ferme ·
**rosso** manca personale o energia per qualsiasi miniera.

La produzione (costruzione di oggetti) avviene **tutta sulla Luna** e consuma i minerali.
Spesso bisogna **spegnere la raffineria** per liberare energia e costruire (vedi §4).

---

## 4. Energia

Il cuore di ogni colonia. Senza energia la colonia "sopravvive" solo col supporto vitale di batterie
d'emergenza, ma nient'altro funziona.

- i **Generatori** usano l'**energia solare** come fonte primaria: **più ci si allontana dal Sole,
  meno energia produce lo stesso generatore**. Un Mark che basta sulla Luna non basta su una luna di
  Urano.
- un grafico a barre confronta **domanda** della colonia e **produzione** del generatore attivo.
- indicatore ENERGIA: **verde** domanda soddisfatta · **giallo** alcune no · **rosso** a batteria.

### Generatori Mark I–X (albero energetico)

| Livello | Nome / nota dall'exe |
|---|---|
| Mark I | batteria base, minima ma affidabile |
| Mark II | "Smart Lithodine", manipolazione elettronica più efficiente |
| Mark III | salto di generazione, più volatile ma padroneggiato |
| Mark IV | più potenza |
| Mark V | **fissione**: raddoppia la produzione (×2) |
| Mark VI | fonde tutti i concetti in un unico sistema |
| Mark VII | potenza per colonie di taglia media |
| Mark VIII | "Condenser", fine delle carenze |
| Mark IX | **Singularity Tap** (fisica della 7ª dimensione) |
| Mark X | il massimo, sintesi di tutte le tecnologie |

Il Mark II è prerequisito per costruire le **Probe** (prima tappa dell'esplorazione).

---

## 5. Base e colonia

La base lunare ha **7 moduli** attorno a un hub centrale (le schermate `base`/`Colony`), gestiti da
7 strutture (i pulsanti in basso):

| Struttura | Funzione |
|---|---|
| **Life Support** | supporto vitale |
| **Energy** (Power Plant) | accende/spegne i generatori |
| **Resources** | miniere e raffineria |
| **Research** | ricerca tecnologica e analisi dei dati Probe |
| **Production** | costruzione oggetti (solo sulla Luna) |
| **Defense** | Fighter e satelliti/laser orbitali |
| **Habitat / Launch Bays** | popolazione e hangar |

Altri elementi:

- **Habitat**: ogni habitat aggiunge **+100 colonisti** di capienza.
- **Popolazione**: il numero mostrato è "personale addestrato", non i corpi; una colonia a 0 non è
  morta, continua a generare colonisti nel tempo. Se una colonia perde *tutti* i colonisti, si può
  **smantellare un Carrack o un Waverider** per ripopolarla con l'equipaggio.
- **Launch Bay**: ogni colonia ospita **max 8 navi**.
- **Bunker**: mette al riparo l'equipaggiamento dagli attacchi (vedi §8). Ricerche aumentano lo
  stivaggio (+80 kg; +25 kg con scaffali sicuri).

---

## 6. Flotta

| Nave | Ruolo |
|---|---|
| **Probe** | esplorazione: raggiunge pianeti/lune e li scansiona (dati per la ricerca) |
| **Grazer** | mineraria: estrae dalla fascia di asteroidi. Con *Auto-Mine* fa la spola Luna↔asteroidi e porta **5 carichi** completi |
| **Waverider** | corriere veloce: sacrifica stiva per velocità |
| **Carrack** | trasporto di massa: minerali o equipaggiamento |
| **Carrier** | porta i Fighter; converttito, può trasportare il **Terraformer** sulla Terra |
| **Fighter** | drone da combattimento guidato dall'IA (scudi, corazza, raggio) |
| **Satellite / Laser orbitale** | difesa fissa: meno corazza, più potenza di fuoco e gittata |
| **S.I.O.S.** | si **smonta in una colonia iniziale** sul mondo per cui è progettato |

Volo: una volta in orbita, durante il viaggio finestre e sensori esterni si chiudono. Azioni
tipiche dalla nave: vedi/espelli carico (minerali o equipaggiamento), Grazer auto-mine, atterra
(probe inizia la scansione se c'è una base/sito). Il viaggio dura **da 1 ora a centinaia di giorni**
secondo la distanza.

---

## 7. Esplorazione: il ciclo Probe → Ricerca → Colonia

1. Costruisci una **Probe** (serve Mark II).
2. Dalla **Craft Roster** nominala e lanciala in orbita; scegli destinazione e **auto-pilota**.
3. All'arrivo, **auto-land**: la probe scansiona (<1 ora di gioco).
4. In **Research → Probe Data** scegli il corpo scansionato e avvia la ricerca: rivela
   atmosfera, possibili effetti mutageni, **abitabilità** e minerali disponibili.
5. Se abitabile, si può fondare una colonia (via S.I.O.S. o colonizzazione).

Stato dei corpi sulla mappa del Sistema Solare:
**bianco** non sondato · **giallo** probe in viaggio · **marrone** sondato ma non ricercato ·
**verde** sondato e ricercato. Blu = lune con colonia.

Gli asteroidi non sono atterrabili (solo mineraria con Grazer).

---

## 8. Nemico, attacchi ed eventi

Il nemico sono i **Marziani** (modelli `Enemy`, `Juggernaut`; messaggi `MartianMessage`, `Traitors`).

Eventi ricorrenti (dai messaggi dell'exe):

- **Attacco marziano**: bombe sulla colonia; gli attacchi riusciti **distruggono spesso i
  generatori** → conviene stivare i generatori in un Carrack o nel Bunker. Il Bunker consente di
  ripartire più in fretta dopo un attacco.
- **Epidemia**: una malattia con **contagiosità e letalità 100%**; va fermata ricercando/diffondendo
  il **Vaccino** in fretta.
- **Perdita segnale Probe**: le probe smettono di operare automaticamente.
- **Traditori / sabotaggio**, morte o follia del comandante di colonia: eventi narrativi che
  colpiscono una colonia.
- **Terraformer trovato**, **Terra pronta**: eventi che fanno avanzare verso la vittoria.

I combattimenti avvengono su una **griglia di battaglia** (`BattleGrid`, `scrBattleGrid`) con Fighter
drone autonomi: il giocatore guarda, non pilota.

---

## 9. Albero tecnologico (ricerche)

Ogni voce è un modello/ricerca nell'exe. Le percentuali sono quelle scritte nelle descrizioni.
Le ricerche si sbloccano progressivamente (una ne apre altre) e molte hanno **più livelli**.

**Energia / produzione di potenza**
- NanoSyphon – ripara le condutture, riduce le perdite di energia (n.d.)
- EnergyPlate / Fuel medium – +7% output di colonia
- Carbonizer – rimuove la fuliggine di carbonio, +3% output
- (i Generatori Mark I–X, §4)

**Produzione (velocità di costruzione)**
- Assembler – automazione, +7%
- MineralNano / nano-tech – +4%
- Robotic – +? (incremento robotico)

**Estrazione mineraria**
- OreRefine – bot microscopici nei contenitori, migliora l'estrazione (n.d.)
- Electrolosis – corrente su minerale fuso, rimozione elementi +12% più veloce
- (miglioria base) – +8% estrazione

**Propulsione / velocità navi**
- SingDrive / motore a gravità – migliora la velocità di viaggio (n.d.)
- IonPdrive – Ion Drive, +? velocità massima
- FuelScrubber / EngineEffic – +2% velocità

**Combattimento – danno**
- NoMiss (No Miss Lock) – colpisce sempre, +12% danno
- Predictor – colpisci dove sarà il bersaglio, +7% danno
- (targeting) – +3% danno

**Combattimento – velocità Fighter (inerzia)**
- InertDamper – +17% velocità
- (riduzione inerzia) – +11%
- AccelGel / ConcGel – gel anti-inerzia, +6%

**Scudi**
- Absorbtion – l'energia incidente ricarica gli scudi, +? efficienza
- (risonanza fotonica) – efficienza come l'acciaio
- smartshield – adatta la potenza dove serve, +3%

**Protezione / struttura**
- ShockAbsorb – ammortizzatori, -5% danni alla colonia
- SecureShelf – +25 kg stivaggio protetto nel Bunker
- Expansion / MultiLevel – +80 kg capacità Bunker; più livelli
- GravNuller, InertDamper, Predictor (gravità/inerzia) – abilitano tecnologie avanzate

**Strutture e navi sbloccabili**
- Habitat (+100 colonisti), Bunker, Fighter, Satellite/Laser orbitale, Probe, Grazer, Waverider,
  Carrack, Carrier, **S.I.O.S.**, **Terraformer**, **Vaccine**.

---

## 10. Il ciclo di gioco (tempo)

Il tempo scorre a ore/giorni. Tre pulsanti di avanzamento:

- **Advance Hour** / **Advance Day**: saltano tempo;
- **Advance Event** (aggiunta del remake): avanza finché non succede qualcosa di rilevante.

Loop tipico: accendi Mark I → accendi raffineria → ricerca (prima energia) → costruisci Mark II →
Probe → esplora/ricerca → colonizza → espandi flotta e difese → reggi gli attacchi marziani →
Terraformer → Terra.

---

## 11. Schema dati per un remake

Il gioco è, nella sostanza, un **gestionale a turni** con stato tabellare: adatto a essere modellato
con tabelle (SQL o equivalenti). Entità principali:

- **Corpi celesti**: id, nome, pianeta padre, distanza dal Sole, stato (bianco/giallo/marrone/verde),
  abitabilità, atmosfera, tabella minerali (minerale → kg/giorno), colonia presente sì/no.
- **Colonie**: id, corpo, popolazione addestrata, capienza (n. habitat ×100), energia prodotta/richiesta,
  generatore attivo, miniere attive, scorte minerali, edifici (bunker, habitat…), navi in hangar (≤8).
- **Navi**: id, tipo, nome, posizione (colonia/in volo/orbita), destinazione, ETA, stiva (minerali/equip.),
  equipaggio, stato auto-mine/auto-pilot.
- **Tecnologie**: id, categoria, livello, prerequisiti, effetto (campo + percentuale), stato
  (ignota/ricercabile/in corso/completata).
- **Produzione**: coda di costruzione (oggetto, costo minerali, tempo, energia).
- **Eventi**: tipo, bersaglio, effetto, timestamp.
- **Globale**: data/ora, difficoltà, punteggio, stato Terra (distrutta/in terraformazione/pronta).

Costanti note da questa ricostruzione: miniere ≥70 Kw e ≥7 addetti · habitat +100 colonisti ·
hangar 8 navi · Grazer auto-mine 5 carichi · Mark V ×2 potenza · e le percentuali delle ricerche in §9.

---

## 12. Dati esatti dell'originale (Atari ST)

La guida di **Ben Hill** (GameFAQs, 2011) fornisce le tabelle di bilanciamento dell'originale, che
risolvono quasi tutte le incognite. Dati estratti in `docs/originale/`:

- [`solagen_potenza.csv`](originale/solagen_potenza.csv) – **potenza dei SolaGen MkI–X per sistema**
  (Luna, Marte, Giove, Saturno, Urano, Nettuno, Plutone) e **tempo medio di viaggio** in giorni.
  Conferma MkI Luna = 100 kW; la potenza crolla con la distanza (MkIV: Luna 940, Giove 69, Plutone 3).
- [`produzione.csv`](originale/produzione.csv) – per ogni oggetto: **massa, energia, tempo e costo
  in minerali** (14 minerali, il Metano non si usa). Es.: Fleet Carrier = 35000 kW, ~60 giorni,
  1205 Argento; Terraformer = 220 Cromo, 45 giorni; S.I.O.S. = 20000 kW.
- [`corpi_lifeform.csv`](originale/corpi_lifeform.csv) – i 20 corpi abitabili con **tipo di vita/atmosfera**
  (Human, Martian, Hydrogoid, Nitroid, Sulphuroid, Methanoid) e i minerali disponibili.

### Meccaniche esatte (dalla guida)

- **Energia**: base 7 kW/colonia, +30 kW per minare, batteria 10 kW. Una nuova colonia richiede un
  SolaGen da ≥37 kW; più è lontana dal Sole, meno rende (vedi tabella).
- **Catena generatori**: costruire e installare un SolaGen abilita il successivo. **Il MkIII ha un
  difetto**: pochi giorni dopo l'installazione esplode e distrugge *tutti* i SolaGen → si ricostruisce
  MkI→II→III. Serve **MkIX+** per costruire la S.I.O.S. (nuove colonie).
- **Popolazione**: la Luna ha 1 nodulo espandibile a **6** (×100 colonisti, atmosfera a ossigeno); le
  altre colonie 1 nodulo fisso; su atmosfere non-ossigeno la popolazione non è limitata e arriva a 2000.
  Una nuova colonia parte da **16** e impiega ~46 giorni per arrivare a 50 (soglia mineraria).
- **Attacchi**: iniziano qualche mese dopo l'avviso del comandante marziano (scatta lanciando navi
  dalla Luna). Primo attacco 1 nemico, +1 a ondata fino a **10**; ~15 s per reagire; un nemico regge
  ~20 colpi. Il **Laser orbitale** ne elimina 3–10 (media 6,5) e si consuma; richiede **Uranio**.
- **Esplorazione**: le sonde negli **asteroidi vengono distrutte**; i Grazer minano gli asteroidi per
  **Rame e Platino**. Prima colonia consigliata **Leda** (Uranio più vicino per i laser).
- **Epidemia**: la "febbre marziana" parte da Leda, porta la popolazione a 0 se non curata e blocca gli
  atterraggi; il **Vaccino** (scorte mediche) la ferma; si diffonde alle colonie visitate da navi
  provenienti da Leda; una colonia guarita non la riprende.
- **Cromo**: solo su **Tritone**. Serve 220 t per il Terraformer.
- **Finale**: conquistato Marte (Fleet Carrier, fino a 30 Fighter), si scopre il Terraformer; serve un
  **Juggernaut** per portarlo sulla Terra. Poi un'**armata di 240 Fighter** attacca la Luna (distrugge
  il MkX e la popolazione), le colonie dichiarano **indipendenza** una a una, e a terraformazione
  completata si fonda una S.I.O.S. sulla Terra: **vittoria**.
- **Punteggio** (C.T.R.): navi in servizio + numero colonie + popolazione totale; 100% con una colonia
  su ogni mondo abitabile.
- La **Waverider** viaggia a velocità doppia.

> Resta da misurare solo il **ritmo di estrazione giornaliero** per minerale/corpo (kg/giorno) e la
> frequenza fine degli eventi; tutto il resto (costi, tempi, potenze, viaggi) è ora noto e cablato nel
> motore di simulazione (`sim/`).
