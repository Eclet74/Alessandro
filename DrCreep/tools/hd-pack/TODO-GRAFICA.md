# Sessione grafica: cose da rivedere

## Segnalate dall'utente

1. **Pavimentazioni (gfx 27-29)**: i bordi sono seghettati dove le passerelle finiscono o hanno buchi.
   Sostituirle con piastrelle di pietra grezza.
2. **Pali per scendere (gfx 36, 39, 50, 52)**: la colorazione è strana e sembrano segmenti ripetuti.
   Non si integrano con l'ambiente isometrico: sembrano asset 2D piatti incollati sopra.
3. **Cabina del teletrasporto (gfx 111)**: la prospettiva non corrisponde a quella dell'ambiente
   e manca l'apertura in cui entra il personaggio.
   - La nuova cabina deve avere un vano/porta frontale; ora il personaggio sparisce dietro la cabina.
   - Va rifatto anche `gfx_111_luce.png`, l'oblò colorato con la destinazione: posizione nella
     nuova immagine, regola `luce gfx 111 1 1 1` in hd.txt.
4. **Sfondo (backdrop.png)**: deve essere un muro continuo come nella parte destra, così da
   dare l'illusione dell'interno di un castello (niente finestre o aperture verso l'esterno a sinistra).
5. **Schermata iniziale e schermata delle istruzioni** (tastiera/joystick): vanno ricreate in
   stile moderno, coerente con il resto della grafica.
   - Titolo con porte e testi "The Castles of Doctor Creep / by Ed Hobbs / nome castello /
     press action or menu": ora le porte sono HD, mentre i testi e lo sfondo nero sono originali.
   - Immagini delle istruzioni: `keyboard.bmp` e `joystick.bmp`. Aggiungere il nuovo tasto porta
     (Shift destro / 9 del tastierino).

## Notate durante i test

- **Cicli di camminata**: generare con Magnific veri cicli di 3 pose diverse (passo, gambe unite,
  passo opposto) per giocatore, mummia e Frankenstein. Quelli attuali hanno pose troppo simili.
  Direzioni: giocatore 3-5 destra / 0-2 sinistra; mummia 78-80 destra / 75-77 sinistra;
  Frankenstein 132-134 destra / 135-137 sinistra.
- **Cannone a raggi**: il binario (gfx 109) risulta una colonna di pezzi impilati; le frecce
  del comando (gfx 95/96 e vicini) sono ancora grigie e originali.
- **Macchina dei fulmini**: i pali/supporti sopra le sfere sono ancora grafica C64 (zig-zag viola/bianco).
- **Scale (gfx 40-44)**: sono bianche e squadrate, servono legno o ferro battuto.
- **Timer del campo di forza (gfx 63)**: il quadrante deve lasciare leggibili le cifre del
  conto alla rovescia (gfx 64, che resta originale perché cambia durante il gioco).
- **Sprite 38** (scivolata sul palo): ora usa la posa "esultanza" con le braccia alzate.
  Serve una posa dedicata aggrappata al palo.
- **Mappa del castello**: è ancora tutta originale.
- **ID ancora senza versione HD**: 10-21, 37, 42, 45, 55, 56, 64, 65, 113 (solo colore),
  115-120, 123, 124, 146-150, 155, 157-159.

## Promemoria tecnici

- Magnific, piano gratuito: 20 immagini al giorno, riferimenti solo di tipo `image`.
  I download arrivano da `pikaso.cdnpk.net`.
- Rigenerare il pacchetto: `python3 build_hd_pack.py drcreep.d64 uscita --preview anteprima.png`.
- Sorgenti AI su fondo magenta `#FF00FF` in `sorgenti_ai/`.
