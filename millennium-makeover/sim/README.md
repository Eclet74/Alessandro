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
attacchi subiti, tecnologie, punteggio CTR). Cambiando `--seed` variano attacchi ed epidemie.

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
