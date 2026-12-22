-- ============================================================================
--  MILLENNIUM BEYOND – schema dati del remake
--  SQL ANSI (portabile Sybase ASA / MS SQL / Oracle). Note dialetto in fondo.
--
--  Due gruppi di tabelle:
--    CATALOGO  = regole/design del gioco (statico, uguale per ogni partita)
--    STATO     = una partita in corso (dinamico, una riga "game" per salvataggio)
--  Dati e regole ricavati da docs/REGOLE.md e docs/risorse_pianeti.csv.
-- ============================================================================

-- ------------------------------------------------------------------ CATALOGO

-- Minerali (15). rarity: 'common' | 'uncommon' | 'rare'
CREATE TABLE mineral (
  mineral_id   INTEGER      NOT NULL PRIMARY KEY,
  name         VARCHAR(20)  NOT NULL,
  rarity       VARCHAR(10)  NOT NULL
);

-- Corpi celesti. kind: 'star'|'planet'|'moon'|'asteroid_belt'
-- parent_id: il corpo attorno a cui orbita (pianeta per le lune; NULL per il Sole).
-- distance_au: distanza dal Sole (UA, approssimata) – influenza la resa dei generatori.
-- habitable: abitabilità di base (la scoperta reale avviene via ricerca in partita).
CREATE TABLE celestial_body (
  body_id      INTEGER      NOT NULL PRIMARY KEY,
  name         VARCHAR(20)  NOT NULL,
  kind         VARCHAR(14)  NOT NULL,
  parent_id    INTEGER          NULL REFERENCES celestial_body(body_id),
  distance_au  DECIMAL(8,3)     NULL,
  habitable    CHAR(1)      NOT NULL DEFAULT 'N'   -- 'Y'/'N'
);

-- Dotazione mineraria per corpo (solo righe > 0). Vedi 03_seed_body_resources.sql
CREATE TABLE body_resource (
  body_id      INTEGER      NOT NULL REFERENCES celestial_body(body_id),
  mineral_id   INTEGER      NOT NULL REFERENCES mineral(mineral_id),
  amount       INTEGER      NOT NULL,            -- dotazione totale estraibile
  PRIMARY KEY (body_id, mineral_id)
);

-- Tipi di nave. cargo: 'minerals'|'equipment'|'both'|'none'
CREATE TABLE ship_type (
  ship_type_id INTEGER      NOT NULL PRIMARY KEY,
  name         VARCHAR(20)  NOT NULL,
  role         VARCHAR(40)  NOT NULL,
  cargo        VARCHAR(10)  NOT NULL,
  speed_class  INTEGER          NULL,            -- 1=lento .. 5=veloce (relativo)
  crew         INTEGER          NULL,            -- equipaggio minimo (n.d. = NULL)
  notes        VARCHAR(200)     NULL
);

-- Facilità/strutture della colonia e moduli costruibili.
-- facility: pulsante di gestione ('Energy','Resources','Research','Production',
--           'Defense','LifeSupport','Habitat')
CREATE TABLE building_type (
  building_id  INTEGER      NOT NULL PRIMARY KEY,
  name         VARCHAR(20)  NOT NULL,
  facility     VARCHAR(14)  NOT NULL,
  notes        VARCHAR(200)     NULL
);

-- Generatori Mark I..X (albero energetico).
-- power_rel: potenza relativa indicativa (NULL dove il numero esatto non è noto).
CREATE TABLE generator (
  generator_id INTEGER      NOT NULL PRIMARY KEY, -- 1..10 = Mark I..X
  mark         VARCHAR(8)   NOT NULL,             -- 'I'..'X'
  name         VARCHAR(30)  NOT NULL,
  power_rel    DECIMAL(6,2)     NULL,
  notes        VARCHAR(200)     NULL
);

