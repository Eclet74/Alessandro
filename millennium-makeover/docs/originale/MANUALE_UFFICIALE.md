# Manuale ufficiale — *Millennium: Return to Earth* (Paragon Software / MicroProse, 1991)

Trascrizione strutturata dei contenuti di gioco del manuale cartaceo originale (game design e
testo di **Ian Bird**). Fonte **canonica e autorevole**: in caso di conflitto con altri documenti o
con il codice, vince il manuale (salvo diversa indicazione esplicita dell'utente).

> Fonte: PDF del manuale fornito dall'utente il 28/12/2026 (32 pagine). Pagine di gioco: manuale
> 10–26. Le sezioni tecniche (installazione DOS/Amiga) sono omesse perché non pertinenti al remake.

---

## Ambientazione (pag. 10–12)

- **Gennaio 2200 A.D.**: un Oggetto di massa > 20.000 miliardi di tonnellate colpisce la Terra
  nell'oceano Pacifico settentrionale. Un tentativo di deviarlo con una carica nucleare (serviva
  spostarlo di 10.000 miglia) fallisce. L'impatto spacca la crosta, scatena magma, terremoti,
  polveri e gas velenosi: la civiltà si estingue, la Terra diventa un disco grigio-scuro morto.
- **Luna Base 1** (Mare della Tranquillità) è l'unico rifugio umano superstite.
- **Obiettivo**: il giocatore è il **Comandante di Luna Base 1**. Deve trasformare una stazione di
  ricerca in una società funzionante, esplorare/colonizzare/conquistare il sistema solare per
  raccogliere risorse, **terraformare la Terra** e ri-colonizzarla. Esiste una **razza aliena
  nemica** (i Marziani) che va distrutta prima della rinascita della Terra.

---

## Le 10 icone principali (pag. 13–15)

In ordine da sinistra a destra, in alto sullo schermo:

1. **Moon Base** — vista della Base Lunare e dei 7 dipartimenti.
2. **Colonies** — elenco colonie su pianeti/lune.
3. **Craft Roster** — elenco di tutte le navi in servizio; da qui si prende il controllo di una nave.
4. **Data Base** — elenco pianeti e lune del sistema solare (info solo dopo la **ricerca**).
5. **Bulletin Board** — ultimi eventi/risultati.
6. **File Access** — salva/carica (max **4** salvataggi), audio on/off, nuova partita, esci.
7. **Log** — grafico del **CTR (Civilization Technology Rating)**, basato su: numero di navi in
   servizio, numero di colonie, popolazione totale di tutte le colonie.
8. **Zoom Out** — vista sistema interno/esterno.
9. **Advance Hour** — avanza di un'ora.
10. **Advance Day** — avanza di un giorno.

**Sistema interno**: Sole, Mercurio, Venere, Terra, Marte.
**Sistema esterno**: Giove, Saturno, Urano, Nettuno, Plutone.
(Cliccando un pianeta si vede il pianeta con le sue lune e le navi in orbita.)

---

## Le 7 stazioni della Base Lunare (pag. 15–23)

1. **Energy Station** — genera energia tramite i **SolaGen**. Si parte a batteria con un **SolaGen
   MKI in deposito**. Esistono **10 modelli, MKI (meno potente) → MKX (più potente)**; a ogni modello
   più grande si aggiungono pannelli solari. Ogni colonia riceve una Energy Station + un SolaGen MKI.
   Icona in base: rossa = a batteria/quasi sature; verde = energia in abbondanza.
2. **Life Support Station** — **noduli**: ognuno ospita **100 persone**. La Luna supporta fino a **6
   noduli (600 persone)**; le basi su altri pianeti/lune **solo 1 nodulo (100)**. Mostra il tipo di
   atmosfera/forma di vita (Human, Martian, Sulpheroid, ecc.). Icona: rossa < 25 abitanti, gialla
   25–49, verde > 49. Ogni colonia riceve 1 Life Support + 1 nodulo.
