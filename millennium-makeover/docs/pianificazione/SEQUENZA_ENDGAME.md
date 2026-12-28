# Sequenza end-game e arco della partita — Millennium 2.2

> **Fonte**: trascrizione di un longplay completo (8 video, ~8 ore totali) fornito
> dall'utente il 28/12/2026 (`M2.2_Gameplay_Transcription.txt`). È il commento parlato
> del giocatore su una partita intera: va trattato come testimonianza di una
> giocata reale, non come documentazione ufficiale. Corrobora manuale + guida benchill.
> I minutaggi nella trascrizione permettono di recuperare lo screenshot di una
> schermata specifica, se servisse verificare un dettaglio UI.

## Durata e ritmo reali
Una partita completa dura **~8 ore** di tempo reale. La distribuzione:
- **Apertura** (~1 video): base lunare, catena SolaGen (col difetto MkIII), prime sonde,
  prima dichiarazione di guerra marziana, Grazer sugli asteroidi.
- **Espansione** (~1 video): sonde ai mondi, analisi lune, prima colonia (tipicamente
  **Leda** per l'Uranio → Laser), logistica Carrack.
- **Grind centrale** (~3-4 video, la parte più lunga): ciclo ripetuto
  sonda → ricerca → S.I.O.S. → trasporto, difesa dalle ondate crescenti, accumulo minerali
  per il Fleet Carrier. **È qui che il gioco mostra la sua debolezza**: il giocatore ripete
  di continuo "repetitive", "boring", "I forgot to unload / turn mining back on", "wait a
  couple hours". Nulla è automatizzato.
- **Conquista di Marte** (Fleet Carrier + Caccia battono i 9 difensori) = **"the beginning
  of the end"**.
- **End-game scriptato** (~1 video): vedi sotto.

> **Implicazione per noi.** Il grind centrale è il difetto strutturale dell'originale e
> conferma la direzione "evoluzione a tappe verso Deuteros": l'automazione dei trasporti
> (Marinai/Service Bay) e della riattivazione mining attacca esattamente il punto dolente
> che il giocatore lamenta per ore. Da mantenere come atto 1 fedele, ma la leva di
> miglioramento è chiara.

## Sequenza end-game scriptata (autorevole)
Ordine ed eventi confermati dalla giocata (coerenti con manuale e benchill):

1. **Conquista di Marte** (Fleet Carrier + Caccia vs 9 navi). Gli attacchi si fermano.
2. Sonda sulla Terra → non succede nulla: serve prima il trigger.
3. **Bollettino: progetto del Terraformer** trovato nei vecchi computer marziani (compare
   dopo la conquista di Marte). Sblocca la ricerca **Terraforming** (categoria Supplementary).
4. Ricerca + costruzione **Terraformer**: richiede **Cromo (da Tritone, 220 t)** + poca
   energia e piccole quantità di argento/platino/uranio/rame. Non serve molto oltre al Cromo.
5. **Il Terraformer pesa 1060 t.** Il Fleet Carrier ne porta 1050, il Carrack 1000 → **non
   può essere trasportato** (10 t di troppo). Blocco deliberato.
6. **Bollettino: conversione Fleet Carrier → Juggernaut** (cargo pesante capace di portare il
   Terraformer). Avvertenza: la massa extra gli impedirà di **ripartire dopo la consegna**
   (viaggio di sola andata verso la Terra).
7. Ricerca + costruzione **Juggernaut**: la conversione richiede **solo il Fleet Carrier
   presente sulla Luna, vuoto, ~200 kW, nessun minerale** (veloce, ~4%/giorno).
8. **APPENA converti il Fleet Carrier in Juggernaut → i Marziani tornano.** Bollettino: un
   comandante di colonia segnala un'armata di fleet carrier (base marziana nascosta / flotta
   "immortale").
9. **Assalto scriptato e inarrestabile alla Luna.** I Laser ne eliminano 3-9 ciascuno ma la
   flotta è troppo grande: **la base lunare viene distrutta** — ~**600 morti**, generatore
   distrutto, risorse (platino) rubate. **Non è vincibile**: è scriptato.
   - *Tattica di sopravvivenza (dal manuale)*: nascondere un SolaGen di scorta (e idealmente
     il Terraformer) nel **Bunker** prima della conversione. L'equipaggio delle navi in orbita
     (es. i ~160 del Juggernaut) sopravvive.
10. **Recupero**: ripopolare la Luna con gli equipaggi delle navi superstiti, ricostruire
    generatore e laser.
11. Caricare il Terraformer sul Juggernaut → inviarlo sulla **Terra** → **avviare la
    terraformazione** (sola andata).
12. **Le colonie dichiarano indipendenza una a una** (spesso Leda per prima). Una colonia
    indipendente: perdi l'accesso, **le navi che vi atterrano sono perse** ("è come se
    dichiarassero guerra"), e si tengono laser/risorse. Questo taglia progressivamente le tue
    fonti minerarie → **crisi di risorse** (es. se Titan = unica fonte di Argento va
    indipendente, non puoi più costruire un altro Fleet Carrier).
13. **Attesa**: la terraformazione richiede anni di gioco. Si difende e si aspetta.
14. **Bollettino: "Earth is ready"** — il Terraformer ha finito, atmosfera stabile.
    "Serve solo una colonia e qualche volontario."
15. **Passo finale**: sonda sulla Terra → ricerca → **S.I.O.S. (colony ship) + missione di
    volontari** → atterraggio → **colonia terrestre stabilita → VITTORIA**.
16. **Finale**: cutscene (campi di grano, "you win"), tono agrodolce; poi la flotta marziana
    riappare (sono ancora là fuori). Game over / crediti.

## Dipendenza di sequenza (critica per il design)
Il giocatore deve **costruire il Terraformer e convertire il Juggernaut PRIMA** dell'ondata
di indipendenza: dopo, se la colonia-chiave (Argento) è persa, **non può più ricostruirli** e
rischia un softlock. Il gioco resta vincibile solo perché quei due passi sono già fatti prima
che le colonie se ne vadano. Se implementiamo indipendenza + assalto finale, va garantito che
il percorso di vittoria resti raggiungibile (o con margini, o impedendo l'indipendenza della
fonte di Cromo/Argento finché i pezzi critici non sono pronti).

## Stato nel nostro remake (cosa manca)
- **Presente**: Terraformer (220 Cromo), Cromo su Tritone, conquista Marte, laser monouso,
  Juggernaut/armata finale citati in `REGOLE.md`.
- **Da implementare** (additivo, atto 1): i **bollettini scriptati** nell'ordine sopra
  (Terraformer → Juggernaut → assalto/distruzione base → indipendenza → "Earth ready" →
  recolonizzazione), la **conversione Juggernaut** come step distinto, la **distruzione
  scriptata della base** con sopravvivenza via equipaggi/bunker, l'**indipendenza delle
  colonie**. Con le relative salvaguardie anti-softlock.
