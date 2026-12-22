-- Seed: dotazione mineraria per corpo celeste (dati originale Millennium 2.2).
-- Generato da gen_seed_resources.py; non modificare a mano.

-- Corpi (ordine = id):
-- 1=Mercury, 2=Venus, 3=Earth, 4=Moon, 5=Mars, 6=Phobos, 7=Deimos, 8=Jupiter, 9=Amalthea, 10=Io, 11=Europa, 12=Ganymede, 13=Callisto, 14=Leda, 15=Himalia, 16=Elara, 17=Pasiphae, 18=Saturn, 19=Mimas, 20=Enceladus, 21=Tethys, 22=Dione, 23=Rhea, 24=Titan, 25=Hyperion, 26=Iapetus, 27=Phoebe, 28=Uranus, 29=Miranda, 30=Ariel, 31=Umbriel, 32=Titania, 33=Oberon, 34=Neptune, 35=Triton, 36=Nereid, 37=Pluto, 38=Charon

-- Earth
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (3,1,375),
  (3,2,4500),
  (3,3,5625),
  (3,4,5250),
  (3,5,750),
  (3,6,1171),
  (3,7,2250),
  (3,8,2625),
  (3,9,2812),
  (3,10,5062),
  (3,11,3750),
  (3,12,937),
  (3,13,1312),
  (3,14,562),
  (3,15,375);

-- Moon
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (4,1,375),
  (4,2,2625),
  (4,3,375),
  (4,4,375),
  (4,7,5625),
  (4,8,3937),
  (4,10,4125),
  (4,11,3375);

-- Mars
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (5,1,375),
  (5,2,750),
  (5,3,1500),
  (5,4,492),
  (5,10,4500),
  (5,11,5625),
  (5,12,750);

-- Callisto
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (13,1,375),
  (13,4,375),
  (13,6,750),
  (13,7,2625),
  (13,8,1687),
  (13,9,1125),
  (13,10,3750),
  (13,11,3000),
  (13,12,375),
  (13,14,750);

-- Leda
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (14,1,375),
  (14,4,375),
  (14,5,3000),
  (14,6,1125),
  (14,9,750),
  (14,10,1875),
  (14,11,1312),
  (14,15,937);

-- Saturn
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (18,1,5625),
  (18,2,750),
  (18,3,375),
  (18,4,2625),
  (18,5,375),
  (18,6,1125),
  (18,10,5625),
  (18,11,3375);

-- Enceladus
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (20,1,750),
  (20,2,375),
  (20,3,375),
  (20,4,375),
  (20,8,2250),
  (20,10,2437),
  (20,11,1312);

-- Tethys
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (21,1,562),
  (21,2,281),
  (21,3,375),
  (21,4,187),
  (21,5,187),
  (21,8,1312),
  (21,9,750),
  (21,10,4500),
  (21,15,4125);

-- Rhea
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (23,1,187),
  (23,2,187),
  (23,3,178),
  (23,4,375),
  (23,10,5625),
  (23,14,3937);

-- Titan
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (24,1,750),
  (24,2,187),
  (24,4,1875),
  (24,5,562),
  (24,12,1125),
  (24,14,1500),
  (24,15,1687);

-- Hyperion
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (25,5,375),
  (25,6,1875),
  (25,8,1687),
  (25,9,750),
  (25,15,562);

-- Phoebe
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (27,1,375),
  (27,2,375),
  (27,3,187),
  (27,4,562),
  (27,5,375),
  (27,7,1500),
  (27,10,3750),
  (27,11,1312);

-- Uranus
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (28,1,187),
  (28,4,750),
  (28,5,2062),
  (28,6,375),
  (28,7,562),
  (28,9,2625),
  (28,10,3000),
  (28,11,1312),
  (28,15,750);

-- Miranda
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (29,9,375),
  (29,10,5625),
  (29,11,1500),
  (29,12,3375),
  (29,14,375);

-- Ariel
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (30,1,562),
  (30,2,187),
  (30,4,1687),
  (30,5,187),
  (30,6,1218),
  (30,8,3187),
  (30,10,4921),
  (30,14,937);

-- Umbriel
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (31,1,187),
  (31,2,375),
  (31,4,187),
  (31,6,1500),
  (31,10,5250);

-- Titania
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (32,1,1312),
  (32,2,187),
  (32,3,187),
  (32,5,1875),
  (32,6,1125),
  (32,9,375),
  (32,10,3000),
  (32,12,937);

-- Oberon
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (33,1,375),
  (33,2,275),
  (33,3,937),
  (33,4,562),
  (33,7,750),
  (33,8,375),
  (33,10,2625),
  (33,11,937),
  (33,15,1593);

-- Neptune
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (34,1,562),
  (34,5,1687),
  (34,6,562),
  (34,8,3000),
  (34,9,2437),
  (34,10,1312),
  (34,11,1687),
  (34,14,2625),
  (34,15,187);

-- Triton
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (35,1,1312),
  (35,2,1125),
  (35,3,1500),
  (35,4,562),
  (35,5,375),
  (35,7,2625),
  (35,10,3375),
  (35,13,3187),
  (35,14,187);

-- Pluto
INSERT INTO body_resource (body_id, mineral_id, amount) VALUES
  (37,1,937),
  (37,4,375),
  (37,5,1687),
  (37,6,937),
  (37,10,4875),
  (37,14,1687),
  (37,15,750);
