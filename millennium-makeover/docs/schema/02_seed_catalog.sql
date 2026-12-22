-- ============================================================================
--  MILLENNIUM BEYOND – seed del CATALOGO (regole/design)
--  Da caricare dopo 01_schema.sql e prima di 03_seed_body_resources.sql.
--  Valori marcati "(indic.)" sono stime di design, non dati certi dell'originale.
-- ============================================================================

-- ---- Minerali (id = ordine colonne del CSV) --------------------------------
INSERT INTO mineral (mineral_id, name, rarity) VALUES
  (1,'Hydrogen','common'), (2,'Oxygen','common'), (3,'Water','common'),
  (4,'Nitrogen','common'), (5,'Methane','uncommon'), (6,'Sulphur','uncommon'),
  (7,'Titanium','uncommon'), (8,'Aluminium','uncommon'), (9,'Copper','uncommon'),
  (10,'Silica','common'), (11,'Iron','uncommon'), (12,'Silver','rare'),
  (13,'Chromium','rare'), (14,'Platinum','rare'), (15,'Uranium','rare');

-- ---- Corpi celesti (id = ordine del CSV; Sole=99, Fascia asteroidi=50) ------
-- distance_au approssimata; le lune ereditano la distanza del pianeta.
INSERT INTO celestial_body (body_id, name, kind, parent_id, distance_au, habitable) VALUES
  (99,'Sol','star',NULL,0.00,'N'),
  (1,'Mercury','planet',99,0.39,'N'),
  (2,'Venus','planet',99,0.72,'N'),
  (3,'Earth','planet',99,1.00,'N'),      -- obiettivo finale (terraformazione)
  (4,'Moon','moon',3,1.00,'Y'),          -- Base Lunare 1 (partenza)
  (5,'Mars','planet',99,1.52,'N'),       -- avamposto nemico (Marziani)
  (6,'Phobos','moon',5,1.52,'N'),
  (7,'Deimos','moon',5,1.52,'N'),
  (8,'Jupiter','planet',99,5.20,'N'),
  (9,'Amalthea','moon',8,5.20,'N'),
  (10,'Io','moon',8,5.20,'N'),
  (11,'Europa','moon',8,5.20,'N'),
  (12,'Ganymede','moon',8,5.20,'N'),
  (13,'Callisto','moon',8,5.20,'Y'),
  (14,'Leda','moon',8,5.20,'Y'),
  (15,'Himalia','moon',8,5.20,'N'),
  (16,'Elara','moon',8,5.20,'N'),
  (17,'Pasiphae','moon',8,5.20,'N'),
  (18,'Saturn','planet',99,9.58,'N'),
  (19,'Mimas','moon',18,9.58,'N'),
  (20,'Enceladus','moon',18,9.58,'Y'),
  (21,'Tethys','moon',18,9.58,'Y'),
  (22,'Dione','moon',18,9.58,'N'),
  (23,'Rhea','moon',18,9.58,'Y'),
  (24,'Titan','moon',18,9.58,'Y'),
  (25,'Hyperion','moon',18,9.58,'Y'),
  (26,'Iapetus','moon',18,9.58,'N'),
  (27,'Phoebe','moon',18,9.58,'Y'),
  (28,'Uranus','planet',99,19.20,'N'),
  (29,'Miranda','moon',28,19.20,'Y'),
  (30,'Ariel','moon',28,19.20,'Y'),
  (31,'Umbriel','moon',28,19.20,'Y'),
  (32,'Titania','moon',28,19.20,'Y'),
  (33,'Oberon','moon',28,19.20,'Y'),
  (34,'Neptune','planet',99,30.10,'N'),
  (35,'Triton','moon',34,30.10,'Y'),
  (36,'Nereid','moon',34,30.10,'N'),
  (37,'Pluto','planet',99,39.50,'Y'),
  (38,'Charon','moon',37,39.50,'N'),
  (50,'Asteroid Belt','asteroid_belt',99,2.70,'N');  -- mineraria via Grazer
-- NB: il flag habitable qui è (indic.): bersagli candidati = corpi con risorse.
--     L'abitabilità reale si scopre in partita con la ricerca sui dati probe.

-- ---- Tipi di nave ----------------------------------------------------------
INSERT INTO ship_type (ship_type_id, name, role, cargo, speed_class, crew, notes) VALUES
  (1,'Probe','Esplorazione: scansiona pianeti e lune','none',4,NULL,'Serve Mark II per costruirla'),
  (2,'Grazer','Mineraria: estrae dalla fascia di asteroidi','minerals',2,NULL,'Auto-mine: 5 carichi Luna<->asteroidi'),
  (3,'Waverider','Corriere veloce','equipment',5,NULL,'Poca stiva, molta velocita'),
  (4,'Carrack','Trasporto di massa','both',2,NULL,'Minerali o equipaggiamento'),
  (5,'Carrier','Porta-caccia / trasporto Terraformer','equipment',3,NULL,'Atterraggio Terraformer di sola andata'),
  (6,'Fighter','Caccia drone IA','none',4,NULL,'Scudi, corazza, raggio energetico'),
  (7,'Satellite','Laser orbitale (difesa fissa)','none',NULL,NULL,'Meno corazza, piu potenza e gittata'),
  (8,'SIOS','Si smonta in colonia iniziale','equipment',3,NULL,'Specifico per il mondo di destinazione');

