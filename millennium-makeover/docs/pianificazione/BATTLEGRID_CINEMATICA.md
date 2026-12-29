# BattleGrid più cinematica — info dalla trascrizione + raccomandazioni

> Scopo: raccogliere dall'originale (trascrizione gameplay + screenshot + REGOLE §8) tutto ciò che
> serve a rendere la nostra BattleGrid (`playBattle` in `game/index.html`) più **cinematica**,
> restando fedeli al principio canonico: **si guarda, non si pilota** (droni autonomi) — ma con una
> messa in scena più forte. Fonti: trascrizione `M2.2_Gameplay_Transcription.txt`, screenshot conquista
> Marte, `docs/REGOLE.md` §8.

## 1. Stato attuale (cosa già facciamo bene)
`playBattle(data)`: canvas olografico con griglia prospettica che converge su Marte, campo stellare,
disco di Marte al punto di fuga, base lunare con **scudo a cupola**, incursori con tre destini
(**F** = fermato dai Fighter, **L** = fermato dal Laser, **T** = sfondamento) + esplosioni, **shake**,
**red flash**, **shield pulse**. Buona base astratta; mancano respiro cinematografico, backdrop del
pianeta e la lettura "IFF" verde/rosso dell'originale.

## 2. I DUE modi visivi dell'originale (da fondere, non copiare)
L'originale alterna due schermate di combattimento. La nostra versione può **citare entrambe** in
un'unica sequenza cinematica.

**A) Griglia laser orbitale** (screenshot: INSTALLATION Titan — "ACTIVATE LASER"):
- Griglia radar a **ragnatela** (cerchi concentrici + raggi), bersagli come **puntini rossi** vicino
  al centro (il corpo difeso), pannello **"LASER ACTIVATED / TARGETS LOCKED"**.
- Contatori laterali: **BASE FIGHTER RESERVE**, **ORBITAL LASER RESERVE**, **TRACKING: N**, barra **ALERT**.

**B) Dogfight 3D in cabina** (screenshot Fleet Carrier + difesa colonie):
- Vista **cockpit** con **mirino**, **RANGE: NNNm**, radar in basso, il **pianeta enorme sullo sfondo**
  (*"amazingly high-definition Mars planet in the background"* [V7 1:05:27]).
- IFF: **verde = tuoi caccia impegnati**, **rosso = caccia nemici** (manuale). *"hard to aim your
  little cockpit here"* [37:52]; *"it's No Man's Sky"* [28:15].