-- Tecnologie ricercabili.
-- category: 'power'|'production'|'mining'|'travel'|'damage'|'fighter_speed'|
--           'shield'|'protection'|'unlock'
-- effect_field: campo numerico influenzato (es. 'power_output','damage',...)
-- effect_pct: variazione percentuale (può essere negativa, es. danni colonia)
-- unlocks_*: cosa rende costruibile (per le tech di tipo 'unlock')
CREATE TABLE technology (
  tech_id         INTEGER   NOT NULL PRIMARY KEY,
  code            VARCHAR(20) NOT NULL,           -- nome modello/exe (es. 'NoMiss')
  name            VARCHAR(40) NOT NULL,
  category        VARCHAR(16) NOT NULL,
  level           INTEGER       NULL,             -- livello nella catena (1,2,3...)
  effect_field    VARCHAR(20)   NULL,
  effect_pct      DECIMAL(6,2)  NULL,
  unlocks_ship    INTEGER       NULL REFERENCES ship_type(ship_type_id),
  unlocks_build   INTEGER       NULL REFERENCES building_type(building_id),
  description      VARCHAR(300)  NULL
);

-- Prerequisiti fra tecnologie (grafo).
CREATE TABLE tech_prereq (
  tech_id         INTEGER   NOT NULL REFERENCES technology(tech_id),
  requires_tech   INTEGER   NOT NULL REFERENCES technology(tech_id),
  PRIMARY KEY (tech_id, requires_tech)
);

-- Tipi di evento.
CREATE TABLE event_type (
  event_type_id INTEGER    NOT NULL PRIMARY KEY,
  code          VARCHAR(20) NOT NULL,
  name          VARCHAR(40) NOT NULL,
  description   VARCHAR(300)   NULL
);

-- Modalità di difficoltà.
CREATE TABLE difficulty (
  difficulty_id   INTEGER   NOT NULL PRIMARY KEY,
  name            VARCHAR(10) NOT NULL,
  start_colonists INTEGER   NOT NULL,
  start_minerals  CHAR(1)   NOT NULL,            -- 'Y'/'N'
  start_generator INTEGER       NULL REFERENCES generator(generator_id),
  chromium_random CHAR(1)   NOT NULL,            -- posizione cromo casuale
  all_random      CHAR(1)   NOT NULL,            -- tutti i minerali casuali
  notes           VARCHAR(200)  NULL
);

-- --------------------------------------------------------------------- STATO

-- Una partita / salvataggio.
-- earth_state: 'destroyed'|'terraforming'|'ready'|'reclaimed'
CREATE TABLE game (
  game_id       INTEGER    NOT NULL PRIMARY KEY,
  difficulty_id INTEGER    NOT NULL REFERENCES difficulty(difficulty_id),
  game_time     INTEGER    NOT NULL DEFAULT 0,   -- ore di gioco trascorse
  earth_state   VARCHAR(12) NOT NULL DEFAULT 'destroyed',
  score         INTEGER    NOT NULL DEFAULT 0,
  created_at    TIMESTAMP      NULL
);

-- Colonie attive in una partita (inclusa la Base Lunare 1).
CREATE TABLE colony (
  colony_id        INTEGER NOT NULL PRIMARY KEY,
  game_id          INTEGER NOT NULL REFERENCES game(game_id),
  body_id          INTEGER NOT NULL REFERENCES celestial_body(body_id),
  name             VARCHAR(40) NOT NULL,
  population        INTEGER NOT NULL DEFAULT 0,  -- personale addestrato
  habitats          INTEGER NOT NULL DEFAULT 1,  -- capienza = habitats * 100
  active_generator INTEGER     NULL REFERENCES generator(generator_id),
  mining_on        CHAR(1) NOT NULL DEFAULT 'N'
);

-- Scorte minerali per colonia.
CREATE TABLE colony_stock (
  colony_id   INTEGER NOT NULL REFERENCES colony(colony_id),
  mineral_id  INTEGER NOT NULL REFERENCES mineral(mineral_id),
  stock       DECIMAL(12,2) NOT NULL DEFAULT 0,
  PRIMARY KEY (colony_id, mineral_id)
);

-- Edifici posseduti da una colonia.
CREATE TABLE colony_building (
  colony_id   INTEGER NOT NULL REFERENCES colony(colony_id),
  building_id INTEGER NOT NULL REFERENCES building_type(building_id),
  qty         INTEGER NOT NULL DEFAULT 1,
  PRIMARY KEY (colony_id, building_id)
);

