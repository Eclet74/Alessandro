# Audit meccaniche — fedeltà all'originale

Confronto tra la spec `REGOLE.md` (ricostruita dall'originale) e l'implementazione in
`game/index.html`. Obiettivo: elencare cosa manca o diverge, per decidere cosa integrare.
Aggiornato dopo endgame (Marte + Terraformer), innesco al lancio navi, trasporto Carrack e Laser monouso.

Legenda: ✅ fedele · ⚠️ semplificato/divergente · ❌ mancante.

---

## Audit contro il MANUALE UFFICIALE + Project Eon (28/12/2026)

Riverifica con le fonti autorevoli integrate (`originale/MANUALE_UFFICIALE.md`,
`originale/PROJECT_EON_RISCONTRI.md`). Esito: il gioco è **ampiamente fedele** alle regole canoniche.

**Confermati fedeli dal manuale:** 7 stazioni (Energy, Life Support, Production, Defense, Resources,
Research, Flight Bays); SolaGen **MKI–MKX** (10 modelli, `GEN`); Fleet Carrier **escluso** dal
trasporto minerali (`TRANSPORT_TYPES` = carrack+waverider → "solo equipaggiamento"); Laser orbitale
**monouso**; **Juggernaut = Fleet Carrier modificato** per il Terraformer (end-game); Produzione
**solo sulla Luna**; **Cromo su Tritone**; soglia mining **≥50 persone + 30 kW** (mostrata; sulla
Luna pop iniziale 100, quindi sempre soddisfatta); sequenza di fine partita (ritorno marziano,
indipendenza colonie, Terra pronta, ri-colonizzazione).

**Deviazione CORRETTA (28/12/2026):**
- **Capacità dei noduli.** Era `popCap:40` per nodulo, senza tetto. Il manuale: **1 nodulo = 100
  persone**, Luna **fino a 600** (6 alloggi). Corretto: `EFFECTS.nodule.popCap=100`, `pop.cap`
  limitato a **600**, nodulo `max:5` (stazione principale 100 + 5 noduli = 600). Badge "maxed"
  dedicato (`nodulesFull`).

**Deviazione CORRETTA (28/12/2026, scelta dell'utente: fedele):**
- **Sonda pre-ricercata.** Manuale: all'inizio sono già costruibili **probe, SolaGen MKI, nodulo**
  (già ricercati). Prima la probe era `st:"research"`. Ora `researchDone` parte con `['probe']`:
  la Sonda è **costruibile da subito** (come SolaGen MKI, già installato, e nodulo), e il nodo
  "Tecnologia Sonda" risulta già completato — così il **gate del Grazer** (che la richiede) resta
  valido e il Grazer diventa la prima ricerca reale. Il tutorial insegnava comunque la ricerca col
  **Reattore** (non con la sonda), quindi nessuna perdita didattica; aggiornato l'hint del Grazer e
  garantita la retro-compatibilità dei salvataggi (la probe viene aggiunta se assente).

**Deviazioni CORRETTE (28/12/2026, "semplificazioni"):**
- **C.T.R. (Civilization Technology Rating).** Mancava del tutto (manuale, icona Log). Aggiunto:
  `ctrStat()` = navi in servizio + colonie (Luna inclusa) + popolazione totale, con chip **CTR**
  nella barra di stato in alto e tooltip bilingue. Parte da 101 e cresce con colonie/navi.
- **Requisiti mining reali.** Erano hardcoded (`✓ 100 kW` / `✓ 100` fissi) e il toggle non aveva
  vincoli. Ora il settore Risorse mostra energia e popolazione **effettive** (verde se ≥ soglia,
  ambra se sotto) e `economyTick` produce solo con **pop ≥ 50 e capacità ≥ 30 kW** (manuale,
  Resources Station). Sulla Luna di norma sempre soddisfatti; se la popolazione crolla (epidemia/
  deficit) l'estrazione ora si ferma davvero.

**Restano semplificazioni accettate (non violano le regole):** modello popolazione delle colonie non
individuale (le colonie estraggono soltanto; la soglia 50/30kW non è applicata per-singola-colonia,
ma ogni colonia ha 1 nodulo=100 e una Energy Station, quindi sempre ≥50 e ≥30 kW); albero di ricerca
a 12 tecnologie (copre navi/armi/energia/supplementi canonici, senza i molti sotto-livelli
dell'originale); propagazione epidemia semplificata. Lo step "Analizza dati sonda" (Probe→Ricerca→
Colonia) **è presente** e funzionante. Vedi §9.

---

## Già fedele (✅)

- Ciclo Energia → Miniere → Produzione → Ricerca, avanzamento a ore/giorni, tasto EVENTO.
- Generatori SolaGen Mark I–X con calo di potenza per distanza dal Sole; **difetto del Mark III**
  (esplode e distrugge tutti i generatori) implementato (`mk3Day`/`mk3Failed`).
- Probe → esplorazione → rivelazione minerali/abitabilità; gli asteroidi distruggono le sonde.
- Colonie che estraggono minerali (incluso il Cromo per il Terraformer).
- Minaccia marziana a ondate crescenti (1 → +1 per ondata, max 10); gli attacchi distruggono i
  generatori; il Bunker li ripara; i Fighter/Laser neutralizzano gli incursori.
- Epidemia (febbre marziana) fermata dal Vaccino.
- Laser richiede Uranio. Waverider dimezza i tempi di viaggio. Terraformer costa Cromo.
- **Grazer → fascia di asteroidi** (appena integrato): il Grazer neutralizza la fascia ed estrae
  **Rame e Platino** (REGOLE §12). Guidato nel tutorial fino alla neutralizzazione.

---

## Divergenze / mancanze da valutare

### ✅ 1. Fleet Carrier + conquista di Marte → sblocco del Terraformer  *(RISOLTO)*
Spec (§1, §6, §12): il **Fleet Carrier** porta i Fighter (fino a 30) a **conquistare Marte**; solo
dopo la conquista **si scopre il Terraformer**. Nel finale una colonia/arma lo porta sulla Terra.
- **Integrato**: Marte non è più colonizzabile ma va conquistato con un Fleet Carrier + almeno 10
  Caccia (azione `attackMars`); l'assalto consuma Carrier e Caccia e, alla conquista
  (`marsConquered`), **ferma del tutto gli attacchi** e sblocca la terraformazione. Il Fleet Carrier
  ha finalmente uno scopo. Guidato da tutorial, milestone e hint dell'advisor.

### ✅ 2. Trasporto del Terraformer sulla Terra  *(RISOLTO)*
Spec (§1, §12): il Terraformer va **trasportato sulla Terra** con un Carrier/Juggernaut (atterraggio
di sola andata) prima di avviare la terraformazione.
- **Integrato**: costruito il Terraformer, va consegnato sulla Terra con un Carrier (azione
  `deliverTerra`, sola andata, consuma un Carrier). Il gate finale è centralizzato in `canTerraform()`
  = Terraformer costruito + Marte conquistato + Terraformer consegnato.

### ✅ 3. Innesco degli attacchi marziani  *(RISOLTO)*
Spec (§12): gli attacchi **scattano lanciando navi dalla Luna** (l'attività allerta i Marziani), poi
iniziano qualche mese dopo l'avviso.
- **Integrato**: il primo lancio di navi dalla Luna (sonda, Grazer, S.I.O.S.) fissa `marsAlertDay` e
  **anticipa l'avviso** a ~10 giorni dopo (`alertMars()`). Il timer fisso `T.warnDay` resta solo come
  **salvaguardia**: un giocatore che non lancia mai nulla viene comunque individuato (non si può evitare
  del tutto la minaccia restando passivi). Il preavviso ora cita l'attività delle nostre navi quando è
  stata questa a innescare l'allerta.

### ✅ 4. Trasporto minerali dalle colonie (Carrack)  *(RISOLTO)*
Spec (§6, §11): le colonie **non producono**, estraggono soltanto; i minerali vanno **spediti alla
Luna con navi da trasporto** (Carrack), hangar max 8 navi.
- **Integrato**: ogni colonia estrae in un **deposito locale** (`colonyStore`, cap 600) che raggiunge
  la Luna solo tramite la **flotta Carrack** (throughput 24 unità/g per nave). Senza Carrack i minerali
  restano fermi alla colonia; la flotta va dimensionata sull'estrazione. **Hangar max 8** (`MAX_CARRACK`,
  stato di produzione `maxed`). Il pannello colonia mostra flotta, estrazione e deposito in attesa;
  guidato da milestone, hint dell'advisor e descrizione della ricerca Carrack.

### ✅ 5. Laser orbitale "a consumo"  *(RISOLTO)*
Spec (§12): il Laser orbitale elimina 3–10 incursori (media 6,5) e **si consuma** (monouso).
- **Integrato**: i Fighter restano difesa permanente; il Laser orbitale ora è **monouso** — si spara solo
  quando gli incursori sfondano i Fighter, elimina 3–10 incursori (`LASER_MIN/MAX`) e si consuma
  (`built.laser--`). Si usano solo i Laser necessari a fermare l'ondata. Il pannello difesa e la ricerca
  spiegano la natura monouso; i messaggi d'attacco indicano quanti Laser sono stati esauriti.

### ⚠️ 6. Prerequisiti / bilanciamento puntuali  *(impatto basso-medio)*
- **S.I.O.S.**: spec (§12) richiede un generatore **Mark IX**; nel gioco è gated dalla ricerca Carrack.
- **Cromo**: spec (§12) solo su **Tritone**; nel gioco è su Urano/Nettuno (modello senza lune).
- **Popolazione colonie**: spec (§12) parte da 16, soglia mineraria a 50, noduli Luna espandibili a 6;
  nel gioco il modello popolazione è semplificato.

### ⚠️ 7. Finale drammatico  *(impatto medio, narrativo)*
Spec (§12): dopo la conquista di Marte e il Terraformer, un'**armata di 240 Fighter** attacca la Luna,
le colonie dichiarano **indipendenza** una a una, poi vittoria. Esiste già l'SFX `Independance.mp3`
inutilizzato.
- **Nel gioco**: vittoria = terraformazione al 100%, senza la sequenza finale.

### 🟡 8. Combattimento interattivo / BattleGrid 3D  *(prototipo fatto)*
Spec (§8): i combattimenti avvengono su una **griglia di battaglia** con Fighter autonomi (il
giocatore guarda, non pilota).
- **Nel gioco**: l'esito resta **calcolato** da `resolveAttack`, ma ora una **BattleGrid olografica**
  (overlay `#battle`, canvas procedurale ~in stile STILE.md) ne mette in scena il risultato: incursori
  marziani in arrivo, Caccia che intercettano, Laser orbitali che sparano, incursori a segno, verdetto
  (RESPINTO / SFONDAMENTO). Fedele allo spirito "si guarda, non si pilota", peso quasi nullo (nessuna
  libreria). Pulsante Salta / Esc. Da rifinire: resa grafica, eventuale toggle per disattivarla.

### ⚠️ 9. Altre semplificazioni emerse dalla riverifica completa  *(impatto vario)*
Riletta `REGOLE.md` a fronte dell'implementazione aggiornata, restano semplificate (non bug, scelte):
- **Albero di ricerca** (§9): l'originale ha molte ricerche multi-livello con bonus % (NanoSyphon,
  Assembler, OreRefine, NoMiss, scudi, inerzia…); il nostro albero è ridotto a ~12 voci. *(contenuto)*
- **Ripopolamento colonie** (§5): smantellare un Carrack/Waverider per ripopolare una colonia a 0
  colonisti — non implementato.
- **Soglie miniere per colonia** (§3): 70 kW + 7/50 addetti per colonia; da noi l'estrazione è un
  interruttore globale legato all'energia della Luna, non ai singoli addetti/colonia.
- **Probe Data come passo di ricerca** (§7): nell'originale l'arrivo della sonda va poi "ricercato";
  da noi l'arrivo rivela subito risorse e abitabilità (semplificazione accettata).
- **Modello popolazione** (§12): parte da 16, cresce verso soglia 50; noduli Luna espandibili a 6.
- **Punteggio / Log Book (C.T.R.)** (§12): navi + colonie + popolazione, 100% con una colonia su ogni
  mondo abitabile — nessuna schermata punteggio.
- **Diffusione epidemia** (§12): nell'originale si propaga via navi in arrivo da Leda; da noi è un
  focolaio lunare semplice.
- **Viste 3D** (base hub, volo, BattleGrid, primo piano pianeti): vedi `PIANO_3D.md`.

> Le voci qui sono semplificazioni di design, non divergenze che tradiscono le regole: il **ciclo
> fedele** (energia → miniere → produzione → ricerca → esplora → colonizza → difenditi → Marte →
> Terraformer → Terra) è ora completo e aderente a REGOLE.md.

### ✅ 10. Ricerca Caccia indipendente dal Laser  *(RISOLTO — era una divergenza)*
Spec (§9, righe 235-236; §1 flotta iniziale): **Fighter** e **Satellite/Laser orbitale** sono due
sblocchi **indipendenti**; in Normale si parte addirittura con 5 Fighter già pronti. Non esiste
nessuna catena "Laser → Caccia".
- **Prima**: la ricerca "Caccia" era vincolata (`req:"laser"`) e la descrizione di "Armi Laser"
  affermava (erroneamente) di abilitare anche i Caccia, rendendo il pulsante "Caccia" apparentemente
  senza scopo dopo aver ricercato il Laser.
- **Ora**: "Caccia" e "Armi Laser" sono due ricerche **indipendenti**, entrambe disponibili da inizio
  partita; descrizioni corrette (il Laser sblocca il Laser Orbitale, la ricerca Caccia sblocca i
  Caccia). Fedele a REGOLE.md.
- **Nota aperta** (non fatta): l'originale fornisce 5 Fighter iniziali in Normale; da noi si parte a 0.

---

## Proposta di priorità

1. ~~Fleet Carrier → conquista Marte → sblocca Terraformer (#1) + consegna Terraformer (#2)~~ — **FATTO**.
2. ~~Innesco attacchi al lancio navi (#3)~~ — **FATTO**.
3. ~~Trasporto colonie via Carrack (#4)~~ — **FATTO**. ~~Laser a consumo (#5)~~ — **FATTO**.
4. Rifiniture di prerequisiti/bilanciamento (#6), finale narrativo (#7), battaglia interattiva (#8),
   altre semplificazioni (#9). Nessuna è una divergenza dalle regole: il ciclo fedele è completo.