-- ---- Strutture / facilita --------------------------------------------------
INSERT INTO building_type (building_id, name, facility, notes) VALUES
  (1,'Life Support','LifeSupport','Supporto vitale (batterie d emergenza)'),
  (2,'Power Plant','Energy','Accende/spegne i generatori'),
  (3,'Refinery','Resources','Miniere: >=70 Kw e >=7 addetti'),
  (4,'Research Lab','Research','Ricerca e analisi dati probe'),
  (5,'Production','Production','Costruzione (solo sulla Luna)'),
  (6,'Defense','Defense','Fighter e satelliti'),
  (7,'Habitat','Habitat','+100 colonisti di capienza ciascuno'),
  (8,'Bunker','Defense','Mette al riparo equipaggiamento dagli attacchi');

-- ---- Generatori Mark I..X --------------------------------------------------
-- power_rel lasciato NULL dove il numero esatto non e noto (da misurare).
INSERT INTO generator (generator_id, mark, name, power_rel, notes) VALUES
  (1,'I','Mark I Battery',NULL,'Tecnologia base, minima ma affidabile'),
  (2,'II','Mark II Smart Lithodine',NULL,'Prerequisito per le Probe'),
  (3,'III','Mark III Generator',NULL,'Salto di generazione, piu volatile'),
  (4,'IV','Mark IV',NULL,'Piu potenza'),
  (5,'V','Mark V Fission',2.00,'Fissione: raddoppia la produzione (x2)'),
  (6,'VI','Mark VI',NULL,'Fonde tutti i concetti'),
  (7,'VII','Mark VII',NULL,'Per colonie di taglia media'),
  (8,'VIII','Mark VIII Condenser',NULL,'Fine delle carenze'),
  (9,'IX','Mark IX Singularity Tap',NULL,'Fisica della 7a dimensione'),
  (10,'X','Mark X',NULL,'Il massimo, sintesi di tutte le tecnologie');

