# Millennium Remake – makeover grafico (prova)

Restyling del remake Blitz3D di *Millennium 2.2* (Blackwell & Demuth, Retro Remakes 2006).
Il gioco non ha sorgenti: le immagini nuove sostituiscono quelle originali mantenendo
**dimensioni identiche** e **colori-maschera** (magenta `#FF00FF`, verde `#00FF00`),
perché l'exe disegna testi e pulsanti a coordinate fisse.

Direzione artistica: realismo immersivo, "sei davvero al comando di una stazione spaziale".
Le immagini sorgente sono generate con Magnific usando gli asset originali come riferimento,
poi adattate alla geometria del gioco dagli script in `tools/`.

## Contenuto
- `assets/` – file pronti da copiare sopra la cartella del gioco:
  - plancia di comando (normale, allarme, comunicazione), titolo, sfondi di intro e menu, nomi degli autori nell'intro;
  - scene fotorealistiche: base lunare, colonia, rampe di lancio, habitat, risorse, ritratti delle razze, cupola di difesa, hangar;
  - pannelli e pulsanti ricolorati con la palette della plancia (grafite / bianco caldo);
  - texture di pianeti, Sole, anelli e Via Lattea in 2048×1024 da mappe reali (Solar System Scope, CC BY 4.0);
  - **barra delle icone ridisegnata** (13 icone vettoriali in alta definizione, stato acceso in ambra);
  - sprite dei pianeti (`planets.png`) renderizzati in 3D dalle stesse mappe, con luce coerente e anelli di Saturno;
  - wireframe olografici di base e colonia senza alone scuro; selezioni dei moduli semitrasparenti
    (tinta a righe alternate, il gioco non gestisce l'alfa), bunker, terraformatore, nebulose, immagine d'aiuto.
- `generated/` – immagini sorgente ad alta risoluzione.
- `preview/` – confronti prima/dopo catturati dal gioco reale (Wine).
- `tools/` – script di adattamento, avvio del gioco in Wine headless, decodifica SCP→ADF del floppy Amiga.

## Icone
`tools/make_icons.py` ridisegna `IconBar48x48.png` da zero: simboli a tratto metallico su
pannello di grafite spazzolata, versione accesa in ambra al passaggio del mouse, riga dei
simboli su magenta per la maschera. Disegnate a 4× e ridotte, quindi nitide alla risoluzione del gioco.
Rigenerazione: `deckify.py <orig>/Graphics <out>/Graphics IconBar48x48.png` poi `make_icons.py <orig>/Graphics <out>/Graphics`.

## Sprite e sovrimpressioni
- `make_planet_sprites.py`: 9 pianeti × 4 dimensioni, stesse posizioni del foglio originale; sfere ombreggiate
  con supersampling 4×, atmosfera sul bordo, Terra "bruciata" in rosso come nell'originale.
- `make_overlays.py`: il nero e il magenta restano trasparenti. I pixel scuri dell'antialiasing originale
  venivano disegnati opachi e sporcavano la foto, quindi ora le linee sono nette. Il riempimento rosso pieno
  delle selezioni è diventato una riga sì e una no, così la base resta visibile sotto.
- `make_help_base.py`: ricava `Help/hlpMoonBase.png` da una schermata del gioco e numera i moduli.
- Lasciati com'erano: bagliori di particelle (Bomb, engineflare, Shadow), elementi da pochi pixel
  (moons, EnergyOn, camButtons, Sun25x25), puntatore del mouse, fotogrammi gen0-7.

## Audio
Tutti i suoni sono rifatti, con gli stessi nomi di file (l'exe li carica per nome).
- **Musica**: tre brani di Kevin MacLeod (CC BY 4.0) al posto dei moduli tracker. Il gioco
  accetta solo `.mod`/`.xm` (FMOD FMUSIC), quindi `tools/make_music.py` incapsula un estratto
  in loop in un modulo XM: due campioni a 16 bit (sinistro e destro, 24 kHz), lanciati una volta
  e lasciati girare. Volume tarato sull'originale (RMS misurato sull'uscita audio del gioco in Wine).
- **Avvisi del computer di bordo e interfaccia**: sintetizzati da `tools/make_sfx.py` come una
  famiglia coerente (campane FM pulite, pad, riverbero da ambiente metallico).
- **Armi, battaglia, macchinari**: registrazioni CC0 di rubberduck (OpenGameArt), rielaborate;
  i suoni ambientali sono loop senza scatti.
- `clickerx.wav`, chiamato dalla versione 1.21 ma assente nel pacchetto originale, ora c'è.
- `preview/ascolto_audio.html`: pagina per ascoltare ogni suono prima/dopo.
- Crediti completi in `assets/CREDITI.txt`.

## Installazione della prova
`assets/dplayx.dll` è un sostituto minimo di DirectPlay (sorgente in `tools/dplayx_stub/`). Il runtime Blitz3D
lo importa solo per il gioco in rete, che Millennium non ha. Accanto a `millennium.exe` evita che Windows 8/10/11
chieda di installare la funzionalità DirectPlay. Senza la funzionalità il gioco non partirebbe (errore 0xc0000022).
Copiare il contenuto di `assets/` nella cartella del gioco, sovrascrivendo (fare prima un backup).

## Versione giocabile nel browser
Il gioco originale (exe Windows, Blitz3D/DirectX 7) gira nel browser dentro
[Boxedwine](https://github.com/danoon2/Boxedwine) compilato per WebAssembly (build JIT
single-thread, Emscripten 5.0.7), in `web/engine/`.

Assemblaggio (servono la cartella del gioco e il filesystem Wine per il web,
`TinyCore15Wine11.0-web.zip`, da https://boxedwine.org/v2/66/):

```bash
tools/build_web.sh /percorso/Millennium /percorso/TinyCore15Wine11.0-web.zip ./dist
cd dist && python3 -m http.server 8000   # poi apri http://localhost:8000/
```

`build_web.sh` applica il makeover (`assets/`) a una copia del gioco, lo impacchetta in
`millennium.zip` e lo affianca al motore e al filesystem Wine. Non c'è bisogno di
installare niente: basta un hosting statico (anche GitHub Pages, ma il file Wine supera
il limite di 100 MB di Git e va caricato altrove, ad es. come asset di una release).

Verificato in Chromium headless: intro 3D, menu, plancia e base lunare funzionano
(con rendering software ~5-6 FPS; con una GPU reale è molto più fluido).
Audio nel browser: il link di avvio imposta `audioFreq=22050`, il massimo che Boxedwine
accetta (il predefinito sarebbe 11025 Hz). Verificato che la musica esce dal browser.
Browser richiesti: Chrome/Edge 137+, Firefox 131+ o Safari 18.4+.
