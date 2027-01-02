# Millennium 2.2 (Amiga): meccaniche ricavate dal codice originale

Analisi statica del programma di Millennium 2.2 per Amiga (indirizzi 0x68000–0x80000),
fatta leggendo l'assembly 68000 con l'aiuto di un decompilatore. Qui ci sono solo
descrizioni, formule e tabelle di valori: il codice originale non è nel repository.
Ogni punto porta l'indirizzo della routine, così si può ricontrollare.

Legenda affidabilità: **[certo]** letto direttamente nel codice · **[probabile]** logica
chiara ma il significato di un campo è dedotto · **[da verificare]** ipotesi.

---

## 1. Il tempo di gioco

**[certo]** Tutto avanza a "scatti". Ci sono due tipi di scatto (routine `0x70E3A`):

- **Avanza ora** (`0x70DB2`): aggiorna il calendario, lo stato dei corpi celesti
  (`0x6F818`), produzione/ricerca/colonie con moltiplicatore **1** (`0x71FD8`) e i
  viaggi dei veicoli (−1 ora, `0x74E48`).
- **Avanza giorno** (`0x70DCC`): fa **un solo scatto con moltiplicatore 24**
  (`0x71FCC`), i viaggi (−1 giorno, `0x74E5C`) e in più gli eventi giornalieri:
  - calcolo dell'indice/punteggio (`0x70E74`, vedi §7);
  - evento casuale sui Grazer (`0x76078`, vedi §6);
  - eventi di storia legati a traguardi (`0x759F8`, vedi §7);
  - contatori giornalieri (`$69246`, `$69315`) e un ciclo di 200 giorni (`$69346`).

Conseguenza: "Avanza giorno" **non** equivale a 24 "Avanza ora". Un oggetto che
finisce a metà giornata viene dato per finito a fine giorno, e alcuni eventi
esistono solo nello scatto giornaliero.

### Il motore di avanzamento (`0x71FB4`)
Tutte le crescite (produzione, ricerca, popolazione, estrazione) usano la stessa
formula a virgola fissa:

```
somma      = velocità × moltiplicatore + resto        (moltiplicatore 1 o 24)
incremento = somma / 256        (parte intera)
resto      = somma mod 256      (conservato per lo scatto successivo)
```

Ogni cosa che cresce ha quindi una **velocità da 0 a 255** e un **resto** da un byte.
In un'ora avanza di velocità/256 unità.

---

## 2. Produzione e ricerca

### La tabella degli oggetti (`0x6D208`, 23 voci da 28 byte)
| Offset | Contenuto |
|---|---|
| +0 | categoria (byte alto), indice nel gruppo (byte basso) |
| +2 | numero del testo del nome |
| +4 | icona |
| +6 | **avanzamento produzione** in % (byte alto) · **avanzamento ricerca** in % (byte basso) |
| +8 | maschera dei minerali richiesti |
| +10…+20 | sei quantità di minerale |
| +22 | massa (tonnellate) |
| +24 | **velocità** (byte alto) · resto dell'accumulatore (byte basso) |
| +26 | **energia assorbita mentre lo si costruisce** (Kw) |

Nota importante: il campo +26 (la colonna "Power" del CSV) **non è l'energia prodotta**:
è il consumo del cantiere mentre l'oggetto è in costruzione (copiato nello slot di
produzione, `0x70688` caso 2 → `base+0x3C`). Vale anche per i SolaGen: il "3 Kw"
del Mk I è quanto consuma costruirlo, non quanto produce.

La stessa area prosegue con altre 38 voci (in tutto 61, quelle salvate nel file di
salvataggio, `0x76276`): sono le schede di **ricerca sui corpi celesti** (`0x6D48C`).

### Ricerca (`0x72150`, slot `base+0x2C`) **[certo]**
- Avanza solo se il byte "ricerca" dell'oggetto è **diverso da 0**: 0 = non
  disponibile, 1 = disponibile (parte da 1%), 100 = completata.
- Ogni scatto: `ricerca += incremento(velocità)`; raggiunto 100 → messaggio e fine.
- La velocità è la velocità dell'oggetto (+24), se il bit 0x40 di +1 non blocca la voce.

### Produzione (`0x72150`, slot `base+0x34`) **[certo]**
- All'avvio (`0x70688` caso 2): se l'oggetto era già al 100% riparte da 0, altrimenti
  **riprende dalla percentuale a cui era arrivato**. Nello slot va l'energia da
  assorbire.
