# Piano d'integrazione — adeguare "Millennium Beyond" all'originale (remake)

**Principio (D4):** si mantiene la nostra interfaccia moderna; si integrano **contenuti e meccaniche** mancanti nel nostro stile ad alta risoluzione. Nessuna build finché non autorizzi.

Fonti: `help_originale.md` (schermate Help ufficiali), `PIANO_ricostruzione_UI.md` (decisioni D1–D6), i 3 CSV, REGOLE.md. Divergenze numeriche in `divergenze_dati.md`, dubbi residui in `da_verificare_giocando.md`.

---

## 1. Mappa delle corrispondenze (originale ↔ nostro gioco)

| Schermata originale | Da noi ora | Divario / azione |
|---|---|---|
| **System Map** (orrery) | Settore Spazio con "rail" orizzontale | ▸ Sostituire con **orbita dall'alto cliccabile**; click pianeta → zoom con lune come sfere (colori mappa) *(D3)* |
| **Main Colony / Moonbase** | Settore **Base** (hub coi moduli) | ✓ C'è. ▸ Rendere i **moduli cliccabili** → settore corrispondente |
| **Colony Select** | — | ▸ **Manca**: elenco colonie → vai al blueprint della colonia |
| **Research** (5 aree) | Settore **Ricerca** (albero tech a coda) | ▸ Riorganizzare in **5 aree** (Probe Data · Transportation · Defenses · Energy · Supplemental) + **Begin Research** |
| **Probe Data** (analisi dati sonda) | Fatto nel **settore Spazio** ("Analizza dati sonda") | ▸ **Spostare** in Research → Probe Data, con scheda completa |
| **Celestial Database** | — (dati esistono nel settore Spazio) | ▸ **Manca** come vista: elenco corpi + rapporto sonda per corpo |
| **Production** (List/Units on Order/Begin/Scrap) | Settore **Produzione** (catalogo+coda) | ✓ Quasi. ▸ Allineare: coda **max 10 ordini × 10 copie**, **Scrap = ferma tutto + rimborsa**, spie Energy/Minerals |
| **Ship Roster** | Pannello "Movimenti" nel settore Spazio | ▸ **Pannello Flotta** con navi **con nome**, Posizione/Stato/Destinazione, hover-stato *(D5)* |
| **Bulletin Board** | Backend `gameLog` + terminale **SOLACORE** | ▸ Integrare **in SOLACORE**: ultimi **10 eventi** cliccabili → schermata relativa (non schermata retrò separata) |
| **Command Log / Logbook** | — (dati in `gameLog`) | ▸ Integrare **in SOLACORE**: diario + punteggio (**Commander Rating**) |
| **File Access** | Menu di sistema (Save/Load/New/Sfx) | ▸ Aggiungere **Credits** (info sul remake) |
| **Advance 1h / 1g / Next Event** | Nostri controlli tempo | ▸ Allineare a **+1 ora / +1 giorno / prossimo evento** (verificare se togliere +6H) |
| **Difficoltà Easy/Normal/Expert** | easy / normal / **hard** | ▸ Allineare: bonus di partenza per difficoltà + (hard→**expert** con dati randomizzati) |

---

## 2. Dati da aggiungere / correggere

