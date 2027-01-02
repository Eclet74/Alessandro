# Dubbi da verificare giocando l'originale (remake di Millennium)

**Come usarlo:** tieni questo file aperto mentre giochi. Per ogni punto c'è *cosa controllare*, *perché serve* e *dove guardarlo*. Dove c'è una tabella, correggi la colonna di destra se il valore a schermo è diverso dal nostro.

> Regola concordata (D6): finché non confermi, **non tocco i numeri/meccaniche in conflitto**.

---

## A. Divergenze numeriche sui costruibili  — PRIORITÀ ALTA
**Perché:** la Probe nei tuoi screenshot aveva Massa 25 / Energia 200 / Tempo 5g5h, ma il nostro `produzione.csv` dice 6 / 50 / 4g15h. Dobbiamo capire se i nostri CSV sono affidabili.
**Dove:** Research → (Transport / Defenses / Energy / Supplemental) per Energia-build, Massa, Crew, Cargo, Risorse; e Production → Project Analysis per Massa/Energia + materiali richiesti.
**Cosa fare:** per ogni elemento, confronta i valori a schermo con questi (nostri CSV) e correggi dove diverge.

> **Esito verifica 26/12 (4 campioni):** i **materiali** e la **massa/energia** del `produzione.csv` sono fedeli all'originale (confermati su Grazer, Mk I, Nodule; la Probe nel CSV aveva massa/energia sbagliate → 25/200). La colonna **Tempo** del CSV **NON è affidabile**: tutti e 4 i tempi reali sono più lunghi (Probe 5g5h, Grazer 8g6h, Mk I 4g12h, Nodule 33g) e il tempo **non è ricavabile** da massa/energia (Probe e Grazer hanno identici 25/200 ma tempi diversi → l'originale ha un tempo memorizzato per ogni voce). Inoltre i **dati inline del gioco** erano derivati in modo semplificato e divergono dal CSV (es. Grazer: nel gioco mancavano Acqua/Azoto e c'era Ferro al posto della Silice). ⇒ Servono i **tempi reali di tutte le voci** per completare A; i materiali/energia si possono riallineare al CSV.
>
> **Resync fatto (voci pulite):** riallineati al CSV materiali+energia di **carrack, waverider, fighter, laser, sios** (prima avevano valori inventati). Bunker e generatori Mk II→X **già combaciavano**. **Da verificare ancora a schermo:** Terraformer (❓allineamento colonne), Fleet Carrier (tempo "~60g"), SolaGen Mk V (massa "60*"), e **i tempi** di tutte le voci non ancora confermate (restano quelli del CSV, non affidabili).

> **Esito analisi del codice originale 02/01/2027** (vedi `docs/originale/MECCANICHE_DAL_CODICE.md`): i **tempi** non sono memorizzati come tempi ma come una **velocità** per oggetto; la produzione dura **25600 / velocità** ore. I 4 tempi verificati a schermo combaciano entro 1–3 ore. ⇒ Colonna Tempo di `produzione.csv` e tabelle `GEN`/`PRODITEMS` del gioco **aggiornate per tutte le voci** (valori verificati a schermo mantenuti; gli oggetti con la stessa velocità hanno lo stesso tempo). Dal codice risultano anche: **SolaGen Mk V massa 70** (non 60), Terraformer con colonne corrette (590Ti 80Cu 35Ag 220Cr 100Pt 35U, come nel CSV), tempi uguali in tutte le difficoltà. **Resta aperto:** la Probe a schermo 25/200 contro 6/50 nel codice (nessuna routine modifica quei valori).

| Elemento | Massa | Energia | Tempo | Materiali | ✎ valori originali (se diversi) |
|---|---|---|---|---|---|
| Probe | 6 | 50 | 4g15h | 2Ti 2Al 1Si 1Fe | ✅ VERIFICATO: Massa **25**, Energia **200**, **5g5h**, materiali ok → corretto nel gioco |
| Grazer | 25 | 200 | 7g11h | 2O 2W 2N 10Ti 5Al 4Si | ✅ VERIFICATO: Massa/Energia ok, Tempo **8g6h**, materiali ok (nel gioco mancavano W/N e c'era Fe al posto di Si) → corretto |
| Waverider | 95 | 760 | 9g22h | 10O 10W 10N 42Ti 8Cu 15Si | |
| Carrack | 1500 | 2200 | 14g23h | 30H 40O 710Ti 320Al 150Cu 250Si | |
| S.I.O.S. | 2500 | 20000 | 14g22h | 100O 1100Ti 700Al 100Cu 400Si 100Pt | |
| Fleet Carrier | 20000 | 35000 | ~60g | 275O 4750Ti 2400Al 1520Si 9850Fe 1205Ag | |
| Fighter | 35 | 220 | 4g15h | 2O 1N 24Ti 4Al 3Si 2Fe | |
| Orbital Laser | 50 | 400 | 6g16h | 1H 3W 1Ti 12Al 23Si 10U | |
| SolaGen Mk I | 2 | 3 | 4g | 1Al 1Si | ✅ VERIFICATO: Massa/Energia/materiali ok, Tempo **4g12h** → corretto nel gioco |
| SolaGen Mk II | 12 | 80 | 4g15h | 8Al 4Si | |
| SolaGen Mk III | 30 | 160 | 5g11h | 20Al 10Si | |
| SolaGen Mk IV | 50 | 320 | 6g15h | 34Al 16Si | |
| SolaGen Mk V | 60 | 650 | 9g4h | 47Al 23Si | |
| SolaGen Mk VI | 96 | 1000 | 12g | 64Al 32Si | |
| SolaGen Mk VII | 120 | 1500 | 13g21h | 80Al 40Si | |
| SolaGen Mk VIII | 180 | 2100 | 19g23h | 120Al 60Si | |
| SolaGen Mk IX | 240 | 3200 | 23g22h | 160Al 80Si | |
| SolaGen Mk X | 250 | 4000 | 30g | 160Al 90Si | |
| Nodule (Habitat) | 200 | 410 | 30g | 20O 40N 100Ti 20Al 10Si 10Fe | ✅ VERIFICATO: Massa/Energia/materiali ok, Tempo **33g** → corretto nel gioco |
| Bunker | 400 | 200 | 10g | 350Ti 50Fe | |
| Vaccine | 6 | 20 | 14g21h | 4W 1S 1Al | |
| Terraformer | 1060 | 12000 | 45g | 590Ti 80Cu 35Cr 220Pt 100U (❓allineamento colonne da verificare) | |

*(Nota: il nostro `produzione.csv` ha la colonna Sulphur ma NON Methane; `risorse_pianeti.csv` ha Methane. Possibile incoerenza tra le due tabelle — da tenere d'occhio.)*

---

## B. Produzione e difficoltà
- [x] In EASY la **ricerca** è istantanea ma la **produzione resta a tempo pieno** (Probe 5g5h in Facile — confermato dall'utente: tutti gli screenshot sono in Facile). ✅ **FATTO:** produzione e generatori scollegati da `DIF().time` → tempo di costruzione uguale in tutte le difficoltà. La ricerca resta scalata da `DIF().time`.
- [ ] Il **tempo di costruzione** cambia tra Easy / Normal / Expert? (assunto di NO, da confermare con una partita in Normal/Expert)

**Scoperte collaterali dagli stessi screenshot (→ punto E, modello difficoltà):**
- In Facile i **materiali richiesti sono pieni** (Probe 2Ti 2Al 1Si 1Fe, non ridotti). Ma da noi `DIF().cost=0.8` in Facile li sconta → **divergenza**: valutare se togliere lo sconto materiali in Facile (fedeltà) o tenerlo come comodità moderna.
- La **ricerca in Facile è "praticamente istantanea"**, ma da noi è solo `×0.8` (non istantanea). Da decidere in E: rendere la ricerca davvero istantanea in Facile?

## C. Trasporto minerali e gestione navi
**Verificato 26/12 (screenshot Craft Roster).**
- [x] **Craft Roster**: elenco navi con **nome** (WAVERIDER-01, PROBE 1-5, GRAZER-01) e colonne **SHIP NAME · LOCATION · STATUS · DESTINATION**. Stati: DOCKED / EN ROUTE / IN ORBIT. Posizioni: Moon / Space / Asteroids. (Probe in volo = riga grigia con destinazione.)
- [x] **Click su nave in dock → Service Bay** (hangar): modello 3D, stats (Minimum/Maximum/Current Crew, Capacity tons), e barra azioni: **Name Ship · Assign Crew · Transfer Cargo · Transfer Minerals · Launch · Scrap Ship**.
- [x] **Trasporto = MANUALE**: i minerali si spostano con **Transfer Minerals / Transfer Cargo** (carichi la nave) e poi la **lanci** tu. Non è automatico. ⇒ divergenza col nostro Carrack automatico: per fedeltà il trasporto andrebbe reso manuale (carica nave → lancia → consegna).
- [x] **Flusso di lancio**: Launch → *"Moon Orbit Established / Set Course"* (cockpit) → **Select Destination** (lista completa dei 38 corpi, right-click per annullare) → **Confirm** con **ETA** (es. Luna→Nettuno 292g 22h) → autopilota → atterraggio a destinazione.
- [ ] Ancora da confermare: il **Grazer** scarica da solo alla base dopo il mining, o anche lì serve Transfer Minerals? (Grazer-01 risultava "IN ORBIT" sugli asteroidi)
- [ ] Da confermare: **Assign Crew / Capacity tons** — l'equipaggio e la capacità cargo contano (le navi hanno capienza e serve equipaggio)? Sulle Probe erano a 0.

**Nota dati di viaggio:** ETA Luna→Nettuno = **292g 22h** (utile per validare i tempi di viaggio §12 / punto D).

**Perché:** da noi il trasporto è automatico via Carrack e il lancio sonde parte dal settore Spazio; l'originale ha un Craft Roster con navi nominate, un hangar per nave (Service Bay) e trasporto manuale. ⇒ Implementazione = **fase strutturale** (Pannello Flotta D5 + flusso di lancio), non un ritocco numerico.

## D. Controlli del tempo
- [ ] L'originale ha solo **+1 ora / +1 giorno / prossimo evento**? Esiste un **+6 ore**?
**Perché:** il nostro gioco ha anche +6H; decidere se toglierlo o tenerlo come extra.

## E. Modalità difficoltà (dettagli)
- [ ] **EASY**: parti con 6 Fighter, generatore Mark III, minerali iniziali, 5 Probe, un Grazer, un Waverider, e **Cromo noto**. Confermi la lista esatta?
- [ ] **NORMAL**: solo tech base; Cromo randomizzato; **tutti gli altri dati** pianeti/lune fedeli all'originale. In Normal, all'avvio **quanti corpi** hai già noti (solo Luna? Luna + 1?)?
- [ ] **EXPERT**: solo Probe + Mark I; **tutti** i dati planetari randomizzati. Confermi?
**Perché:** per implementare i bonus di partenza e la randomizzazione. (Il nostro "hard" diventerebbe "expert".)

## F. Atmosfera per corpo (per validare la derivazione)
L'atmosfera non è nei CSV: la sto derivando. Annota l'**ATMOSPHERE** (e la MUTATION) di qualche corpo-campione dalla scheda Probe Data/Database:
- [ ] Un mondo a idrogeno (es. **Saturno**): atmosfera = ? mutazione = ?
- [ ] Uno a metano (es. **Titano/Tritone**): atmosfera = ? mutazione = ?
- [ ] Uno a azoto: atmosfera = ? mutazione = ?
- [ ] Uno a zolfo (es. **Iperione/Umbriel**): atmosfera = ? mutazione = ?
- [ ] Un mondo "Human" con ossigeno (es. **Luna**) e uno senza (es. **Miranda** = Vacuous): atmosfera = ?
**Perché:** per confermare la regola atmosfera↔gas/razza, o ricavarne una più precisa.

## G. Stato iniziale della partita
- [ ] Oltre alla **Luna**, quanti/quali corpi sono **già scansionati** all'avvio? È sempre **1 a caso** (es. Tethys/Miranda) o dipende dalla difficoltà?
- [ ] La schermata **Colonies** all'avvio è davvero vuota ("nessuna colonia")? (conferma D2)

## H. Meccanica della "mutazione"
- [ ] Colonizzando un mondo non-Human, i coloni **mutano** davvero nella razza indicata (effetti di gioco), oppure "MUTATION" è solo l'etichetta del tipo adatto a quel mondo?
**Perché:** incide su come presentiamo razze e ritratti (D1).

## I. Cromo e Terraformer
- [ ] In NORMAL il **Cromo** è su un corpo **diverso ogni partita**? Su quali corpi può capitare?
- [ ] Il Terraformer richiede davvero il Cromo + Marte conquistato? (conferma flusso finale)

## J. Commander Rating / Logbook
- [ ] Come cresce il **Commander Rating** (all'avvio 5% con 1 colonia, pop. 200)? Cosa lo fa salire?
- [ ] Il Logbook aggiunge una **voce per evento** nel tempo? (conferma)

## K. Blueprint di una colonia
- [ ] Quando colonizzi un corpo, la sua schermata (da Colony Select) mostra uno **schema a moduli** come la Moonbase? Quali moduli/sezioni ha una colonia secondaria?

## L. S.I.O.S. e colonizzazione
- [ ] La S.I.O.S. "si smonta in una colonia iniziale": arrivata a destinazione **crea da sola** la colonia, o serve un'azione tua?
- [ ] Un mondo **non abitabile** si può comunque sfruttare (sorvolo/avamposto) o solo guardare?

## M. Contenuto delle aree di ricerca
- [ ] Elenco completo delle tecnologie sotto **Transportation / Defenses / Energy / Supplemental** (così allineo il nostro albero alle 5 aree). Uno screenshot di ciascuna lista basta.

## N. Evento Marte
- [ ] Testo completo del **comunicato di Marte** e **quando** scatta (negli screenshot: 3 gennaio 2200). Cosa fa iniziare la guerra con Marte?

## O. Varie
- [ ] Pagina **Credits**: di che remake si tratta (autore/nome), per dare credito corretto.
- [ ] Produzione: conferma coda **max 10 ordini × 10 copie**.
