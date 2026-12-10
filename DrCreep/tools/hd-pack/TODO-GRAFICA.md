# Sessione grafica: cose da rivedere

Obiettivo finale di stile: vedi riferimenti/OBIETTIVO-GRAFICO.md (immagini obiettivo-1/2).

**Riscrittura del renderer (8/12/2026)**
- Step 1 FATTO: profondita' - gli sprite non vengono piu' ritagliati con le sagome C64; davanti/dietro
  per immagini HD via "davanti gfx ID". Il personaggio sale davanti alle scale.
- Testi FATTO: tutte le scritte del gioco con font TrueType (Cinzel / Josefin Sans), tutto in inglese.
- Step 2 FATTO: botole (chiusa/apertura/aperta), comando botola (spie e leva), leva dei fulmini.
- Step 3 FATTO: campanelli (placca gialla, pulsante col colore della porta, premuto a porta aperta),
  timer del campo di forza (quadrante ottagonale, spie del conto alla rovescia e lancetta), comando del
  cannone (frecce su/giu' accese), comando del nastro (frecce e leva). Da verificare in gioco il
  comando del nastro (provato solo l'aspetto a riposo).
- Step 4 FATTO: nastro a strisce gialle e nere con rulli animati, cremagliera dentata del cannone,
  emettitore rosso a "U" del campo di forza (acceso/spento col timer), tomba egizia della mummia
  (sarcofago d'oro, si apre quando la mummia esce), mappa HD (carta da progetto, stanze in pietra
  colorate, porte illuminate) e tempo con font TrueType (mappa, fuga, record).
  Restano: bara di Frankenstein (immagine AI attuale, da migliorare), porta d'uscita (tetto a
  gradini C64), ingranaggio del cannone sulla cremagliera.

**8/12/2026: fatti i punti 1-5 e i cicli di camminata** (vedi sotto). Restano le voci "Notate durante i test" non segnate come fatte.

## Next sprite rework (user requests, 10/12/2026)

- **More shaded, three-dimensional sprites**: in the prompts ask for volumes modelled by light and
  shadow (light from the upper left like the rooms, form and cast shadows, no flat cartoon
  colours), so the characters blend with the rooms (see riferimenti/OBIETTIVO-GRAFICO.md).
- **Mummy**: bandages more beige / aged linen; now they are too green.
- **Player**: the frames are fine, but it should be redrawn with more three-dimensionality. It holds
  something like a torch: either add a translucent light beam or remove it.
- **Second player**: make it more distinct, turning it into a woman (as in the reference
  riferimenti/mood-1.webp).
- DONE (0.20.0) - **Death pose with two hats** (one on the head, one beside the body) and a boot in
  place of an arm: replaced by the clean lying figure of death_c.jpg (stars now above the head).
- **Walker stride**: the game moves the mummy and Frankenstein 2 px per frame with 3 frames per
  cycle: in the stride poses the feet must be only a few pixels apart (about 4 on a 20 px
  figure), otherwise the feet slide. legrig.narrow_stride closes the generated strides; better
  to ask for short, shuffling steps in the prompt already.

## Segnalate dall'utente

1. FATTO - lastre di pietra procedurali con bordi obliqui lisci; buchi dei pali (buco_37) e scale che
   attraversano le passerelle (gfx 44) ridisegnati.
   **Pavimentazioni (gfx 27-29)**: i bordi sono seghettati dove le passerelle finiscono o hanno buchi.
   Sostituirle con piastrelle di pietra grezza.
2. FATTO - cilindro di ferro continuo (gfx 36), posa dedicata per la scivolata (sprite 38).
   **Pali per scendere (gfx 36, 39, 50, 52)**: la colorazione è strana e sembrano segmenti ripetuti.
   Non si integrano con l'ambiente isometrico: sembrano asset 2D piatti incollati sopra.
3. FATTO (0.6.0) - cabina a strati (teleport.py): tubo di vetro in ottone e rame con energia animata,
   lampada a gabbia sul tetto con lo STESSO colore e lo stesso disegno dei ricevitori, aloni pulsanti,
   vetro e riflessi davanti al personaggio, lampo di trasporto nella cabina e sul ricevitore.
   (Prima: cabina procedurale sulla geometria originale con lampada a cupola, gfx_111_luce.) Campanelli (gfx 9) rifatti come pulsante con campanella.
   **Cabina del teletrasporto (gfx 111)**: la prospettiva non corrisponde a quella dell'ambiente
   e manca l'apertura in cui entra il personaggio.
   - La nuova cabina deve avere un vano/porta frontale; ora il personaggio sparisce dietro la cabina.
   - Va rifatto anche `gfx_111_luce.png`, l'oblò colorato con la destinazione: posizione nella
     nuova immagine, regola `luce gfx 111 1 1 1` in hd.txt.
4. FATTO - nuovo muro continuo (sorgenti_ai/backdrop.png).
   **Sfondo (backdrop.png)**: deve essere un muro continuo come nella parte destra, così da
   dare l'illusione dell'interno di un castello (niente finestre o aperture verso l'esterno a sinistra).
5. FATTO - screens.py: comandi in italiano con crediti audio, titolo con logo gotico e font OFL.
   **Schermata iniziale e schermata delle istruzioni** (tastiera/joystick): vanno ricreate in
   stile moderno, coerente con il resto della grafica.
   - Titolo con porte e testi "The Castles of Doctor Creep / by Ed Hobbs / nome castello /
     press action or menu": ora le porte sono HD, mentre i testi e lo sfondo nero sono originali.
   - Inserire i crediti audio (obbligatori per la licenza CC-BY 4.0) nelle nuove schermate:
     testo in `run/data/audio/crediti.txt` (Kevin MacLeod, incompetech.com, CC-BY 4.0 + effetti CC0).
   - Immagini delle istruzioni: `keyboard.bmp` e `joystick.bmp`. Aggiungere il nuovo tasto porta
     (Shift destro / 9 del tastierino).

## Notate durante i test

- FATTO (legrig.py) - **Cicli di camminata**: generare con Magnific veri cicli di 3 pose diverse (passo, gambe unite,
  passo opposto) per giocatore, mummia e Frankenstein. Quelli attuali hanno pose troppo simili.
  Direzioni: giocatore 3-5 destra / 0-2 sinistra; mummia 78-80 destra / 75-77 sinistra;
  Frankenstein 132-134 destra / 135-137 sinistra.
- **Cannone a raggi**: il binario (gfx 109) risulta una colonna di pezzi impilati; le frecce
  del comando (gfx 95/96 e vicini) sono ancora grigie e originali.
- **Macchina dei fulmini**: i pali/supporti sopra le sfere sono ancora grafica C64 (zig-zag viola/bianco).
- FATTO (legno) - **Scale (gfx 40-44)**: sono bianche e squadrate, servono legno o ferro battuto.
- **Timer del campo di forza (gfx 63)**: il quadrante deve lasciare leggibili le cifre del
  conto alla rovescia (gfx 64, che resta originale perché cambia durante il gioco).
- FATTO - **Sprite 38** (scivolata sul palo): ora usa la posa "esultanza" con le braccia alzate.
  Serve una posa dedicata aggrappata al palo.
- **Mappa del castello**: è ancora tutta originale.
- **ID ancora senza versione HD**: 10-21, 37, 42, 45, 55, 56, 64, 65, 113 (solo colore),
  115-120, 123, 124, 146-150, 155, 157-159.

## Promemoria tecnici

- Magnific, piano gratuito: 20 immagini al giorno, riferimenti solo di tipo `image`.
  I download arrivano da `pikaso.cdnpk.net`.
- Rigenerare il pacchetto: `python3 build_hd_pack.py drcreep.d64 uscita --preview anteprima.png`.
- Sorgenti AI su fondo magenta `#FF00FF` in `sorgenti_ai/`.

## Audio (7/12/2026): FATTO, vedi tools/audio e run/data/audio

Note della ricerca iniziale:

Nel codice:
- Effetti: tutti passano da `cCreep::sound_PlayEffect()` (13 ID in `creep.h`): sparo del cannone, botola,
  timer del campo di forza, porta, teletrasporto, cambio destinazione, interruttore dei fulmini,
  Frankenstein, lampeggio, chiusura mappa, nastro trasportatore, mummia, chiave.
- Musica: SID emulato (reSID), file MUSIC0-8 letti dal D64.
- Integrazione: per i WAV basta SDL2 (`SDL_LoadWAV` + mixer semplice); per gli OGG serve
  `stb_vorbis` (singolo file, pubblico dominio). Si può usare `data/hd/audio/` con un file per ID e il
  SID come ripiego, come per la grafica.

Fonti libere individuate (licenza da ricontrollare su ogni pagina prima dell'uso):
- Effetti CC0: Kenney "Sci-Fi Sounds" e "Digital Audio" (laser, zap, macchinari);
  OpenGameArt "horror hit soundpack 1", "theremin laser sfx", "63 digital sound effects";
  itch.io "Free Horror SFX Vol. 1" (liminal-space-dev, CC0).
- Musica: OpenGameArt "Horror Loop" (CC0); "Organ" (CC-BY-SA 3.0, vero organo in loop);
  Kevin MacLeod / incompetech (CC-BY 4.0, ha brani horror con organo); Toccata e Fuga di Bach
  (composizione di pubblico dominio: serve un'incisione esplicitamente PD, es. Musopen/Cantorion).
- Theremin: nessun brano CC0 trovato; solo effetti (OpenGameArt) e librerie a pagamento.
- In alternativa: generare con Magnific (`audio_music_generate`, `audio_sfx_generate`)
  la colonna sonora organo + theremin e gli effetti su misura (verificare la disponibilità nel piano gratuito).