- **Atmosfera** per corpo: non è nei CSV → **derivata** (Human+O₂→Oxygen; Human senza gas→Vacuous; altrimenti dal gas della razza; Martian→atmosfera marziana). *Da validare.*
- **Etichette razza:** `MUTAZIONE` nella scheda Research→Probe Data, `FORMA DI VITA` nel Database (l'originale usa due termini). Riscrivere le **6 descrizioni** in chiave "mutazione dei coloni" *(D1)*.
- **Campo `COLONIZZATO: sì/no`** nella scheda corpo *(D2)*.
- **Codici colore canonici** (da allineare ai nostri):
  - Database/lista: ⬜ colonizzato · 🟩 sondato+ricercato · 🟨 sondato/ricerca incompleta · 🟥 sconosciuto.
  - Mappa (lune-sfere): 🟥 non sondata · 🟩 sondata · 🟦 colonia.
- **Divergenze numeriche** CSV↔originale (Probe massa/energia/tempo, ecc.): **non toccare** finché non le validi *(D6)*.

---

## 3. Meccaniche / flussi da integrare

- **Flusso sonda** (dal Ship Roster): costruisci Probe → la selezioni → **le dai un nome** → lancio in orbita → scegli destinazione → auto-pilota → a destinazione → **auto-land** per sondare. Integrare nel nostro flusso attuale (oggi parte dal settore Spazio).
- **Ciclo esplorazione:** sondato → **Begin Research** (Research→Probe Data) → rivela abitabilità/atmosfera/mutazione/risorse → colonizzabile.
- **Produzione:** coda max 10×10; **Scrap** ferma tutto e **rimborsa** le risorse riservate (oggi abbiamo "SVUOTA CODA" — verificare il rimborso).
- **Bulletin Board:** leggere da `gameLog` gli ultimi 10 eventi; voci cliccabili.
- **Command Log:** punteggio su colonie mantenute/sviluppate (Commander Rating).
- **Grazer mining:** mostrare minerali estratti/scaricati alla base + numero di passaggi.
- **SOLACORE come hub log/eventi:** bollettino (ultimi 10 eventi) e diario/Commander Rating vivono nell'IA SOLACORE (riuso `gameLog`), non in schermate retrò separate.
- **SOLACORE a due misure:**
  - *Compatta* — pannello consigliere flottante e **trascinabile col mouse** (presa sulla barra del nome); oggi è `#advisor` `position:fixed` in basso a destra → sganciato, posizione **salvata** e **vincolata ai bordi**; su mobile da valutare.
  - *Espansa / a tutto schermo* — aprendo **log o bollettino**, schermata di **lettura con tutto il testo per esteso** e **avatar SOLACORE piccolo in un angolo**. L'avatar è **riducibile/nascondibile** al bisogno (ma nella vista espansa è già defilato).
    - ✅ **FATTO (27/12)**: terminale SOLACORE a tutto schermo (stile CRT di bordo) con tab **BOLLETTINO** (ultimi ~16 eventi rilevanti da `gameLog`, newest-first, colorati per tipo) e **LOG** (registro di comando completo, cronologico). Entry point: bottone **⬇ LOG** in basso (apre il LOG), **⛶** su SOLACORE (apre il BOLLETTINO), tasto **L**, **ESC** per chiudere; download del log grezzo spostato dentro il terminale (⬇). *Restano:* eventi del bollettino **cliccabili → schermata relativa** e **Commander Rating** nel Command Log.

---

## 4. Esecuzione a tappe (verifica a ciascuna; build solo su tuo ok)

1. **Dati corpo**: atmosfera + etichette (MUTAZIONE/FORMA DI VITA) + COLONIZZATO + **colori canonici**.
2. **Research**: struttura a 5 aree + **Probe Data con Begin Research** (sposto qui l'analisi dati sonda).
3. **Spazio → orrery cliccabile**: orbita dall'alto; zoom pianeta → lune come sfere coi colori mappa.
4. **Flotta (Ship Roster)**: pannello navi con nome/posizione/stato/destinazione + flusso lancio con nome e auto-land.
5. **Database + Colony Select**: schermi informativi che riusano i dati corpo. **Bollettino (10 eventi) + Command Log → integrati in SOLACORE**. **SOLACORE reso trascinabile** (sganciato dal basso, posizione salvata).
6. **Produzione**: coda 10×10, Scrap con rimborso, spie risorse, nomi pulsanti.
7. **Difficoltà**: bonus di partenza per Easy/Normal/Expert (Easy: 6 Fighter, gen. Mark III, 5 Probe, Grazer, Waverider, Cromo noto; Normal: tech base, Cromo random, resto fedele; Expert: solo Probe+Mark I, dati randomizzati) + pre-scansione iniziale.
8. **Evento Marte + calendario** `INSTALLATION: MOON` + rifiniture i18n (tutti i corpi/razze, le due etichette).
9. **Verifica end-to-end** (Playwright) + **build + commit + push** — solo su tuo via libera.

---

## 5. Da confermare prima di implementare (restano aperti)

- **D6** — divergenze numeriche CSV↔originale: validarle una a una.
- **Produzione vs difficoltà**: nel nostro gioco il tempo scala con la difficoltà (`DIF().time`); nell'originale la ricerca è istantanea in Easy ma la produzione sembra a tempo pieno — confermare.
- **Trasporto minerali**: nostro automatico (Carrack) vs originale più manuale — cosa teniamo.
- **+6H**: l'originale ha solo +1h/+1g/evento — tolgo il nostro +6H o lo tengo come extra moderno?
- **hard → expert**: rinominiamo e aggiungiamo la randomizzazione dei dati come l'originale?

---

## 6. Cosa già combacia (integrazione additiva, non riscrittura)
Ricerca e produzione **a tempo**; moltiplicatori di **difficoltà**; **colonie + mining + trasporto Carrack**; **sonde in viaggio**; **backend eventi** (`gameLog`); **hub Moonbase**; **save/load**; 38 corpi + risorse canoniche + 6 ritratti (già fatti).