-- ---- Tecnologie (albero ricerca) -------------------------------------------
-- effect_pct: percentuale; per bunker_storage il valore e in KG (vedi description).
INSERT INTO technology (tech_id, code, name, category, level, effect_field, effect_pct, unlocks_ship, unlocks_build, description) VALUES
  -- potenza
  (101,'NanoSyphon','Nano Syphon','power',1,'power_output',NULL,NULL,NULL,'Ripara le condutture, riduce le perdite di energia'),
  (102,'EnergyPlate','Fuel Medium','power',2,'power_output',7,NULL,NULL,'+7% output di colonia'),
  (103,'Carbonizer','Carbonizer','power',3,'power_output',3,NULL,NULL,'Rimuove la fuliggine di carbonio, +3%'),
  -- produzione
  (111,'Assembler','Assembler','production',1,'prod_speed',7,NULL,NULL,'Automazione, +7% velocita di costruzione'),
  (112,'MineralNano','Mineral Nanos','production',2,'prod_speed',4,NULL,NULL,'Nano-tech, +4%'),
  (113,'Robotic','Robotics','production',3,'prod_speed',NULL,NULL,NULL,'Miglioria robotica (indic.)'),
  -- estrazione mineraria
  (121,'OreRefine','Ore Refine','mining',1,'extraction',NULL,NULL,NULL,'Bot microscopici nei contenitori ore'),
  (122,'Electrolosis','Electrolysis','mining',2,'extraction',12,NULL,NULL,'Rimozione elementi +12% piu veloce'),
  (123,'MiningBasic','Mining Experience','mining',3,'extraction',8,NULL,NULL,'+8% estrazione'),
  -- propulsione
  (131,'SingDrive','Gravity/Singularity Drive','travel',1,'travel_speed',NULL,NULL,NULL,'Motore a gravita, migliora la velocita'),
  (132,'IonPdrive','Ion Drive','travel',2,'travel_speed',NULL,NULL,NULL,'Aumenta la velocita massima'),
  (133,'FuelScrubber','Engine Efficiency','travel',3,'travel_speed',2,NULL,NULL,'+2% velocita'),
  -- danno
  (141,'NoMiss','No Miss Lock','damage',1,'damage',12,NULL,NULL,'Colpisce sempre, +12% danno'),
  (142,'Predictor','Predictor','damage',2,'damage',7,NULL,NULL,'Colpisci dove sara il bersaglio, +7%'),
  (143,'TargetAssist','Targeting','damage',3,'damage',3,NULL,NULL,'+3% danno'),
  -- velocita fighter (inerzia)
  (151,'InertDamper','Inertial Damper','fighter_speed',1,'fighter_speed',17,NULL,NULL,'+17% velocita fighter'),
  (152,'InertiaReduce','Inertia Reduction','fighter_speed',2,'fighter_speed',11,NULL,NULL,'+11%'),
  (153,'AccelGel','Acceleration Gel','fighter_speed',3,'fighter_speed',6,NULL,NULL,'Gel anti-inerzia, +6%'),
  (154,'ConcGel','Concentrated Gel','fighter_speed',4,'fighter_speed',NULL,NULL,NULL,'Variante gel (indic.)'),
  -- scudi
  (161,'Absorbtion','Absorption','shield',1,'shield_eff',NULL,NULL,NULL,'L energia incidente ricarica gli scudi'),
  (162,'PhotonShield','Photonic Resonance','shield',2,'shield_eff',NULL,NULL,NULL,'Efficienza come l acciaio'),
  (163,'smartshield','Smart Shield','shield',3,'shield_eff',3,NULL,NULL,'Adatta la potenza dove serve, +3%'),
  -- protezione / struttura
  (171,'ShockAbsorb','Shock Absorbers','protection',1,'colony_damage',-5,NULL,NULL,'-5% danni alla colonia'),
  (172,'SecureShelf','Secure Shelves','protection',2,'bunker_storage',25,NULL,NULL,'+25 KG stivaggio protetto'),
  (173,'Expansion','Bunker Expansion','protection',3,'bunker_storage',80,NULL,NULL,'+80 KG capacita bunker'),
  (174,'MultiLevel','Multi-Level Bunker','protection',4,'bunker_storage',NULL,NULL,NULL,'Piu livelli (indic.)'),
  -- sblocchi (navi/strutture/speciali)
  (201,'Habitat','Habitat','unlock',NULL,NULL,NULL,NULL,7,'Sblocca Habitat (+100 colonisti)'),
  (202,'BunkerTech','Bunker','unlock',NULL,NULL,NULL,NULL,8,'Sblocca il Bunker'),
  (203,'FighterTech','Fighter','unlock',NULL,NULL,NULL,6,NULL,'Sblocca il caccia drone'),
  (204,'ProbeTech','Probe','unlock',NULL,NULL,NULL,1,NULL,'Sblocca la Probe'),
  (205,'GrazerTech','Grazer','unlock',NULL,NULL,NULL,2,NULL,'Sblocca il Grazer'),
  (206,'WaveriderTech','Waverider','unlock',NULL,NULL,NULL,3,NULL,'Sblocca il Waverider'),
  (207,'CarrackTech','Carrack','unlock',NULL,NULL,NULL,4,NULL,'Sblocca il Carrack'),
  (208,'CarrierTech','Carrier','unlock',NULL,NULL,NULL,5,NULL,'Sblocca il Carrier'),
  (209,'SatelliteTech','Orbital Laser','unlock',NULL,NULL,NULL,7,NULL,'Sblocca il satellite laser'),
  (210,'SIOS','S.I.O.S.','unlock',NULL,NULL,NULL,8,NULL,'Sblocca la nave-colonia'),
  (211,'Terraformer','Terraformer','unlock',NULL,NULL,NULL,NULL,NULL,'Chiave per riconquistare la Terra'),
  (212,'Vaccine','Vaccine','unlock',NULL,NULL,NULL,NULL,NULL,'Ferma l epidemia (letalita 100%)');

-- ---- Prerequisiti (esempi indic.; il grafo completo va tarato giocando) -----
INSERT INTO tech_prereq (tech_id, requires_tech) VALUES
  (102,101),   -- Fuel Medium dopo Nano Syphon
  (103,102),
  (132,131),   -- Ion Drive dopo motore a gravita
  (133,132),
  (142,141),
  (152,151),
  (153,152),
  (211,201);   -- Terraformer dopo aver padroneggiato gli Habitat (indic.)

-- ---- Tipi di evento --------------------------------------------------------
INSERT INTO event_type (event_type_id, code, name, description) VALUES
  (1,'MartianAttack','Attacco marziano','Bombe sulla colonia; spesso distrugge i generatori'),
  (2,'Disease','Epidemia','Contagio e letalita 100%: serve il Vaccino'),
  (3,'ProbeSignalLost','Segnale probe perso','Le probe smettono di operare in automatico'),
  (4,'Traitors','Traditori','Sabotaggio interno a una colonia'),
  (5,'CommanderDeath','Morte del comandante','Il comandante di colonia muore o impazzisce'),
  (6,'TerraformerFound','Terraformer trovato','Scoperti i piani del Terraformer'),
  (7,'EarthReady','Terra pronta','La terraformazione e completata: vittoria'),
  (8,'ResearchComplete','Ricerca completata','Una ricerca e terminata, ne apre altre');

-- ---- Modalita di difficolta ------------------------------------------------
INSERT INTO difficulty (difficulty_id, name, start_colonists, start_minerals, start_generator, chromium_random, all_random, notes) VALUES
  (1,'Easy',100,'Y',3,'N','N','Colonia extra, 5 Fighter, Grazer, Waverider, 5 Probe; posizioni note'),
  (2,'Normal',100,'N',1,'Y','N','Come l originale; solo il Cromo e casuale'),
  (3,'Expert',50,'N',1,'Y','Y','Solo Probe e Mark I; tutti i minerali casuali');
