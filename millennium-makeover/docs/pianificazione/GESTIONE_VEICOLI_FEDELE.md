# Mappa di lavoro — Gestione veicoli fedele all'originale

> **Stato: DA IMPLEMENTARE (rimandato dall'utente il 29/12/2026).** Non implementare finché
> l'utente non lo chiede. Questo documento raccoglie tutte le informazioni canoniche (manuale
> ufficiale, schermate HELP, trascrizione gameplay, screenshot) per una ricostruzione fedele.
> Fedeltà richiesta: piena (manuale). Fonti autorevoli, in ordine: `docs/originale/MANUALE_UFFICIALE.md`
> > `docs/pianificazione/help_originale.md` > trascrizione/screenshot > codice attuale.

## 0. Perché questo documento
La gestione veicoli dell'originale (partenza, atterraggio, decollo, caricamento, equipaggio) è
solo **parzialmente** presente nel nostro remake. Qui c'è la mappa precisa di cosa fa l'originale e
cosa manca, così l'implementazione parte già pronta.

---

## 1. Stato attuale nel nostro codice (`game/index.html`)
**Già implementato** (vedi `PIANO_flotta_navi.md`, tappe 1–5):
- `fleetRoster()` — **Craft Roster** nel settore Spazio: navi con nome/posizione/stato/destinazione.
- Modello a istanze `ships = [{uid,type,name,mission}]`, riconciliato da `built.*` + `probesFlight`.
- **Service Bay** (modale): `openBay`/`closeBay`, azioni `nameShip` (rinomina) e `scrapShip` (demolisci).
- **Lancio sonde**: `launchProbe(id,uid)`, picker destinazione (38 corpi, ETA): `bayLaunch`/`bayConfirm`/`bayPick`.
- **Trasporto manuale** (Carrack/Waverider): `bayTransport`/`bayTransportConfirm` → missione andata/carico/
  ritorno/scarico, avanzata da `tickMissions()` (`SHIP_CAP`, `s.mission={colony,phase,loaded,arrive}`).
- **Trasporto Carrack AUTOMATICO** in parallelo (`economyTick`, `CARRACK_RATE`, prima i rari Cr/Pt/Ag/U).

**NON implementato / da rifinire (il cuore di questa mappa):**
- **Flight Bays fisiche** (8 dock) + **Bunker** sotto di esse.
- **Assegnazione equipaggio** (Assign Crew) con consumo di popolazione; vincolo "crew prima del lancio".
- **Decollo/atterraggio come fase giocata** (cabina LAUNCH FLEET / AUTO LAND con RANGE).
- **Transfer Cargo (equipaggiamento)** distinto da Transfer Minerals.
- **Grazer**: ciclo automatico asteroidi con crew (oggi `asteroidsMined` è un flag).
- **Fleet Carrier lancia caccia** in orbita; **Fighter** come decollo manuale dalla Defense.
- Capacità/`SHIP_CAP` sono **provvisorie**: vanno allineate ai valori canonici (sotto).

---

## 2. Flotta canonica — dati completi
Equipaggio/Cargo/Funzione dal **manuale ufficiale** (pag. 23–26); Massa/Potenza/Tempo/Materiali da
`docs/originale/produzione.csv` (Massa = massa propria della nave, non il cargo).

| Nave | Tipo | Crew | Cargo | Massa | Potenza | Tempo | Materiali chiave | Funzione |
|---|---|---|---|---|---|---|---|---|
| **Probe** | trasp. | unmanned | 0 (solo dati) | 6 | 50 | 4d15h | Ti2 Al2 Fe1 Si1 | Esplora un corpo; deve **atterrare** per raccogliere dati. |
| **Grazer** | trasp. | 4 | 250 t | 25 | 200 | 7d11h | Ti10 Al5 Si4 O2 H2O2 N2 | Mina **asteroidi**; autopilota: va→scansiona→torna→scarica→ripete. Deve essere in orbita prima di attivare il computer. |
| **Waverider** | trasp. | 10 | 50 t | 95 | 760 | 9d22h | Ti42 Si15 O10 H2O10 N10 Cu8 | Piccolo cargo: minerali **o** equipaggiamento. |
| **Carrack** | trasp. | 80 | 1000 t | 1500 | 2200 | 14d23h | Ti710 Al320 Si250 Cu150 O40 H30 | Grande cargo: minerali **o** equipaggiamento. |
| **S.I.O.S.** | trasp. | unmanned | — | 2500 | 20000 | 14d22h | Ti1100 Al700 Si400 O100 Cu100 **Pt100** | Fonda colonie: porta equipaggiamento+personale+materiali. |
| **Fleet Carrier** | trasp. | 160 | 1050 t | 20000 | 35000 | ~60d | Ti4750 Fe9850 Al2400 Si1520 Ag1205 O275 | Enorme, **solo equipaggiamento**. Unica che **lancia caccia** in volo/orbita. |
| **Juggernaut** | trasp. | unmanned | 2065 t | — | — | — | (da **modifica** di un Fleet Carrier) | Porta il **Terraformer sulla Terra**. Non costruibile da zero. |
| **Fighter** | caccia | pilotato | — | 35 | 220 | 4d15h | Ti24 Al4 Si3 O2 Fe2 N1 | Difende le colonie; vista 3D, mirino; indicatori distanza/laser/verdi(tuoi)/rossi(nemici). |
| **Orbital Laser** | arma | unmanned | — | 50 | 400 | 6d16h | Si23 Cu12 U10 H2O3 H1 Ti1 | Satellite automatico; **distrutto dopo un singolo colpo**. |

