# Riscontri da *Project Eon* (reimplementazione di preservazione)

[Project Eon](https://github.com/yeager/project-eon) (licenza MIT, di Daniel Nylander) è una
reimplementazione open-source e cross-platform di **Millennium 2.2: Return to Earth** e **Deuteros:
The Next Millennium**, basata sul **disassembly dei binari originali** (DOS `2200AD4.BIN`, Amiga,
Atari ST) con stringhe, layout dei salvataggi e comportamenti recuperati e verificati per byte/SHA.

È quindi una fonte **molto autorevole** per i dati canonici (anche più del manuale per i numeri
esatti, perché deriva dal codice del gioco). Esaminato il 28/12/2026.

> Nota legale/metodo: Project Eon NON distribuisce asset o dati originali; i valori per-corpo
> (minerali, ecc.) vengono letti a runtime dal binario **posseduto** dall'utente, non da una tabella
> statica nel repo. Perciò da qui ricaviamo **struttura e nomi canonici**, non le quantità (che
> abbiamo già nei nostri `risorse_pianeti.csv` / `corpi_lifeform.csv`). I nomi astronomici e l'ordine
> sono comunque fatti pubblici, non protetti.

---

## Enumerazione canonica dei corpi celesti (dal binario DOS)

Chiavi `millennium.dos.celestial.NN-nome` — 41 voci: indice **0** è l'intestazione "Inner System",
**1–39** sono i corpi, **40** è la fascia di asteroidi.

| # | Corpo | Pianeta padre |
|---:|---|---|
| 0 | *(Inner System — intestazione)* | — |
| 1 | Sun | — |
| 2 | Mercury | — |
| 3 | Venus | — |
| 4 | Earth | — |
| 5 | Mars | — |
| 6 | Jupiter | — |
| 7 | Saturn | — |
| 8 | Uranus | — |
| 9 | Neptune | — |
| 10 | Pluto | — |
| 11 | Moon | (Terra) |
| 12 | Phobos | Mars |
| 13 | Deimos | Mars |
| 14 | Amalthea | Jupiter |
| 15 | Io | Jupiter |
| 16 | Europa | Jupiter |
| 17 | Ganymede | Jupiter |
| 18 | Callisto | Jupiter |
| 19 | Leda | Jupiter |
| 20 | Himalia | Jupiter |
| 21 | Elara | Jupiter |
| 22 | Pasiphae | Jupiter |
| 23 | Mimas | Saturn |
| 24 | Enceladus | Saturn |
| 25 | Tethys | Saturn |
| 26 | Dione | Saturn |
| 27 | Rhea | Saturn |
| 28 | Titan | Saturn |
| 29 | Hyperion | Saturn |
| 30 | Iapetus | Saturn |
| 31 | Phoebe | Saturn |
| 32 | Miranda | Uranus |
| 33 | Ariel | Uranus |
| 34 | Umbriel | Uranus |
| 35 | Titania | Uranus |
| 36 | Oberon | Uranus |
| 37 | **Triton** | Neptune |
| 38 | Nereid | Neptune |
| 39 | Charon | Pluto |
| 40 | Asteroids | — |

Totale corpi reali (escluso l'header 0): **40** (Sole + 9 pianeti + Luna + 27 lune + fascia
asteroidi). Questa struttura **convalida** il raggruppamento padre→lune del piano di ripristino.

## Ordine canonico dei 15 minerali

`hydrogen, oxygen, water, nitrogen, methane, sulphur, titanium, aluminium, copper, silica, iron,
silver, chromium, platinum, uranium` — identico alla mappatura usata nei nostri CSV.

## Altre conferme
- **Tritone (#37)** è la luna di Nettuno dove si trova il **Chromium** → convalida la scelta di
  fedeltà "Cromo fisso su Tritone".
- Forme di vita presenti nelle stringhe (es. `research.life-nitroid` → **Nitroid**), coerenti con i
  nostri CSV `corpi_lifeform.csv`.
- Navi come research-project: **Grazer, Waverider, Carrack** (e le altre) coerenti col manuale.

## IMPORTANTE: è preservazione, NON una reimplementazione delle meccaniche

Verificato il 28/12/2026 (richiesta: confrontare il codice e, se completo e conforme, adattare la
nostra versione). **Il codice Millennium 2.2 di Project Eon NON contiene le meccaniche di gioco in
forma leggibile/portabile.** È un harness di **preservazione** che identifica i media originali per
hash, decodifica grafica/palette e **esegue/annota il binario originale** (`2200AD.EXE`/`2200AD4.BIN`)
a livello di indirizzi macchina e memoria. Le regole del gioco restano **dentro il binario**, non
riespresse come logica.

Prove (dal repo stesso):
- `docs/PARITY.md`: «This is a preservation status record, **not a compatibility claim**… It does
  **not** mean that the original game is playable to completion.» Per Millennium 2.2 DOS/English:
  «**UI, simulation, mutable state, saves… remain incomplete**», «bounded Eon policies **without a
  historical DOS/BIOS execution claim**».
- `src/engine/millennium_dos_resource_warning.hpp`: «$8233 branches to $830f on … population < 50» —
  cioè **annotazione del disassembly** del binario (indirizzi $8233/$830f), non una regola
  reimplementata. (Di passaggio conferma la soglia canonica **mining con popolazione ≥ 50**.)
- Nessuna costante di bilanciamento (costi ricerca, potenza, ritmi) presente come codice: i valori
  per-corpo sono letti a runtime dal binario posseduto.

**Conclusione:** la condizione «se è completo e conforme» NON è soddisfatta per le meccaniche; non è
possibile (né corretto) "adattare il nostro codice a quello di Project Eon", perché non esiste un
codice-regole da cui conformarsi. Project Eon resta preziosissimo come fonte di **dati canonici**
(nomi/indici/ordine corpi, ordine minerali, nomi navi/forme di vita) e per **conferme puntuali**
(es. Tritone #37/Cromo, soglia mining 50).

La via corretta verso la piena fedeltà è quindi un **audit meccanica-per-meccanica della NOSTRA
versione** contro: il **manuale ufficiale** (regole autorevoli), il **longplay** (comportamento
osservato), i **CSV** (quantità) e i **dati/conferme di Project Eon**, correggendo le deviazioni e
mantenendo i miglioramenti che non alterano il gameplay originale.

## Come usarlo
- Fonte di **struttura/nomi canonici** per il ripristino dei 38+ corpi e per l'audit di fedeltà.
- NON usarlo come "implementazione di riferimento" da cui portare meccaniche: non le contiene (vedi
  sopra).
- Repo **fuori scope** della sessione (sola lettura via git proxy); eventuale `add_repo` per
  consultazioni future. Non copiare codice/asset: usare solo i fatti canonici (nomi, ordine, indici).
