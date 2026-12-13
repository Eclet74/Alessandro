# Istruzioni per Claude

## DrCreep - grafica HD

Ogni volta che si interviene sulla grafica del gioco (asset in `DrCreep/tools/hd-pack`,
renderer `DrCreep/src/hd`, schermate, prompt per immagini AI), consultare prima e usare come
guida i riferimenti in `DrCreep/tools/hd-pack/riferimenti/`:

- `OBIETTIVO-GRAFICO.md` - caratteristiche da raggiungere (leggerlo sempre)
- `obiettivo-1.webp`, `obiettivo-2.webp` - livello di dettaglio e integrazione delle stanze
- `mood-1.webp` - atmosfera, palette e personaggi

Nei prompt delle immagini generate riprendere stile, palette e luci descritti lì; quando
possibile caricare le immagini di riferimento come riferimento di stile.

Altre regole del progetto:
- Versione: a ogni nuova implementazione aumentare `DRCREEP_HD_VERSION` in `DrCreep/src/version.h`
  (MINOR per nuove funzioni o step grafici, PATCH per correzioni) e aggiungere una riga in
  `DrCreep/tools/hd-pack/VERSIONI.md`. La versione compare nel menu e nei titoli di coda (F5).
- Crediti: i titoli di coda (F5) sono in `cHDRenderer::creditsDraw` (`DrCreep/src/hd/hdRenderer.cpp`);
  aggiornarli quando si aggiungono asset, musiche, font o librerie di terzi.
- Tutti i testi nel gioco sono in inglese; i font vengono da Google Fonts (SIL OFL).
- Non committare il D64 originale né il pacchetto grafico derivato (`data/hd`): si
  consegnano solo nello zip.
- Builds (user instruction, 13/12/2026): given the size the game has reached, ask the user
  before creating a new build (full HD pack rebuild, Windows build and the zip to deliver).
  When a build is made, the zip is always the complete package: exe, `data/hd`, the `.d64`,
  `mappe-castelli` and `LEGGIMI-HD.txt`.
- L'utente comunica in italiano.
- All notes written in repository files (TODO, version history, reference notes, code
  comments, docs) must be in English, not Italian (user instruction, 10/12/2026).
