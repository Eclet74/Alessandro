# Millennium Beyond — Lingua visiva (design language)

Guida di stile condivisa da **tutte** le schermate, per coerenza visiva, leggibilità e una
UI/UX funzionale. Fotorealismo "concreto e tangibile", non fantascienza patinata.

## Riferimenti

**Reali**
- **NASA Mission Control / JPL**: onestà del dato, griglie leggibili, gerarchia chiara, eredità
  dei fosfori ambra/verde per gli allarmi. Lezione: la chiarezza prima dell'effetto.
- **SpaceX (Dragon / Starlink)**: minimalismo su fondo quasi nero, ciano/bianco, type sottile e
  preciso, molto spazio negativo, superfici piatte, target ampi. Lezione: eleganza per sottrazione.
- **Blue Origin / ESA / The Expanse**: strumentazione plausibile, unità e scale sempre visibili.

**Fiction**
- **Alien / Nostromo (used future)**: ambienti industriali, pannellature metalliche vissute, CRT,
  utilitarismo. Lezione: materia e usura danno "tangibilità".
- **Avatar / RDA**: livello olografico ciano-teal, linee sottili e precise, cornici con angoli
  staccati, densità di dati ma ordinata. Lezione: il dato come ologramma sopra la materia.
- **Interstellar / Oblivion**: sobrietà, pochi elementi, grande respiro.

## Sintesi (la nostra direzione)

> Una **base industriale reale** (metallo scuro, vissuto) su cui galleggia un **livello dati
> olografico pulito** (ciano su nero, linee precise, angoli staccati). Allarmi in ambra come al
> controllo missione. Niente orpelli: ogni pixel che non è dato è atmosfera sobria.

## Token (variabili)

**Colore**
| ruolo | valore | uso |
|-------|--------|-----|
| bg / bg2 | `#05080c` / `#0a1017` | fondo (letterbox, vuoto) |
| panel / edge | `#0e1620` / `#1b2a3a` | pannelli, bordi |
| line | `#24384d` | griglie, divisori |
| text / muted | `#dce8f2` / `#7d93a8` | testo primario / secondario |
| **cyan** (accento) | `#58d3e6` | dati vivi, selezione, linee olografiche |
| steel | `#8aa2b8` | etichette, icone neutre |
| amber (warning) | `#ffb24d` | avvisi, soglie |
| danger | `#ff5f52` | critico, attacchi |
| ok | `#5fe3a1` | stato nominale |

**Tipografia** — leggibilità al primo posto
- Etichette/HUD: **MAIUSCOLO**, `letter-spacing` ampio, corpo generoso.
- Numeri: sempre **tabulari** (`font-variant-numeric: tabular-nums`), con **unità visibili** (kW, t, gg).
- Gerarchia a 3 livelli: titolo settore · etichetta campo · valore.
- Font definitivi (tecnici, p. es. Chakra Petch / Rajdhani / Oxanium) **da scegliere e
  auto-ospitare** per il build offline; nello scheletro si usa uno stack di sistema.

**Forma**
- Cornici con **angoli staccati** (registration brackets), divisori a tratto fine + "tick".
- Superfici piatte con bagliore minimo sull'accento; niente ombre pesanti.
- **Atmosfera sobria**: vignettatura, grana e scanline **appena percettibili** (mai sopra il testo).

## Regole UI/UX

1. **Leggibilità non negoziabile**: contrasto alto, corpo ampio, testo mai sopra texture rumorose.
2. **Una sola gerarchia per schermata**: un punto focale, il resto a supporto.
3. **Stato sempre visibile**: tempo di gioco, energia, allarmi nell'HUD, su ogni schermata.
4. **Coerenza**: stessa cornice, stessa griglia, stesse posizioni per azioni ricorrenti.
5. **Feedback immediato** a ogni azione (hover, selezione, avanzamento tempo).
6. **Unità e contesto** sempre accanto ai numeri.
7. **Lingua**: inglese di default, **italiano selezionabile** (i18n fin dall'inizio; stringhe in un
   dizionario EN/IT, scelta salvata in `localStorage`). Ogni testo visibile passa dal dizionario.
8. **Tooltip su ogni tasto**: spiega la sezione di destinazione o la funzione; predisposto a
   mostrare lo **shortcut** (tabella `SHORTCUTS`) quando lo definiremo.
