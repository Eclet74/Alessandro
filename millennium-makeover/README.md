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
  - plancia di comando (normale, allarme, comunicazione) e titolo;
  - scene fotorealistiche: base lunare, colonia, rampe di lancio, habitat, risorse, ritratti delle razze, cupola di difesa, hangar;
  - pannelli e pulsanti ricolorati con la palette della plancia (grafite / bianco caldo);
  - **barra delle icone ridisegnata** (13 icone vettoriali in alta definizione, stato acceso in ambra).
- `generated/` – immagini sorgente ad alta risoluzione.
- `preview/` – confronti prima/dopo catturati dal gioco reale (Wine).
- `tools/` – script di adattamento, avvio del gioco in Wine headless, decodifica SCP→ADF del floppy Amiga.

## Icone
`tools/make_icons.py` ridisegna `IconBar48x48.png` da zero: simboli a tratto metallico su
pannello di grafite spazzolata, versione accesa in ambra al passaggio del mouse, riga dei
simboli su magenta per la maschera. Disegnate a 4× e ridotte, quindi nitide alla risoluzione del gioco.
Rigenerazione: `deckify.py <orig>/Graphics <out>/Graphics IconBar48x48.png` poi `make_icons.py <orig>/Graphics <out>/Graphics`.

## Installazione della prova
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
Browser richiesti: Chrome/Edge 137+, Firefox 131+ o Safari 18.4+.