---

## 3. Schermate e flussi canonici (da ricostruire)

### 3.1 Flight Bays — manuale pag. 22-23
- **8 docking bay**, una nave ciascuna; le navi costruite vi vengono parcheggiate.
- Nome automatico modificabile (≤ 9 caratteri).
- **Va assegnato un equipaggio prima del lancio.**
- **Bunker**: area di stoccaggio **sotto i flight bay** (Supplements). Protegge le navi in hangar dagli
  attacchi nemici → *"they can destroy your ships in your hangar... that's what the bunker is for"* [V7 ~1:03].

### 3.2 Craft / Ship Roster — manuale pag. 14 + HELP
- Colonne: **SHIP NAME · LOCATION · STATUS · DESTINATION**.
- Stati: **DOCKED / EN ROUTE / IN ORBIT**. Location: Moon / Space / Asteroids / <corpo>.
- Da qui si **prende il controllo** di una nave: click → **hangar** (se in dock) o **cockpit** (se in orbita).
- Hover → finestra stato: tipo, **ETA** se in viaggio; per il Grazer in missione i dettagli di mining
  (minerali già estratti/scaricati + n° passaggi).

### 3.3 Service Bay (click su nave in dock) — da screenshot originale
Azioni canoniche: **Name Ship · Assign Crew · Transfer Cargo · Transfer Minerals · Launch · Scrap Ship**.
Mostra: modello + **Min/Max/Current Crew** + **Capacity (tons)**.

### 3.4 Flusso di LANCIO — HELP GAME PRIMER pag. 1
Nave costruita → **Craft Roster** → scegli nave → **dalle un nome** → **Launch** → *"Moon Orbit
Established / Set Course"* → **Select Destination** (38 corpi) → **Confirm** con **ETA** → **autopilota**.
Viaggio da 1 ora a centinaia di giorni. (es. *"set course for Saturn, gonna take a while"* [V?]).

### 3.5 ATTERRAGGIO — screenshot + trascrizione
- A destinazione: Craft Roster → seleziona nave → **AUTO LAND** (cabina). La **sonda** atterra per
  sondare (<1 ora di gioco).
- Se il corpo non ha base/non è idoneo: bollettino **"THERE IS NO BASE ON MARS... craft unable to
  land here"** → resta **IN ORBIT**.
- L'atterraggio è **manuale**: dimenticarlo lascia la nave ferma in orbita (*"I forgot to land this
  guy, it's just been sitting in orbit"* [V8 ~0:59]).

### 3.6 Cabina decollo/combattimento (Fleet Carrier) — screenshot conquista Marte
- Vista cabina **"FLEET CARRIER : <nome> — LAUNCH FLEET"** con **RANGE: NNNm**, radar, Marte sullo
  sfondo; il Fleet Carrier **lancia i caccia** (unica nave che può). Poi **AUTO LAND**.
- Dettaglio completo della sequenza in `reference_sequenza_conquista_marte_originale` (memoria) e nel
  raccordo schermate↔trascrizione.

