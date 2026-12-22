# Millennium Beyond – schema dati

Modello relazionale del remake, ricavato da [`../REGOLE.md`](../REGOLE.md) e
[`../risorse_pianeti.csv`](../risorse_pianeti.csv).

## File (caricare in quest'ordine)

1. `01_schema.sql` – DDL (`CREATE TABLE`). SQL ANSI portabile; note dialetto Sybase ASA /
   MS SQL / Oracle in fondo al file.
2. `02_seed_catalog.sql` – dati di **catalogo** (design): minerali, corpi celesti, navi,
   strutture, generatori Mark I–X, albero tecnologico con le percentuali, eventi, difficoltà.
3. `03_seed_body_resources.sql` – dotazione mineraria per corpo (generato dal CSV).

Provato con SQLite (`sqlite3 mb.db < 01_... < 02_... < 03_...`): 15 minerali, 40 corpi,
21 con risorse, 38 tecnologie, 8 navi, 10 generatori.

## Struttura

Due gruppi di tabelle:

- **Catalogo** (statico, uguale a ogni partita): `mineral`, `celestial_body`, `body_resource`,
  `ship_type`, `building_type`, `generator`, `technology`, `tech_prereq`, `event_type`, `difficulty`.
- **Stato** (una partita = una riga `game`): `colony`, `colony_stock`, `colony_building`,
  `ship`, `ship_cargo`, `game_tech`, `game_body`, `production_queue`, `game_event`.

## Esempi

```sql
-- I 5 corpi più ricchi di minerali
SELECT b.name, SUM(r.amount) AS tot
FROM body_resource r JOIN celestial_body b ON b.body_id = r.body_id
GROUP BY b.name ORDER BY tot DESC;

-- Dove si trova il Cromo (minerale strategico)
SELECT b.name, r.amount
FROM body_resource r JOIN celestial_body b ON b.body_id = r.body_id
WHERE r.mineral_id = 13 ORDER BY r.amount DESC;
```

## Avvertenze

- I valori marcati `(indic.)` nei seed sono stime di design, non dati certi dell'originale
  (albero dei prerequisiti, alcune percentuali, abitabilità dei corpi, potenza dei generatori).
  Vanno tarati giocando l'originale: vedi §12 di `REGOLE.md`.
- `effect_pct` della categoria `protection` per il bunker è in **kg**, non in percentuale
  (annotato nella `description`).
