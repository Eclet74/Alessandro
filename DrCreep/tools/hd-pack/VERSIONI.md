# Versioni del remake HD

Il numero di versione e' in `src/version.h` (`DRCREEP_HD_VERSION`) e compare nel menu delle
opzioni e in testa ai titoli di coda (F5). Va aumentato a ogni nuova implementazione:
MINOR per nuove funzioni o step grafici, PATCH per correzioni.

| Versione | Contenuto |
|---|---|
| 0.1.0 | Strati di profondita', scale e pali (step 1); testi del gioco con font TrueType in inglese |
| 0.2.0 | Botole, comando della botola, leva dei fulmini (step 2) |
| 0.3.0 | Campanelli, timer del campo di forza, comandi del cannone e del nastro (step 3) |
| 0.4.0 | Nastro, cremagliera, emettitore del campo, tomba della mummia, mappa HD (step 4) |
| 0.5.0 | Menu delle opzioni HD, barra dei tasti funzione, F4 Tutorial, F5 titoli di coda |
| 0.5.1 | Titoli di coda: nome completo dell'autore del progetto e nota (disclaimer) sul progetto amatoriale |
| 0.6.0 | Teletrasporto ridisegnato: motore con oggetti a strati (ombre, luce additiva, vetro davanti agli sprite, fotogrammi animati), colore della luce identico tra cabina e ricevitori |
| 0.7.0 | Teletrasporto, interazione: cabina che si illumina col giocatore dentro, ricevitore scelto segnalato (anello rotante e fascio), lampo di conferma al cambio colore; strati con condizione presenza/cambio |
| 0.7.1 | Template grafici di cabina e ricevitore (make_templates.py); il log (DRCREEP_LOG) riporta anche i riquadri degli oggetti |
| 0.8.0 | Ambiente animato: macchina dei fulmini con plasma verde che scorre nei tubi e scariche viola nelle sfere quando e' accesa, a riposo quando e' spenta; strati con condizione assenza e oggetti sincroni |
| 0.8.1 | Macchina dei fulmini ridisegnata sull'immagine di riferimento: tubo di vetro con liquido verde e archi elettrici continui, fasce di ottone rivettate, sfera viola traslucida con collo di rame e nucleo incandescente |
| 0.9.0 | Morti differenziate del giocatore: fulmine (braccia e gambe divaricate, scheletro che lampeggia, resti fumanti), laser (incenerito), caduta dalla botola (si spiaccica al suolo), mummia (avvolto nelle bende), Frankenstein (steso con le stelline); variabile DRCREEP_DEATH_TEST per provarle |
| 0.10.0 | Passaggio tra le stanze: dietro il cancello un tunnel a volta in prospettiva illuminato dal colore della stanza di destinazione (nebbia e pulviscolo animati), cancello che si alza con un lampo di luce, personaggio che entra di spalle e si allontana in controluce ed esce di fronte nella stanza nuova |
| 0.11.0 | Scale e pali ridisegnati sui riferimenti: scale di rame con montanti e pioli tondi, riflessi e ombra sul muro, che passano davanti alle passerelle senza interromperle (niente piu' buchi neri); pali d'acciaio lucido con asola e collare di ferro dove attraversano le passerelle; piede della scala con la lastra del colore della stanza |
| 0.12.0 | Cannone a raggi su carrello: ruota dentata di ottone che ingrana sulla cremagliera (denti ogni 2 pixel) e una seconda ruota di rame collegata al cannone, che girano in un senso o nell'altro mentre il cannone sale o scende; comando del cannone ridisegnato come pannello di ottone con leva a joystick che segue il movimento e frecce su/giu' illuminate |
| 0.13.0 | Botole ridisegnate: due pannelli d'acciaio rivettati in un telaio d'acciaio con cerniere, senza cartelli di pericolo; unico elemento colorato una fascia di vernice gialla e nera sul fronte della passerella; il pannello aperto pende sotto la passerella. Corretti il rettangolo piatto che compariva a sinistra della botola chiusa (il fotogramma della botola sostituiva la lastra) e la striscia gialla del fronte originale |
| 0.14.0 | Tapis roulant ridisegnato come un cingolo: piastre d'acciaio con frecce gialle che indicano la direzione e scorrono col nastro (barre neutre da fermo), sotto il cingolo visto di fianco con due ruote dentate motrici, quattro ruote portanti e i maglie che girano nel verso del movimento (oggetto nastro, stato = direzione * 4 + fotogramma) |
| 0.14.1 | Tapis roulant nella proiezione obliqua delle passerelle: piastre con giunture oblique e frecce piene inclinate come il pavimento, spigolo frontale alla stessa altezza delle lastre, fascia d'acciaio rivettata nel piano del fronte delle passerelle (raccordo pulito alle due estremita', sparito il filo giallo dell'originale), terminali obliqui |
| 0.15.0 | Schermata del titolo rifatta: sfondo con lo stesso muro del gioco (via la fila di cancelli), restano logo e testi; al centro una scena animata con gli elementi del gioco: passerella fra due porte, il giocatore entra da una e fugge dall'altra inseguito da una mummia o da Frankenstein; a ogni giro variante casuale con passerella semplice, tapis roulant che lo trascina o botola che si apre e fa cadere l'inseguitore; colori di porte e passerella casuali |
| 0.16.0 | Pali: dove finiscono su una passerella scendono sulla lastra e poggiano su una piastra rivettata con flangia (prima si fermavano al bordo, sul muro); in cima un cappuccio e una staffa fissata al muro. Comandi a muro ridisegnati in stile quadro elettrico d'epoca, piu' piccoli e usurati, con lampadine in gabbia (controls.py): comando della botola, leva a coltello dei fulmini, campanello (pulsantiera in ghisa), timer del campo di forza (strumento a ghiera d'ottone), comandi del cannone e del nastro |
