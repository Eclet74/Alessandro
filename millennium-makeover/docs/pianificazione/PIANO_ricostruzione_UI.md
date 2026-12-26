# Piano — Ricostruzione fedele dell'interfaccia e del flusso di Millennium
**Progetto:** Millennium Beyond · **Vincolo:** fedeltà 100% all'originale · **Build:** nessuna finché non autorizzi.

> Piano **provvisorio**: 6 decisioni aperte (D1–D6). Alcune fasi dipendono da esse e restano "in attesa" finché non confermi.

---

## Decisioni aperte (da confermare)

- **D1 — RISOLTA ✓ — "Mutazione dei coloni".** Le razze sono la forma che i coloni umani assumono su ogni mondo (Marziani = eccezione nativa/ostile). Etichetta nel gioco: **MUTAZIONE**. Lavoro conseguente: rietichettare il campo (era "Forma di vita") e **riscrivere le 6 descrizioni** (`RACE_DESC`) in chiave "mutazione dei coloni" anziché "specie nativa".
- **D2 — RISOLTA ✓ — Verde = pre-scansione, non colonia.** Prova: il Database mostra per Miranda `COLONIZED: NONE` pur avendo il rapporto sonda; e all'avvio (00:00:11) Tethys è già verde. All'avvio: base Luna + 1 corpo random **già scansionato** (atmosfera/mutazione/risorse rivelate), **zero colonie**.
  - Nuovo: anche la schermata **Database** ha la scheda per-corpo (`PLANETARY PROBE REPORT LOCATED` → `LIFEFORM / ATMOSPHERE / RESOURCES / COLONIZED`).
  - Nuovo: l'originale usa **due etichette diverse** per la razza — `MUTATION` in Research→Probe Data, `LIFEFORM` nel Database. Da riprodurre entrambe (non è un'incoerenza da correggere).
- **D3 — RISOLTA ✓ — Orrery cliccabile.** Sostituisco la rail con la vista a orbita dall'alto (anelli concentrici + pianeti fotorealistici); i **pianeti sono cliccabili** sulla mappa (modernizzazione leggera). Le **lune** restano selezionabili **da lista** (Probe Data / Craft Roster). La rail orizzontale + pannello-lune viene smantellata; dati e ritratti riusati.
- **D4 — RISOLTA ✓ — Teniamo la nostra interfaccia, integriamo le parti mancanti.** NIENTE doppia barra retrò né barra di icone in alto. La fedeltà è su **contenuti/meccaniche**, presentati nel **nostro stile moderno**. Il settore **"Spazio" resta** e viene arricchito (orrery cliccabile + scheda corpo completa + lancio sonde). **Database / Bollettino / Craft Roster**: ne integro le *funzioni* nei pannelli esistenti, non come schermate retrò separate.
- **D5 — RISOLTA ✓ — Pannello Flotta + lancio attuale.** Tengo il nostro flusso di lancio (destinazione da mappa/Spazio) e aggiungo un **pannello "Flotta"** in stile Craft Roster: navi **con nome** (Waverider-01, Probe 1-5, Grazer-01…), colonne **Posizione / Stato / Destinazione**, aggiornato live. Da verificare: trasporto minerali automatico (nostro, via Carrack) vs più manuale nell'originale.
- **D6 — RISOLTA ✓ — Da verificare insieme.** Non tocco i dati sui valori in conflitto finché non li validi tu. Raccolgo le divergenze CSV↔screenshot in `divergenze_dati.md`; le passiamo in rassegna una a una.

---

## Architettura target (D4 risolta)

**Si mantiene l'interfaccia moderna attuale** (barra settori come l'abbiamo impostata). Non si introduce la doppia barra né la barra di icone retrò. Le parti mancanti dell'originale si **integrano nei settori esistenti**, nel nostro stile:

- **Settore Spazio** (resta): mappa → orrery cliccabile; scheda corpo con Habitation/Atmosfera/**Mutazione**/Risorse/**Colonizzato** + globo; aggancio al lancio sonde.
- **Database / Bollettino / Craft Roster**: funzioni integrate nei pannelli esistenti (es. elenco corpi già nel settore Spazio; log eventi come avvisi; flotta/movimenti già presenti → arricchiti con nomina+lancio+destinazione).
- **Research** (settore): oltre all'albero tech, le specifiche dei costruibili (da `produzione.csv`) con stato ricerca.
- I 6 "settori gestionali" originali (Vitale/Energia/Ricerca/Risorse/Difesa/Produzione) esistono già; "Base" resta com'è.

---

## Fonti canoniche
- `docs/REGOLE.md` (meccaniche, §7 esplorazione, §9 tech, §11 schema dati, §12 tempi).
- `docs/risorse_pianeti.csv` (38 corpi × 15 minerali) · `docs/originale/corpi_lifeform.csv` (20 corpi: Lifeform + minerali) · `docs/originale/produzione.csv` (22 costruibili: Massa/Energia/Tempo/materiali).
- **I tuoi screenshot** per ciò che non è in REGOLE: Database, Bollettino, le 5 sotto-schede di Research, orbita, testo comunicato Marte, icone della barra alta. In caso di conflitto numerico → arbitro da definire (D6).

## Difficoltà (nota dell'utente)
Gli screenshot sono presi in **modalità facile**, dove le **ricerche sono istantanee (o quasi)**: per questo la Probe risulta già `RESEARCH COMPLETED` e le ricerche avviate finivano subito. Da riprodurre: i **tempi di ricerca (e forse di costruzione) scalano con la difficoltà** — facile ≈ istantaneo, normale/difficile = tempi reali. Verificare se la stessa scala vale per la produzione o solo per la ricerca.

## Dato mancante da ricavare
- **Atmosfera per corpo** (VACUOUS/Oxygen/Hydrogen/…): non è nei CSV. Proposta di derivazione (da confermare): Human con O₂>0 → Oxygen; Human senza gas → Vacuous; altrimenti dal gas della razza (Hydrogoid→Hydrogen, Methanoid→Methane, Nitroid→Nitrogen, Sulphuroid→Sulphur); Martian → atmosfera marziana.

---

## Fasi (a tappe, con verifica; nessuna build finché non lo dici tu)

- **Fase 0 — Inventario.** Mappa schermi attuali → originali; elenco di cosa si tiene, sposta, smonta. (Nessuna modifica di gioco.)
- **Fase 1 — Dati corpi.** Aggiunge `ATMOSFERA` e `MUTAZIONE/razza`; stato pre-scansione random all'avvio. *(dipende da D1, D2)*
- **Fase 2 — RESEARCH a sotto-schede.** Probe Data (lista corpi + scheda: Habitation/Atmosphere/Mutation/Resources + globo). Transport/Defenses/Energy/Supplement = catalogo tech da `produzione.csv` con specifiche + stato ricerca. *(dipende da D1, D6)*
- **Fase 3 — Craft Roster.** Tabella navi live (Nome/Posizione/Stato/Destinazione) + lancio e auto-pilota. *(dipende da D5)*
- **Fase 4 — Sistema Solare (orbita).** Vista orrery con anelli e pianeti fotorealistici. *(dipende da D3)*
- **Fase 5 — Colonie · Database · Bollettino.** Schermi informativi.
- **Fase 6 — Produzione fedele.** Project Analysis (Required/On Hand), coda con Completion Time, Begin/Scrap. *(dipende da D6)*
- **Fase 7 — Evento Marte + Bollettino + Calendario.** Comunicato del 3 gennaio 2200; `INSTALLATION: MOON` + data stile `JANUARY 1, 2200`.
- **Fase 8 — (RIVISTA per D4) Rifinitura e coerenza** dei pannelli integrati nei settori esistenti. Niente barra icone / niente smontaggio Spazio.
- **Fase 9 — i18n, verifica end-to-end (Playwright), build + commit + push.** Solo su tuo via libera.

---

## Nota di trasparenza
Se confermi **D3/D4**, gran parte del lavoro di ieri (rail orizzontale + pannello lune del settore Spazio) viene **sostituita**: la rail era una mia invenzione, non c'è nell'originale. Te lo segnalo prima di toccarla. I dati (38 corpi, risorse canoniche, LIFEFORM) e i 6 ritratti restano validi e si riusano.