3. **Production Station** — qui si costruisce tutto. **Esiste SOLO sulla Luna** (non costruibile su
   altri pianeti/lune). All'inizio si possono costruire solo **probe, SolaGen MKI e noduli** (già
   ricercati); il resto va prima ricercato. Nomi oggetto: rosso = ricercato ma non costruito, giallo
   = parziale, verde = almeno uno costruito. Mostra i minerali richiesti (quelli mancanti in rosso).
4. **Defense Station** — fighter bay. Tre icone: *Base Fighter Reserve* (lancia i caccia),
   *Orbital Laser Reserve* (attiva i laser), *Exit*. **Caccia e laser orbitali non si usano
   contemporaneamente**. Un indicatore *Tracking* mostra il numero di caccia nemici tracciati.
   Icona: rossa = sotto attacco, presidia; gialla = nessun caccia/laser in riserva; verde = neutro.
5. **Resources Station** — minatore on/off. Mostra **Kg/Day** (minabili al giorno) e **Stock**.
   Servono colonie su altri corpi per minare tutti i minerali necessari; si possono minare anche
   **gli asteroidi**. Vincoli: servono **almeno 50 persone** sul corpo e **30 kW** di potenza.
6. **Research Station** — 5 cartelle (sx→dx): **Colonization, Transportation, Weapons, Energy,
   Supplements**. Il modello successivo (es. SolaGen) compare solo dopo aver ricercato il precedente.
   - *Colonization*: elenco corpi — rosso = non esplorato/ricercato, giallo = sonda atterrata
     (ricercabile), verde = ricercato (info disponibili), bianco = colonia stabilita. Info =
     valutazione (abitabile o no) + minerali minabili.
   - *Supplements*: **Nodule** (popolazione), **Bunker** (area di stoccaggio **sotto i flight bay**),
     **Vaccine** (cura malattie su pianeti/lune colonizzati), **Terraformer** (ripristina la Terra).
   - Nulla si colonizza/costruisce senza averlo prima **ricercato**.
7. **Flight Bays** — **8 docking bay**, una nave ciascuna. Le navi costruite vi vengono parcheggiate.
   Nome automatico (modificabile, ≤ 9 caratteri). **Va assegnato un equipaggio prima del lancio.**

---

## Navi (pag. 23–26)

Due tipi: **Fighter** (da combattimento, pilotati) e **Transport** (trasporto).

| Nave | Tipo | Equipaggio | Cargo | Funzione (canonica) |
|---|---|---|---|---|
| **Probe** | trasporto | unmanned | 0 (solo dati) | Esplora un corpo; deve **atterrare** prima di raccogliere dati. |
| **Grazer** | trasporto | 4 | **250 t** | Mina **asteroidi**; computer di navigazione automatico (va alla fascia, scansiona, torna alla Luna, scarica, ripete). Deve essere in orbita prima di attivare il computer. |
| **Waverider** | trasporto | 10 | **50 t** | Piccolo cargo: minerali **o** equipaggiamento. |
| **Carrack** | trasporto | 80 | **1000 t** | Grande cargo: minerali **o** equipaggiamento. |
| **S.I.O.S.** | trasporto | unmanned | — | Stabilisce colonie: porta tutto il necessario (equipaggiamento, personale, materiali). |
| **Fleet Carrier** | trasporto | 160 | **1050 t** | Enorme, **solo equipaggiamento** (niente minerali). Unica nave che può **lanciare caccia** in volo/orbita. |
| **Juggernaut** | trasporto | unmanned | **2065 t** | **Versione modificata del Fleet Carrier.** Un Fleet Carrier **deve essere modificato** per trasportare il **Terraformer sulla Terra**. |
| **Fighter** | caccia | pilotato | — | Difende le colonie; vista 3D, mirino per sparare; indicatori: distanza, carica laser, (verde) tuoi caccia impegnati, (rosso) caccia nemici. |
| **Orbital Laser** | arma | unmanned | — | Satellite automatico che traccia e distrugge i nemici; **distrutto dopo un singolo colpo**. |

**Nota chiave end-game:** il Juggernaut NON è una nave costruibile da zero: nasce dalla **modifica di
un Fleet Carrier**, ed è l'unico modo per portare il Terraformer sulla Terra. (Questo convalida la
sequenza di fine partita già implementata nel remake.)
