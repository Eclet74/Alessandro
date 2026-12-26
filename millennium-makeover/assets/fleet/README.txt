Flotta — profili vettoriali blueprint (vista laterale), fondo trasparente.

9 navi: probe, grazer, waverider, carrack, fleet_carrier, orbital_laser, sios, terraformer, fighter.

Rifiniture applicate rispetto agli originali:
- Rimossi width/height fissi (alcuni distorcevano l'aspetto, es. probe e orbital_laser);
  mantenuto solo il viewBox + preserveAspectRatio="xMidYMid meet".
- Colori portati a currentColor: il contorno eredita il colore del tema (cyan),
  le linee strutturali usano currentColor con stroke-opacity 0.3 (due toni).
- Rimossi gli id di gruppo (erano duplicati tra i file e in parte in italiano);
  nessun riferimento url(#...) nel set, quindi rimozione sicura.

Note: le linee strutturali interne sono tracciate a mano (centinaia di segmenti brevi
per nave) e a dimensione reale di gioco (~150-220px) leggono come texture tecnica.