### 3.7 Grazer — ciclo asteroidi (manuale + trascrizione)
- Serve **4 crew** (*"these things need crew to operate, brave humans get on there"* [~36:04]).
- **Launch harvester** → va alla fascia, trova un asteroide, estrae, **torna e scarica
  automaticamente alla base**, poi riparte (*"take all the resources... automatically transfer them
  to the base and then send them back"* [~54:30]). Round-trip lungo (*"44 day roundtrip"* [~1:00]).
- Deve essere **in orbita** prima di attivare il computer di navigazione.

### 3.8 Equipaggio (Assign Crew) — trascrizione
- Assegnare crew **consuma popolazione** (*"I accidentally assigned it and we already spent it"*
  [~1:07:34]). Navi grandi/colonia richiedono **molto crew** (*"needs a lot of crew"* [V?]).
- **Scrap/disassemble** una nave **restituisce i civili** (*"disassemble it and get four civilians
  off of it"* [~1:24]).
- Su una nuova colonia: aggiungere crew permette di **minare subito**; il crew **si unisce alla
  stazione** (*"add 10 crew... get us to mining"*, *"the crew would join the space station"* [~19:xx]).
- Vincolo mining (Resources Station): ≥ **50 persone** sul corpo e ≥ **30 kW**.

### 3.9 Caricamento (Cargo vs Minerals) — trascrizione
- **Probe**: niente crew/equip/risorse (*"probes are unmanned... probes don't carry resources"* [~20:06]).
- **Waverider**: 50 t, minerali **o** equipaggiamento, "non per grandi volumi".
- **Carrack**: 1000 t; carica minerali **e** equipaggiamento (*"load the resources on the carrick"*;
  solo la Carrack può caricare un **generatore**: *"I was thinking I'd load on a generator... you can
  only do that with Carrick's"* [~59:55]).
- **Nodule NON caricabile** su nave: si costruisce solo alla base principale (*"you can't load up
  nodules, nodules just get built for the main base"* [~1:21]).
- Si può **scaricare/abbandonare** il cargo (*"you can also ditch your cargo"* [~47:04]).

### 3.10 Fighter / Defense — manuale pag. 20 + trascrizione
- **Base Fighter Reserve** (lancia i caccia) e **Orbital Laser Reserve** (attiva i laser); **non
  insieme**. Indicatore **Tracking** = n° caccia nemici.
- Decollo caccia manuale e rapido (*"half the battle is just clicking the launch fighter button
  fast"* [~27:35]); poi vista 3D di combattimento.

---

## 4. Mappa di lavoro (cosa implementare, in ordine suggerito)
Riprende e completa le tappe 6–7 di `PIANO_flotta_navi.md`, più il livello immersivo.

1. **Assign Crew + capacità reali**: crew Min/Max per nave (tabella §2), consumo/restituzione
   popolazione, vincolo "crew prima del lancio". Allineare `SHIP_CAP` ai cargo canonici.
2. **Transfer Cargo (equipaggiamento)** distinto da Transfer Minerals: Carrack/Waverider possono
   spostare equipaggiamento (es. generatori) tra basi; blocco nodule.
3. **Grazer autopilota** fedele: crew 4, ciclo fascia→estrai→torna→scarica→ripeti con ETA e
   passaggi, al posto del flag `asteroidsMined`.
4. **Flight Bays** come schermata (8 dock) + **Bunker** (protezione navi in hangar durante gli attacchi).
5. **Decollo/atterraggio come fase**: "Moon Orbit Established", AUTO LAND, messaggio "no base", stato
   IN ORBIT se non atterrata. (Grado di "cabina" da concordare: schematico o cinematografico.)
6. **Fleet Carrier lancia caccia** in orbita; integrazione con la sequenza di conquista Marte (Bug 16).
7. **Pulizia**: eventuale rimozione del trasporto Carrack automatico se sostituito dal manuale; i18n;
   tutorial aggiornato.

**Da confermare con l'utente prima di implementare** (divergenze/scelte aperte):
- Grado di immersione del decollo/atterraggio (schermata schematica vs cabina 3D).
- Se tenere l'ibrido auto+manuale o passare al solo manuale.
- Valori crew esatti dove il manuale e gli screenshot divergono (sulle Probe il crew era 0).

---

## 5. Collegamenti
- Fonti: `docs/originale/MANUALE_UFFICIALE.md`, `docs/pianificazione/help_originale.md`,
  `docs/pianificazione/PIANO_flotta_navi.md`, `docs/originale/produzione.csv`.
- Memoria: `reference_sequenza_conquista_marte_originale`, `project_bug16_sequenza_marte_rimandato`,
  `direzione_evoluzione_deuteros` (Service Bay/Craft Roster/crew sono terminologia **Deuteros**).
- Regola di fedeltà: `feedback_fedelta_originale_100`.
