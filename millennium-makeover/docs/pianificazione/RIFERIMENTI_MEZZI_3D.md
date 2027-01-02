# Riferimenti mezzi per i 3D — brief per generare le bitmap di base

Scopo: l'utente genera **bitmap di riferimento** (concept art) di ogni mezzo; poi io le uso come base per modellare i **3D reali** (Three.js, single‑file) da mostrare dietro lo schermo CRT con il callout (nome · destinazione · giorni).

> ⚠️ **Non copiare l'arte originale Amiga** (Electric Dreams, coperta da copyright): sono **design nostri**, ispirati ai ruoli canonici ma originali. I dati (equipaggio/cargo/funzione) vengono dal manuale e da `GESTIONE_VEICOLI_FEDELE.md`.

---

## Guida di stile condivisa (vale per TUTTE le immagini)
Per far sì che il set sia coerente e utile a ricostruire i 3D:

- **Estetica:** hard sci‑fi industriale/utilitaristico, realistico ma non lucido da vetrina. Scafi **metallici** con **pannellatura**, rivetti, greeble, leggera usura. Niente fantasy, niente colori accesi.
- **Palette:** gunmetal / grigio‑blu acciaio come base; accenti minimi (luci di posizione ambra calde, dettagli tech ciano). Stessa palette per tutti.
- **Luce:** una **key fredda** forte + fill morbido, **sfondo nero/spazio piatto**, leggero rim‑light sui bordi; **motori con bagliore arancio**. Stessa luce per tutti.
- **Inquadratura (importante per il 3D):** per ogni mezzo, idealmente **3 viste ortografiche** su sfondo neutro, mezzo centrato, nessuna prospettiva esagerata:
  1. **3/4 anteriore** (eroe, leggermente dall'alto‑sinistra),
  2. **profilo laterale** puro,
  3. **vista dall'alto**.
  Se puoi generarne solo una, fai la **3/4 anteriore**. Una vista **ortografica** (non prospettica) è la più facile da modellare.
- **Pulizia:** un solo mezzo per immagine, **nessun testo/UI/watermark**, niente pianeti o astronavi sullo sfondo, niente persone.
- **Coerenza di scala:** i piccoli (Probe, Fighter) snelli e compatti; le navi capitali (Carrack, Fleet Carrier) **stratificate, a più ponti**, massicce. Mantieni le **proporzioni relative** indicate sotto.
- **Formato:** PNG/WebP, lato lungo ≥ 1024 px, sfondo uniforme (meglio se trasparente o nero pieno), così ritaglio e uso pulito.

Suggerimento: genera prima **un mezzo "ancora"** (es. il Carrack) per fissare stile/luce/palette, poi chiedi gli altri "**stesso stile, stessa luce, stessa palette del precedente**".

---

## I mezzi (ordine di priorità consigliato)

### 1. Carrack — incrociatore da trasporto (ANCORA del set)
- **Ruolo:** grande cargo; sposta minerali **o** equipaggiamento tra le basi. L'**unica** che può caricare un **generatore**. Equipaggio **80**, cargo **1000 t**.
- **Silhouette:** nave lunga e robusta, **spina dorsale centrale** con grandi **stive modulari a container** lungo i fianchi; **ponte di comando** rialzato verso la prua; grappoli di **motori** a poppa.
- **Dettagli:** portelli di stiva, bracci/ganci di carico, un **modulo generatore** agganciabile in evidenza, luci di posizione ambra lungo la fiancata.
- **Prompt EN:** *"Industrial hard sci‑fi cargo cruiser, long utilitarian hull with a central spine and large modular container holds along the flanks, raised command bridge near the bow, clustered rear engines, gunmetal metallic hull with panel lines and greebles, warm amber running lights, orthographic 3/4 front view, dramatic cool key light, plain black background, no text."*

### 2. Fleet Carrier — portanavi capitale
- **Ruolo:** enorme, **solo equipaggiamento**; **unica nave che lancia i caccia** in volo/orbita. Equipaggio **160**, cargo **1050 t**. È il mezzo della conquista di Marte.
- **Silhouette:** scafo massiccio **a ponti sovrapposti**, ampio **ponte di volo** piatto con **catapulte/baie di lancio** per i caccia, **isola/torre di comando** laterale (stile portaerei), grande **cluster motori** a poppa.
- **Dettagli:** portelloni hangar aperti con caccia intravisti, antenne/radar sulla torre, cannoni difensivi, molti pannelli e greeble.
- **Prompt EN:** *"Massive hard sci‑fi capital carrier spaceship, layered multi‑deck hull with a wide flat flight deck and fighter launch bays/catapults, a side command island tower with radar masts, huge rear engine cluster, gunmetal panelled hull, amber running lights, orthographic 3/4 front view, cool dramatic lighting, plain black background, no text."*

### 3. Grazer — nave mineraria (fascia asteroidi)
- **Ruolo:** mina gli **asteroidi**; autopilota va→estrae→torna→scarica. Equipaggio **4**, cargo **250 t**.
- **Silhouette:** mezzo **tozzo e industriale**; **collettore/fresa frontale** (imbuto o ruota dentata) per raccogliere il minerale; **serbatoi/silos** di ore sul dorso; piccola cabina per 4.
- **Dettagli:** bracci robotici, polvere/graffi, fari di lavoro, tubi e condotti esterni.
- **Prompt EN:** *"Rugged hard sci‑fi asteroid mining ship, stocky industrial body with a frontal ore‑collector intake (funnel/grinder), ore storage tanks on the back, robotic arms, small cockpit, worn gunmetal hull with panel lines and work lights, orthographic 3/4 front view, cool key light, plain black background, no text."*

### 4. Waverider — piccolo trasporto
- **Ruolo:** cargo piccolo, minerali **o** equipaggiamento (non per grandi volumi). Equipaggio **10**, cargo **50 t**.
- **Silhouette:** navetta **compatta e agile**, una **stiva modesta** centrale, cabina equipaggio, **due motori**; più "snella" del Carrack.
- **Dettagli:** portello di carico posteriore, piccole alette/radiatori, luci di posizione.
- **Prompt EN:** *"Compact hard sci‑fi light transport shuttle, modest central cargo pod, crew cabin, twin engines, sleek‑but‑utilitarian gunmetal hull with panel lines, amber lights, orthographic 3/4 front view, cool lighting, plain black background, no text."*

### 5. S.I.O.S. — fondatrice di colonie
- **Ruolo:** fonda colonie: porta **equipaggiamento + personale + materiali**. **Senza equipaggio** (automatica).
- **Silhouette:** **lander** bulboso e massiccio, **moduli‑colonia/habitat** dispiegabili (pod prefabbricati), **zampe d'atterraggio**, nessuna cabina.
- **Dettagli:** container abitativi agganciati, gru di dispiegamento, antenne, retrorazzi d'atterraggio.
- **Prompt EN:** *"Hard sci‑fi colony‑seeder lander, bulky utilitarian body carrying deployable prefab habitat/colony modules, landing legs, deployment crane, no cockpit (unmanned), gunmetal panelled hull, orthographic 3/4 front view, cool lighting, plain black background, no text."*

### 6. Fighter — caccia monoposto
- **Ruolo:** caccia da difesa, lanciato dal Fleet Carrier / Base Fighter Reserve. **Monoposto**.
- **Silhouette:** piccolo e **affusolato**, **ali a freccia**, **canopy** a bolla, **cannoni**, **un motore**; agile e aggressivo.
- **Dettagli:** prese d'aria, missili/cannoni sotto le ali, numero di coda dipinto (senza testo leggibile), pinna dorsale.
- **Prompt EN:** *"Small hard sci‑fi single‑seat space fighter, sleek swept‑wing fuselage, bubble canopy, nose and wing cannons, single engine, dorsal fin, gunmetal hull with panel lines, orthographic 3/4 front view, cool dramatic lighting, plain black background, no text."*

### 7. Probe — sonda esplorativa
- **Ruolo:** esplora un corpo (solo dati, **niente carico**); **automatica**, deve **atterrare** per raccogliere i dati. La più piccola.
- **Silhouette:** piccolo corpo strumentale, **parabola/sensore frontale** e antenne, booms ripiegabili, piccolo propulsore ionico; **nessuna cabina**.
- **Dettagli:** pannelli solari, sensori, niente finestrini; look "satellite".
- **Prompt EN:** *"Small unmanned space probe, compact instrument body with a forward sensor dish and antennae, folding instrument booms, small ion thruster, solar panels, no cockpit, gunmetal hull, orthographic 3/4 front view, cool lighting, plain black background, no text."*

### 8. Orbital Laser — satellite d'arma
- **Ruolo:** satellite automatico; **distrutto dopo un solo colpo** (usa e getta). **Senza equipaggio**.
- **Silhouette:** piattaforma compatta con **grande lente/canna focalizzante** frontale, **radiatori**, gimbal di puntamento; aspetto spartano/espandibile.
- **Dettagli:** condensatori, pannelli radiativi, piccoli propulsori di assetto.
- **Prompt EN:** *"Hard sci‑fi unmanned orbital laser weapon satellite, compact platform with a single large focusing lens/barrel, radiator panels, aiming gimbal, small attitude thrusters, utilitarian gunmetal hull, orthographic 3/4 front view, cool lighting, plain black background, no text."*

### 9. Terraformer — macchina di terraformazione
- **Ruolo:** consegnato sulla **Terra** (dal Juggernaut) per terraformarla. Non è una nave "da volo" ma un **impianto** industriale.
- **Silhouette:** grande **processore atmosferico**: **torri/camini** che sfiatano vapore, **cupole**, serbatoi, strutture a traliccio; massiccio e radicato.
- **Dettagli:** condotti, scambiatori, luci di processo, vapori/emissioni.
- **Prompt EN:** *"Hard sci‑fi planetary terraforming machine, massive industrial atmospheric processor with venting towers/stacks, domes, tanks and truss structures, utilitarian metallic materials, venting vapor, orthographic 3/4 view, cool lighting, plain black background, no text."*

### 10. Juggernaut — Fleet Carrier riconvertito (opzionale)
- **Ruolo:** Fleet Carrier **riconvertito** per la consegna **sola andata** del Terraformer sulla Terra.
- **Silhouette:** come il Fleet Carrier ma **spogliato/rinforzato**, con il grosso **carico Terraformer agganciato** sul dorso; meno baie caccia, più struttura di carico.
- **Prompt EN:** *"Hard sci‑fi heavy one‑way hauler, a converted capital carrier stripped down and reinforced, carrying a large terraforming payload clamped on its back, gunmetal panelled hull, orthographic 3/4 front view, cool lighting, plain black background, no text."*

---

## Come passarmele
Quando hai le bitmap, passamele (anche una vista per mezzo va bene; 3 viste ortografiche = 3D migliore). Dimmi quale mezzo è quale. Io le userò come riferimento per **modellare i 3D** mantenendo silhouette e dettagli, poi li integro nel visore CRT con il callout.