-- Navi di una partita.
-- location: 'docked'|'orbit'|'transit'|'landed'
CREATE TABLE ship (
  ship_id       INTEGER   NOT NULL PRIMARY KEY,
  game_id       INTEGER   NOT NULL REFERENCES game(game_id),
  ship_type_id  INTEGER   NOT NULL REFERENCES ship_type(ship_type_id),
  name          VARCHAR(40) NOT NULL,
  location      VARCHAR(10) NOT NULL DEFAULT 'docked',
  at_body_id    INTEGER       NULL REFERENCES celestial_body(body_id),
  dest_body_id  INTEGER       NULL REFERENCES celestial_body(body_id),
  eta_hours     INTEGER       NULL,
  crew          INTEGER   NOT NULL DEFAULT 0,
  auto_mine     CHAR(1)   NOT NULL DEFAULT 'N'
);

-- Carico della nave (minerali).
CREATE TABLE ship_cargo (
  ship_id     INTEGER NOT NULL REFERENCES ship(ship_id),
  mineral_id  INTEGER NOT NULL REFERENCES mineral(mineral_id),
  qty         DECIMAL(12,2) NOT NULL,
  PRIMARY KEY (ship_id, mineral_id)
);

-- Stato tecnologie per partita.
-- status: 'unknown'|'available'|'researching'|'done'
CREATE TABLE game_tech (
  game_id     INTEGER NOT NULL REFERENCES game(game_id),
  tech_id     INTEGER NOT NULL REFERENCES technology(tech_id),
  status      VARCHAR(12) NOT NULL DEFAULT 'unknown',
  progress    INTEGER NOT NULL DEFAULT 0,        -- 0..100
  PRIMARY KEY (game_id, tech_id)
);

-- Stato di scansione/ricerca dei corpi in una partita.
-- probe_state: 'unprobed'|'enroute'|'probed'|'researched'
CREATE TABLE game_body (
  game_id     INTEGER NOT NULL REFERENCES game(game_id),
  body_id     INTEGER NOT NULL REFERENCES celestial_body(body_id),
  probe_state VARCHAR(12) NOT NULL DEFAULT 'unprobed',
  PRIMARY KEY (game_id, body_id)
);

-- Coda di produzione (costruzione sulla Luna).
-- item_kind: 'ship'|'building'|'generator'
CREATE TABLE production_queue (
  queue_id     INTEGER  NOT NULL PRIMARY KEY,
  game_id      INTEGER  NOT NULL REFERENCES game(game_id),
  colony_id    INTEGER  NOT NULL REFERENCES colony(colony_id),
  item_kind    VARCHAR(10) NOT NULL,
  item_ref     INTEGER  NOT NULL,                -- id nel catalogo corrispondente
  remaining    INTEGER  NOT NULL,                -- ore residue
  position     INTEGER  NOT NULL
);

-- Diario eventi di una partita.
CREATE TABLE game_event (
  event_id      INTEGER NOT NULL PRIMARY KEY,
  game_id       INTEGER NOT NULL REFERENCES game(game_id),
  event_type_id INTEGER NOT NULL REFERENCES event_type(event_type_id),
  colony_id     INTEGER     NULL REFERENCES colony(colony_id),
  at_time       INTEGER NOT NULL                 -- ora di gioco
);

-- ============================================================================
--  NOTE DIALETTO
--  - Chiavi auto-incrementali: Sybase ASA  -> DEFAULT AUTOINCREMENT
--                              MS SQL       -> IDENTITY(1,1)
--                              Oracle       -> GENERATED ... AS IDENTITY (12c+)
--    Qui le PK sono INTEGER espliciti per portare i seed senza ambiguità.
--  - Booleani come CHAR(1) 'Y'/'N' per compatibilità (Oracle non ha BOOLEAN in tabella).
--  - TIMESTAMP: Oracle usa TIMESTAMP; MS SQL usa DATETIME2; ASA usa TIMESTAMP.
-- ============================================================================