## 3. Meccaniche che danno il ritmo (REGOLE §8) — guidano la regia
- Prima ondata **1 nemico**, **+1 per ondata fino a 10**; poi più navi per ondata (*"now they're
  sending two ships per wave"* [1:11:51]; *"one laser per wave of Martians, maybe two"* [23:54]).
- **~15 secondi per reagire**; un nemico regge **~20 colpi**.
- **Laser orbitale**: elimina **3–10 nemici (media 6,5)** e **si consuma** (serve Uranio); *"need 10
  per laser"* [1:02:23]. Caccia e laser **non insieme**.
- **Bunker**: ciò che è dentro è al sicuro dagli attacchi (*"anything in your bunker is safe"* [1:02:05];
  *"they can destroy your ships in your hangar... that's what the bunker is for"* [V7 1:03]).
- Finale: armata di **240 Fighter** attacca la Luna (ondata estrema → scena culminante).

## 4. I "battiti" emotivi del giocatore (da amplificare in scena)
Dalla trascrizione, cosa rende memorabile il combattimento:
- **Tensione da reazione**: *"there's like a timer on clicking the buttons... all down to your mouse
  reaction speed"* [55:41/56:05]. → senso di urgenza, conto alla rovescia.
- **Nemico che non molla**: *"they're putting all their life into it, every little mutant on Mars
  trying to defend their planet"* [V7 1:05]; un **ACE** nemico difficile da colpire [V7 1:05:44].
- **Superiorità tecnologica**: *"we just seem to have way more DPS than they do, superior lunar
  technology"* [1:03:47] — i tuoi droni dominano quando sei avanti.
- **Troppi nemici**: *"it's not that we can't shoot them down, there's just too many of them"* [47:41].
- **Perdita di un caccia**: tensione del *"we still haven't lost one"* [1:17:03] vs *"we died, we lost
  one"* [V7 1:04:38]. Ogni perdita pesa.
- **Trionfo**: *"another one bites the dust"* [V7 1:09]; chiusura con bollettino di esito.

## 5. Raccomandazioni concrete per rendere `playBattle` più cinematica
Idee implementabili sul canvas esistente, in ordine di impatto/sforzo:

1. **Backdrop del pianeta in HD**: sostituire/ingrandire il piccolo disco di Marte con un **lembo di
   pianeta grande** che incombe sullo sfondo (riusare l'estetica dell'immagine Terra/Marte dell'intro),
   con alone atmosferico. È il singolo cambiamento che più "fa cinema" (lo dice anche il giocatore).
2. **Regia a più stadi** (3 beat invece di uno):
   - *Establishing*: inquadratura larga con **griglia radar + TRACKING: N** e **lock rossi** (cita il
     modo A), 1–2 s, con barra **ALERT**.
   - *Engagement*: push-in verso il dogfight; i caccia **verdi** intercettano i rossi con **tracer**
     e passaggi curvi; i laser come **raggi** dal basso.
   - *Resolution*: esito + bollettino (ONDATA/FERMATI/SFONDATI), stacco.
3. **IFF verde/rosso canonico**: tuoi Fighter **verdi**, incursori **rossi**; i laser **ciano/bianco**.
   Aumenta leggibilità e fedeltà.
4. **Camera viva**: lieve **push-in** e **parallasse** del campo stellare; **shake** proporzionale allo
   sfondamento (già presente, da legare alla camera); breve **slow-mo** sull'ultimo kill dell'ondata.
5. **Reticoli di lock**: quadratini di **targeting** che agganciano i rossi prima del colpo (cita il
   "TARGETS LOCKED"); contatore **TRACKING** che scende.
6. **Escalation visiva per ondata**: numero di incursori legato alla meccanica (1→10→multipli);
   nelle ondate alte, cielo più affollato; per il **finale (240 Fighter)** una scena molto più densa.
7. **Beat sulla perdita**: se un Fighter viene perso, micro-flash + voce/sfx dedicata (abbiamo già sfx).
8. **Nemico "ace"**: in ondate avanzate, un incursore rosso più grande/veloce che resiste a più colpi
   (regge ~20) prima di esplodere — piccolo climax.
9. **Sfondamento (T)**: red flash sulla base + crepa sullo scudo; se lo scudo regge, impatto assorbito.
10. **Audio**: stinger d'allarme all'ingresso (ALERT), ronzio dei laser, boom dei kill, silenzio-stacco
    prima del bollettino.

## 6. Da concordare con l'utente
- **Grado di astrazione**: restare olografici/stilizzati (coerente con l'attuale) oppure spingere verso
  il **dogfight 3D in cabina** (più vicino allo screenshot, più costoso).
- Se la BattleGrid cinematica serve **anche** alla sequenza di conquista di Marte (Bug 16) — probabile
  riuso. Vedi `reference_sequenza_conquista_marte_originale`.
- Quanto allungare la sequenza (oggi è breve): più cinema = più secondi, con **skip** sempre disponibile.

## 7. Collegamenti
- Codice: `playBattle`/`hideBattle` in `game/index.html`; dati esito `battleReel`.
- Spec: `docs/REGOLE.md` §8. Screenshot/sequenza: `reference_sequenza_conquista_marte_originale` (memoria),
  `GESTIONE_VEICOLI_FEDELE.md` (Fleet Carrier lancia caccia). Fedeltà: `feedback_fedelta_originale_100`.
