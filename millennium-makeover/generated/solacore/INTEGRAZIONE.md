# SOLACORE — avatar: mappa espressioni → stati di gioco e piano d'integrazione

Stato: **INTEGRATO nel gioco** (`game/index.html`). Avatar a 9 espressioni
(aggiunto il volto "sconfitta"). Portrait: scelta l'**opzione 1**.
Prototipo monitor di riferimento: `monitor.html`.

Com'è integrato:
- **Desktop**: monitor SOLACORE in alto a destra sull'hub (cornice, scan line
  azzurre animate con sfarfallio, sweep, vignettatura), nascosto in portrait.
- **Comms (terminale eventi)**: avatar grande e centrato nel dialogo — presenza
  principale in portrait.
- **Toast advisor**: mini-avatar al posto della vecchia icona.
- Controller `solMood()` (in `game/index.html`) mappa lo stato a espressione+modalità
  e aggiorna tutte le istanze; chiamato da `renderScreen`, `showComm`, `showEnd`, `showAdv`.
- Componente namespacizzato (`.sa-root`, id `sid-*`, classi `sa-*`): nessuna collisione
  col gioco. Verificato dal vivo (desktop+portrait) senza errori JS, 120 giorni di partita.

## 1. Mappa espressioni → stati di gioco

| Stato di gioco | Espressione | Modalità |
|---|---|---|
| Hub inattivo, tutto ok | `neutral` (o `satisfied` se morale alto) | `standby` |
| Dopo un'azione dell'utente | (invariata) | `listening` (breve) |
| Tutorial attivo (Facile) | `attentive` | `speaking` |
| SOLACORE mostra un messaggio | (espressione del contesto) | `speaking` |
| Evento: epidemia | `concerned` (o `alarm` se grave) | `speaking` |
| Evento: segnale/scoperta (buono) | `positive` / `attentive` | `speaking` |
| Evento: sabotaggio | `concerned` / `serious` | `speaking` |
| Avviso marziano (warned) | `serious` | `speaking` |
| Attacco marziano in corso | `alarm` | `speaking` |
| Deficit energetico | `concerned` | — |
| Salute/morale bassi | `concerned` | — |
| Ricerca/costruzione completata, traguardo | `satisfied` / `positive` | `speaking` |
| Vittoria | `satisfied` (+`positive`) | `speaking` |
| Sconfitta | `concerned` (manca un "triste" dedicato) | `standby` |

## 2. Buchi / note

- **Manca un'espressione "triste/sconfitta/offline" dedicata.** Per la sconfitta
  si userebbe `concerned`. Se serve, aggiungo una 9ª espressione (occhi socchiusi
  verso il basso, bocca all'ingiù, core affievolito).
- **`confused`/perplessa poco usata**: la si può legare agli eventi di anomalia /
  segnale perso (es. sonda che perde il contatto), altrimenti resta inutilizzata.
- Le 3 modalità coprono: `standby` (idle), `listening` (dopo azione), `speaking`
  (mentre c'è testo a schermo). In `speaking` la bocca si anima.

## 3. Controller previsto

- `setSolacore(expr, mode)`: toglie le classi `expr-*`/`mode-*` e ne imposta una
  di ciascuna sull'`#avatar` (namespacizzato) del monitor.
- `solacoreMood()`: calcola l'espressione dallo stato con priorità
  **attacco > emergenza > avviso marziano > deficit > evento > traguardo > idle**,
  chiamato in `renderScreen()` e dopo `economyTick()`; `mode='speaking'` finché
  c'è un messaggio SOLACORE/tutorial attivo, altrimenti `standby`/`listening`.

## 4. Integrazione — DESKTOP (orizzontale)

- Monitor olografico SOLACORE in un angolo dell'hub, vicino alle scritte
  (l'utente ha confermato che lì c'è spazio).
- Cornice con intestazione `SOLACORE · IA DI COMANDO`, scan line azzurre (#58d3e6)
  animate con leggero sfarfallio, sweep verticale, vignettatura CRT.
- **Una sola istanza** dell'SVG, con `id`/classi **namespacizzati** (prefisso `sol-`)
  per non interferire col gioco (unica collisione reale: la classe `.node`, usata
  1 volta nel gioco).

## 5. Integrazione — PORTRAIT (telefono) — DA DECIDERE INSIEME

Un monitor grande ruberebbe troppo spazio in verticale. Opzioni:

1. **(consigliata) Niente monitor fisso sull'hub**: l'avatar compare solo nel
   terminale eventi (già a schermo intero) e come mini-avatar nel toast advisor.
   Zero spazio rubato all'hub.
2. **Mini-chip in topbar**: faccia piccola (~34px) accanto al logo MB, sempre
   visibile ma minima.
3. **Monitor collassabile**: barra sottile "SOLACORE" che si espande al tap.

## 6. Prossimi passi

1. Confermare direzione monitor desktop + scelta portrait.
2. Namespacizzare l'SVG e inlinearlo una volta nel gioco.
3. Aggiungere il monitor all'hub (desktop) nascosto in `body.mob`.
4. Collegare `solacoreMood()` agli stati.
5. Build + verifica desktop/portrait + commit.
