# Millennium Beyond – idee da Deuteros e asset 3D

## Parte 1 – cosa prendere da Deuteros (senza stravolgere Millennium)

**Deuteros: The Next Millennium** (1991) è il *seguito diretto* di Millennium 2.2, stesso
autore (Ian Bird). Le sue meccaniche sono l'evoluzione naturale di quelle di Millennium, quindi
sono le più coerenti da cui attingere. Esiste **Deuteros Resurrected**, remake in **C#/Godot**
rilasciato **CC0** (dominio pubblico): codice e approccio sono riutilizzabili liberamente.
Repo: `DeuterosOrg/Deuteros-Resurrected`.

### Da integrare – arricchiscono senza cambiare identità

| Idea (da Deuteros) | Com'è in Millennium | Come integrarla |
|---|---|---|
| **Diario/News persistente** (`News.cs`) | messaggi evento una tantum | Un log scorrevole di eventi datati, già previsto dalla tabella `game_event`. QoL puro. |
| **Survey dei giacimenti** (`Material.cs`: `SurveyTicks`, vena esaurita vs non sondata) | probe→ricerca rivela i minerali | Distinguere "non sondato", "in survey", "esaurito". Dà profondità all'esplorazione che già c'è. |
| **Derrick = ritmo di estrazione** (`PlanetResource.Derricks`) | miniere on/off | N. di trivelle per colonia → resa kg/giorno graduale invece che binaria. Riempie il valore mancante del §12. |
| **Esperienza del personale** (`Staff.cs`: azioni→gradi) | colonisti indifferenziati | Versione leggera: i colonisti impiegati in ricerca/produzione migliorano la resa col tempo. Opzionale. |

### Da valutare – utili ma vanno dosate

- **Specializzazione del personale** (Ricerca / Produzione / Marines) con **coda di
  addestramento** (`Training.cs`) e **attrito** nel tempo (`StaffAttrition.cs`): aggiunge
  gestione. In Millennium i colonisti sono un'unica scorta; introdurre 2 ruoli (ricerca,
  produzione) è coerente, aggiungere i Marines e la loro progressione (Admiral→Warlord) sposta
  il gioco verso Deuteros.

### Da NON prendere – stravolgerebbero Millennium

- **Navi modulari** (`ShipModule.cs`, costruite a moduli): Millennium ha tipi di nave fissi;
  la costruzione modulare è il cuore *diverso* di Deuteros.
- **Volo interstellare** (`InterstellarFlight.cs`, altri sistemi stellari): Millennium resta nel
  Sistema Solare.
- **Fazioni/pirati/Warlord**: layer di Deuteros, fuori tono per Millennium.

> In sintesi: prendere le rifiniture gestionali (log, survey, derrick, esperienza) e lasciare i
> sistemi che definiscono l'identità *diversa* di Deuteros.

## Parte 2 – motore e asset 3D gratuiti

### Motore consigliato: Godot 4 (C#)

- Gratuito e open source; esporta su Windows, Mac, Linux e **browser** (WebGL) – utile vista la
  tua esigenza di versione web.
- **Deuteros Resurrected è già un progetto Godot/C# CC0**: può servire da base di studio o
  scheletro per le schermate gestionali, risparmiando mesi. Il tuo background SQL si innesta bene
  sulla parte dati (lo schema in `docs/schema/`).

### Asset 3D gratuiti e licenze pulite

| Fonte | Cosa | Licenza |
|---|---|---|
| **Kenney – Space Kit / Space Station Kit** (kenney.nl) | navi, moduli stazione, astronavi low-poly | CC0 |
| **Quaternius – Ultimate Space Kit** | astronavi, asteroidi | CC0 |
| **NASA 3D Resources** | sonde e veicoli reali (high-poly) | pubblico dominio |
| **Solar System Scope** (già usati) | mappe planetarie | CC BY 4.0 |
| **Poly Haven** | HDRI per illuminazione, texture PBR | CC0 |
| **ambientCG** | materiali PBR (pannelli metallici per scafi) | CC0 |
| **OpenGameArt** (filtrando CC0) | modelli vari sci-fi | CC0 (verificare per asset) |

Nota stile: lo stesso "space kit" di Kenney per base e navi dà coerenza visiva, ed è a tema con
la plancia già rifatta in questo progetto.

### Ambiente di sviluppo sul tuo PC

Posso impostare qui (in cloud) il progetto Godot, il codice e la preparazione degli asset in modo
headless. Per **vedere girare** il 3D e iterare sull'aspetto serve però una GPU e l'editor grafico:
lì il tuo PC con Godot installato è il posto giusto. Se installi **Godot 4.x (.NET)** e me lo
colleghi, posso lavorare direttamente sul progetto sulla tua macchina per la parte visiva; altrimenti
preparo tutto qui e tu lo apri in Godot per la rifinitura.
