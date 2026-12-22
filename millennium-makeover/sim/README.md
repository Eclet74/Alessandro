# Millennium Beyond – motore di simulazione (prototipo)

Implementazione **headless** delle regole (vedi [`../docs/REGOLE.md`](../docs/REGOLE.md)): fa
scorrere il tempo e risolve **a numeri** energia, miniere, ricerca, produzione, voli delle sonde e
attacchi marziani, senza grafica. Serve a due cose:

1. **validare le regole** end-to-end prima di scrivere il gioco vero;
2. **bilanciare**: girando molte partite si tarano i numeri incerti (REGOLE §12).

La versione finale in Godot/C# ricalcherà questa stessa logica. Battaglie e viaggi restano
risolti a numeri finché non servirà il 3D.

## File

- `balance.py` – tutte le costanti tarabili in un posto solo (energia, costi, tempi, probabilità eventi).
- `engine.py` – stato di gioco e ciclo temporale (`Game.tick_hour`, eventi giornalieri).
- `run.py` – un "comandante automatico" che gioca una partita e stampa la cronologia degli esiti.

## Uso

```bash
cd sim
python3 run.py --days 400 --seed 1 --difficulty normal
```

Stampa la cronologia datata (ricerche, costruzioni, sonde, attacchi, epidemie) e lo stato finale
(popolazione, generatore, tecnologie, scorte, punteggio). Cambiando `--seed` si vedono partite
diverse; `--difficulty easy|normal|expert` cambia le condizioni iniziali.

## Note

- Legge il catalogo direttamente dallo schema SQL in `../docs/schema`, così i dati restano
  un'unica fonte di verità.
- È un **prototipo**: la policy del comandante è volutamente semplice (non costruisce ancora
  Grazer né fonda nuove colonie), per questo l'Alluminio può diventare un collo di bottiglia —
  esattamente il tipo di squilibrio che questo strumento serve a far emergere e tarare.
- I numeri in `balance.py` sono stime: si affinano qui senza toccare la logica.