- Si ferma (stato `0x107`) se nella base lunare ci sono **meno di 7 persone**
  (`base+0x10 < 7`).
- Si ferma (stato `0x101`) se **manca energia** (vedi §4).
- Ogni scatto: `produzione += incremento(velocità)`; a 100 parte il gestore della
  categoria (tabella `0x7232E`, §5).
- **Stranezza dell'originale:** ricerca e produzione dello stesso oggetto usano lo
  **stesso byte di resto** (+25). Se le fai insieme si disturbano leggermente.

### Tempi di costruzione
Produzione: da 0 a 100 → **ore = ⌈25600 / velocità⌉**.
Ricerca: da 1 a 100 → **ore = ⌈25344 / velocità⌉**.

Confronto con le tue verifiche a schermo (26/12): Probe 5g5h (formula 5g4h/5g2h),
Grazer 8g6h (8g8h/**8g6h**), SolaGen Mk I 4g12h (4g11h/4g10h), Nodule 33g
(33g8h/**33g**). Tutte combaciano entro 1–3 ore (dipende da quando cade il primo
scatto e da come il gioco arrotonda a schermo). **I tempi del CSV del remake sono
invece circa il 10% più corti** per quasi tutte le voci, e per Vaccine e Terraformer
sono proprio diversi.

| Oggetto | Velocità | Produzione (0→100%) | Ricerca (1→100%) | CSV remake |
|---|---|---|---|---|
| Probe | 208 | 5g 4h (124 h) | 5g 2h (122 h) | 4d15h |
| Grazer | 128 | 8g 8h (200 h) | 8g 6h (198 h) | 7d11h |
| Waverider | 96 | 11g 3h (267 h) | 11g 0h (264 h) | 9d22h |
| Carrack | 64 | 16g 16h (400 h) | 16g 12h (396 h) | 14d23h |
| S.I.O.S. | 64 | 16g 16h (400 h) | 16g 12h (396 h) | 14d22h |
| Fleet Carrier | 16 | 66g 16h (1600 h) | 66g 0h (1584 h) | ~60d |
| Juggernaut | 48 | 22g 6h (534 h) | 22g 0h (528 h) | ? |
| SolaGen Mk I | 240 | 4g 11h (107 h) | 4g 10h (106 h) | 4d |
| SolaGen Mk II | 208 | 5g 4h (124 h) | 5g 2h (122 h) | 4d15h |
| SolaGen Mk III | 176 | 6g 2h (146 h) | 6g 0h (144 h) | 5d11h |
| SolaGen Mk IV | 144 | 7g 10h (178 h) | 7g 8h (176 h) | 6d15h |
| SolaGen Mk V | 112 | 9g 13h (229 h) | 9g 11h (227 h) | 9d4h |
| SolaGen Mk VI | 80 | 13g 8h (320 h) | 13g 5h (317 h) | 12d |
| SolaGen Mk VII | 64 | 16g 16h (400 h) | 16g 12h (396 h) | 13d21h |
| SolaGen Mk VIII | 48 | 22g 6h (534 h) | 22g 0h (528 h) | 19d23h |
| SolaGen Mk IX | 40 | 26g 16h (640 h) | 26g 10h (634 h) | 23d22h |
| SolaGen Mk X | 32 | 33g 8h (800 h) | 33g 0h (792 h) | 30d |
| Fighter | 208 | 5g 4h (124 h) | 5g 2h (122 h) | 4d15h |
| Orbital Laser | 144 | 7g 10h (178 h) | 7g 8h (176 h) | 6d16h |
| Nodule | 32 | 33g 8h (800 h) | 33g 0h (792 h) | 30d |
| Bunker | 96 | 11g 3h (267 h) | 11g 0h (264 h) | 10d |
| Vaccine | 96 | 11g 3h (267 h) | 11g 0h (264 h) | 14d21h |
| Terraformer | 16 | 66g 16h (1600 h) | 66g 0h (1584 h) | 45d |


I tempi **non cambiano con la difficoltà**: la velocità è un dato fisso della tabella
e nel codice non c'è nessuna scala. (La difficoltà potrebbe però cambiare il punto di
partenza della ricerca, cosa che non ho ancora trovato.)

---

## 3. Colonie e base lunare

**[certo]** Le colonie sono in una lista di puntatori (`0x6D184`, fino a 16; la prima è
la base lunare `0x6C1CC`); il numero è in `$69220`. Ogni colonia occupa circa 0xC0 byte.
Campi trovati:

| Offset | Contenuto |
|---|---|
| +0x02 | corpo celeste su cui si trova |
| +0x08 | numero di **Nodule** (habitat) — massimo 6 |
| +0x09 | 1 = base lunare / colonia con tetto legato ai Nodule |
| +0x0C / +0x0D | velocità di crescita della popolazione / resto |
| +0x0E | stato della popolazione (1 = in calo) |
| +0x10 | **popolazione** |
| +0x12 | energia disponibile · +0x14 energia usata |
| +0x16 | fattore di resa dei SolaGen (vedi §4) · +0x19 modello di SolaGen installato |
| +0x1C | Bunker costruito (0/1) |
| +0x20 | Orbital Laser (max 16) · +0x22 Fighter (max 100) |
| +0x28 | energia assorbita dall'estrazione · +0x2B estrazione attiva |
| +0x2C | slot di ricerca · +0x34 slot di produzione |
| +0x3E | **magazzino**: 15 minerali, una parola ciascuno (massimo 50.000) |
| +0x5E | velocità di estrazione dei 15 minerali |
| +0x7E | SolaGen in magazzino, uno per modello (massimo 40) |
| +0x88 | hangar: 8 posti per veicoli |

### Popolazione (`0x71FCC`) **[certo]**
- **Tetto:** 2000 persone; per la base lunare (o +0x09 = 1) il tetto è
  **Nodule × 100**.
- Sotto il tetto, e con almeno 5 persone, cresce di `incremento(velocità +0x0C)`.
- Sopra il tetto cala di **2 per scatto**.
- Se lo stato è "in calo" (+0x0E = 1) perde **2 per scatto**: nella base lunare fino a 0,
  nelle altre colonie si ferma quando scende a 9 o meno.
- La somma di tutte le popolazioni è in `$69236`.

### Estrazione mineraria (`0x72022`) **[certo]**
- Attiva solo con **almeno 50 persone**, altrimenti si spegne da sola.
- Per ognuno dei 15 minerali: `scorta += incremento(velocità/4)`, con tetto 50.000.
  La velocità per minerale è divisa per 4 prima di applicarla.

Ordine dei minerali (dai bit della maschera): Idrogeno, Ossigeno, Acqua, Azoto,
(bit 11: probabilmente Metano, che manca nel CSV di produzione), Zolfo, Titanio,
Alluminio, Rame, Silice, Ferro, Argento, Cromo, Platino, Uranio.

---

## 4. Energia (`0x71F10`) **[certo, tranne il fattore]**

Per ogni colonia, a ogni aggiornamento:

```
produzione  = TAB[modello SolaGen] × fattore / 256
              (senza SolaGen: 10 Kw fissi)
disponibile = produzione − 7                  ← supporto vitale, sempre
se estrazione attiva: disponibile −= consumo estrazione
      (se non basta, l'estrazione si SPEGNE)
se produzione in corso: disponibile −= energia del cantiere
      (se non basta, la produzione si FERMA: stato 0x101)
energia usata = 7 + estrazione + cantiere
```

Resa dei SolaGen (`0x70F02`), prima del fattore:
Mk I **100** · II **230** · III **460** · IV **940** · V **1875** · VI **3750** ·
VII **7500** · VIII **15000** · IX **30000** · X **35010** Kw.

Il **fattore** (+0x16) vale 250 (≈ 0,98) quando si fonda una colonia (`0x76048`)
**[probabile]**. Altre routine lo cambiano: non ho ancora capito se dipende dalla
distanza dal Sole **[da verificare]**.

---

## 5. Cosa succede quando un oggetto è finito (`0x7232E`) **[certo]**

| Categoria | Effetto | Limite |
|---|---|---|
| Probe, Grazer, Waverider, Carrack | nasce un veicolo "Unnamed" in un posto libero dell'hangar, fermo alla base | 8 posti hangar; altrimenti errore "hangar pieno" |
| Fighter | +1 Fighter alla base | 100 |
| S.I.O.S. | crea una nuova **base** (modello "Base") | — |
| SolaGen Mk I–X | +1 in magazzino (da installare) | 40 per modello |
| Bunker | la base ha il bunker | 1 |
| Orbital Laser | +1 | 16 |
| Nodule | +1 habitat (alza il tetto di popolazione di 100) | 6 |
| Vaccine, Terraformer | +1 | 50 |

Modelli dei veicoli (`0x73234`…): tipo, "Unnamed", **capienza cargo** Grazer 250 t,
Waverider 50 t, Carrack 1000 t, Probe 0; un byte che vale 4 / 10 / 80 per
Grazer / Waverider / Carrack, **probabilmente l'equipaggio massimo** [probabile].

---

## 6. Viaggi

### Durata (`0x74838`) **[certo per le lune, probabile tra pianeti]**
- I 38 corpi sono numerati: 0–8 i pianeti da Mercurio a Plutone, poi le lune
  raggruppate per pianeta (tabella dei "genitori" `0x74706`).
- **Stesso sistema** (es. due lune di Giove, o un pianeta e una sua luna):
  ore = |posizione A − posizione B|, con le posizioni della tabella `0x74742`.
  Esempio: Terra → Luna = 83 ore.
- **Sistemi diversi:** distanza in linea retta tra le **posizioni orbitali di quel
  momento** dei due pianeti (angolo preso dallo stato del pianeta, radice quadrata
  con tabella `0x78852`). Il viaggio quindi **dipende dalla data**.
- **Il Waverider viaggia al doppio della velocità** (tempo dimezzato).
- Il risultato è in giorni + ore (ore/24 e resto).

Posizioni nei sistemi (ore dal pianeta): Luna 83 · Phobos 41, Deimos 125 · lune di
Giove 13, 27, 42, 55, 69, 84, 97, 111, 125 · di Saturno 14, 28, 41, 54, 70, 83, 96,
112, 129 · di Urano 12, 41, 71, 98, 126 · di Nettuno 24, 130 · Caronte 57.

### Avanzamento (`0x74E48`) **[certo]**
Ogni veicolo ha un conto alla rovescia (minuti, ore, giorni). A zero parte il gestore
dello stato del veicolo (tabella `0x74F88`: arrivo, atterraggio, orbita…).
**Evento speciale:** la prima volta che una **Probe** è diretta **oltre la fascia degli
asteroidi** (Giove, Saturno, Urano, Nettuno, Plutone o una delle loro lune) e mancano
meno di 30 giorni all'arrivo, scatta un evento unico (`$69318`)
**[probabile: il primo contatto con gli alieni]**.

### Evento casuale giornaliero (`0x76078`) **[certo]**
Ogni giorno il gioco sceglie a caso uno dei veicoli di tipo 2 (**Grazer**); se è in
attività (stato 12) e senza ritardi, gli assegna un evento casuale (1–16, campo +0x4B)
con messaggio **[da verificare quale: probabilmente un guasto o un incontro]**.

---

## 7. Punteggio e traguardi

- **Indice giornaliero** (`0x70E74`) **[certo il calcolo, probabile il significato]**:
  `colonie × 21 + (A + B + C) × 3`, +160 se un certo obiettivo è raggiunto,
  +150 se ne è raggiunto un altro (questo fa anche partire la routine `0x76880`,
  forse la **vittoria**). Il risultato è mostrato diviso per 10, con un decimale.
  A = numero di bit accesi in `$69319` (segnati da eventi speciali), B e C sono
  altri due contatori.
- **Traguardi di storia** (`0x759F8`): una maschera di 10 bit (`$69244`). Ogni
  giorno scatta il primo traguardo non ancora raggiunto, se le condizioni sono vere
  (tabella `0x759D0`) **[da approfondire]**.

---

## 8. Punti aperti

1. **Probe 25/200 a schermo** contro **6/50 nel codice**: la schermata del
   progetto (`0x719D2`) legge massa ed energia dallo stesso record che usa la
   produzione, e nessuna routine modifica quei valori. 25/200 sono esattamente i
   valori del Grazer: conviene riguardare quella schermata.
2. Il **fattore dei SolaGen** (+0x16): da cosa dipende.
3. La scala esatta delle **distanze tra pianeti** (ETA Luna→Nettuno 292g22h, che
   hai già annotato, servirà a tararla).
4. **Alieni e attacchi**, ciclo dei 200 giorni (`$69346` → `$69312`), gestori di
   arrivo dei veicoli, difficoltà e condizioni iniziali (le imposta la routine di
   avvio `0x7663E`, che non ho ancora seguito).

I punti 2–4 richiedono di seguire altre routine, oppure di far girare il gioco vero
nell'emulatore e leggerne la memoria.
