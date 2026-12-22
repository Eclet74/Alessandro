# Millennium Beyond – motore di simulazione (prototipo)

Implementazione **headless** delle regole (vedi [`../docs/REGOLE.md`](../docs/REGOLE.md)): fa
scorrere il tempo e risolve **a numeri** energia, miniere, ricerca, produzione, voli delle sonde e
attacchi marziani, senza grafica. Serve a due cose:

1. **validare le regole** end-to-end prima di scrivere il gioco vero;
2. **bilanciare**: girando molte partite si tarano i numeri incerti (REGOLE §12).

La versione finale in Godot/C# ricalcherà questa stessa logica. Battaglie e viaggi restano
risolti a numeri finché non servirà il 3D.

Il motore ora simula **l'intera partita, fino alla vittoria**: economia della Base Lunare,
esplorazione, fondazione di colonie (S.I.O.S.), logistica dei minerali tra colonie e Luna,
conquista di Marte (Fleet Carrier), Terraformer → Terra e il finale con l'armata.

## File

- `balance.py` – tutte le costanti tarabili in un posto solo (energia, costi, tempi, probabilità eventi).
- `engine.py` – stato di gioco e ciclo temporale (`tick_hour`, eventi, colonie, logistica, vittoria).
- `run.py` – il "comandante automatico" che gioca l'intera campagna e stampa la cronologia degli esiti.

Dati reali dell'originale caricati automaticamente da `../docs/originale/` (potenza SolaGen per
sistema, tempi di viaggio, costi/tempi di produzione) e dallo schema SQL in `../docs/schema`.

## Uso

```bash
cd sim
python3 run.py --days 6000 --seed 1 --difficulty normal
```

Stampa la cronologia datata dell'intera campagna e l'esito finale (vittoria + anno, colonie,
attacchi subiti, tecnologie, punteggio CTR). Cambiando `--seed` variano attacchi, epidemie e
razzie (quindi il giorno esatto della vittoria).

### Difficoltà (`--difficulty easy|normal|expert`)

Fedele all'originale, il livello cambia soprattutto l'avvio e l'attrito, non l'esito:

| livello | SolaGen iniziale | coloni | attacchi | razzie | armata | miniere | Carrack |
|---------|------------------|-------:|---------:|-------:|-------:|--------:|--------:|
| easy    | Mark III         | 100    | rari, tardivi | 1% | 120 | +30% | +40% |
| normal  | Mark I           | 100    | come l'originale | 2% | 240 | — | — |
| expert  | Mark I           | 50     | frequenti, precoci | 3,5% | 360 | −20% | −35% |

### Bilanciamento Monte Carlo (`--runs N`)

```bash
python3 run.py --runs 50 --all-difficulties --days 9000
```

Gioca N partite per livello e stampa una tabella con tasso di vittoria, giorno di vittoria
(medio/min/max), sconfitte, partite non concluse e attacchi medi — lo strumento per tarare i
numeri in `balance.py`. Esempio (20 partite):

```
  livello   vittorie  g.medio  g.min  g.max  sconfitte  non concl.  attacchi~
  easy         20/20     1119   1115   1144          0           0          9
  normal       20/20     1135   1131   1160          0           0         20
  expert       20/20     1151   1037   1174          0           0         37
```

Lettura: su easy/normal la partita è sempre vincibile (il Bunker mette al sicuro la base); la
difficoltà sposta il *ritmo* (≈1119→1151 giorni) e l'attrito (9→37 attacchi). Su **expert**
(50 coloni = esattamente la soglia mineraria) su campioni più ampi compare un **~5% di sconfitte**:
dopo le prime perdite la Luna scende sotto 50 abitanti, le miniere si fermano e la base può entrare
in spirale mortale prima di riprendersi. Il collo di bottiglia dell'endgame è la logistica del Cromo
da Tritone (Nettuno, ~292 giorni di viaggio), non l'economia lunare.

### Arco di una partita tipo (seed 1)

| Giorno | Evento |
|-------:|--------|
| 5–125  | SolaGen Mark I → X; esplosione del MkIII (giorno 16); Bunker |
| 194–734 | Colonie: Leda, Callisto, Miranda (→ sblocca Fleet Carrier), Triton (Cromo) |
| 718–748 | Fleet Carrier costruito → **Marte conquistato** (gli attacchi cessano) |
| 753–1098 | Terraformer ricercato e costruito (220 di Cromo da Tritone) |
| 1101–1131 | Armata di 240 caccia → colonie indipendenti → terraformazione → **vittoria** |

## Note

- Legge il catalogo direttamente dallo schema SQL e i bilanciamenti dai CSV dell'originale, così i
  dati restano un'unica fonte di verità.
- Le miniere modellano la **portata** del giacimento (produzione continua), non un deposito finito:
  l'"amount" di `risorse_pianeti.csv` è la ricchezza del corpo.
- I numeri non certi (ritmo di estrazione, portata dei Carrack, probabilità eventi) sono in
  `balance.py` e si affinano lì senza toccare la logica.
