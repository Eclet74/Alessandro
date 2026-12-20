# Millennium Remake – makeover grafico (prova)

Restyling del remake Blitz3D di *Millennium 2.2* (Blackwell & Demuth, Retro Remakes 2006).
Il gioco non ha sorgenti: le immagini nuove sostituiscono quelle originali mantenendo
**dimensioni identiche** e **colori-maschera** (magenta `#FF00FF`, verde `#00FF00`),
perché l'exe disegna testi e pulsanti a coordinate fisse.

Direzione artistica: realismo immersivo, "sei davvero al comando di una stazione spaziale".
Le immagini sorgente sono generate con Magnific usando gli asset originali come riferimento,
poi adattate alla geometria del gioco dagli script in `tools/`.

## Contenuto
- `assets/Graphics/` – file pronti da copiare sopra `Millennium/Graphics/` (prova: plancia di comando nelle 3 varianti + base lunare).
- `generated/` – immagini sorgente ad alta risoluzione.
- `preview/` – confronti prima/dopo catturati dal gioco reale (Wine).
- `tools/` – script di adattamento, avvio del gioco in Wine headless, decodifica SCP→ADF del floppy Amiga.

## Installazione della prova
Copiare il contenuto di `assets/` nella cartella del gioco, sovrascrivendo (fare prima un backup).
