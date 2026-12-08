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
- Tutti i testi nel gioco sono in inglese; i font vengono da Google Fonts (SIL OFL).
- Non committare il D64 originale né il pacchetto grafico derivato (`data/hd`): si
  consegnano solo nello zip.
- L'utente comunica in italiano.
