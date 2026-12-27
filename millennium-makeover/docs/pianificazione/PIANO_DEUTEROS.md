# PIANO DEUTEROS — Evoluzione verso un gioco originale ed evoluto

**Bozza del 27/12/2026 — DA VALIDARE.** Nessuna build finché non approvi la roadmap.

**Decisione presa (27/12):** *evoluzione a tappe*. Teniamo la base Millennium fedele come **atto 1** e vi stratifichiamo sopra le meccaniche di **Deuteros: The Next Millennium** (1991, Ian Bird), il seguito diretto di Millennium 2.2. Non è un tradimento dell'originale: è la sua evoluzione naturale, fatta dallo stesso autore.

---

## 1. Le fonti trovate (e quanto valgono davvero)

Ho cercato e clonato i progetti pubblici su Deuteros/Millennium. Verdetto onesto:

| Fonte | Cos'è | Utilità per noi |
|---|---|---|
| **Project Eon** (`yeager/project-eon`) | Reverse-engineering *preservazionista* di **Millennium 2.2 E Deuteros** dai binari originali (DOS/Amiga/Atari). 69 doc tecnici. | ⚠️ **Fermo al livello boot/grafica/caricatori.** Dichiara esplicitamente: *"i manuali descrivono il comportamento, non stabiliscono timing o regole numeriche"* e *"le aree non decodificate restano esplicitamente non supportate, niente meccaniche indovinate"*. **NON ci dà i numeri esatti di Millennium** (tempi di build, capacità): non li ha ancora estratti. Conferma però che la fonte autorevole per le regole sono **i manuali**. |
| **Manuale di Deuteros** (`DeuterosX` wiki) | Il manuale ufficiale del gioco, trascritto. | ✅ **Fonte precisa e usabile.** Descrive esplicitamente team/artigiani, tech level, capacità magazzini, derrick, addestramento, pod, service bay, costruzione navi. È il payload vero. |
| Glossario Deuteros (`DeuterosX` wiki) | Vocabolario equipaggiamento. | ✅ Utile: dà alcuni numeri (es. Grapple recupera asteroidi fino a 250T) e la tassonomia completa di navi/pod/armi/fuel. Le pagine di dettaglio per-oggetto (capacità esatte, materiali) sono per lo più link vuoti. |
| **Deuteros Resurrected** (`DeuterosOrg/Deuteros-Resurrected`) | Remake C#/Godot, **licenza CC0** (pubblico dominio). | ✅✅ **La miniera d'oro.** Il codice (`CoreData.cs`) contiene il **dataset numerico implementato**: 30 oggetti con **ricetta esatta di materiali, massa, Tech Level, ordine di ricerca**, i **tassi di estrazione per derrick**, la rarità per survey e le catene carburante. Estratto in `DATI_DEUTEROS_RESURRECTED.md`. Riusabile liberamente. |
| `codeberg/reDeuteros`, `giak/deuteros-resurrected-web` | RE/remake in corso (C/asm, TS). | Da tenere d'occhio. |

**Conseguenza importante:** non esiste una tabella di numeri ufficiali di *Millennium* da copiare, **ma per *Deuteros* sì**: Deuteros Resurrected (CC0) fornisce ricette, masse, tech level e tassi di mining già implementati → vedi **`DATI_DEUTEROS_RESURRECTED.md`**. È la spina dorsale numerica per l'Atto 1 (produzione/ricerca/mining) e l'Atto 2. Gli oggetti **specifici di Millennium** (Terraformer, Fleet Carrier, Mk V, Grazer…) non ci sono: per quelli servono ancora i tuoi dati.

---

## 2. I dubbi di Millennium: cosa scioglie Deuteros

Scoperta chiave: la terminologia dei tuoi screenshot — **"Craft Roster", "Service Bay", crew** — **è di Deuteros**, non di Millennium 2.2. Il remake che riproduci **fonde già Millennium + Deuteros**. Quindi i valori del manuale Deuteros ci servono *direttamente*, e molti nostri dubbi si **sciolgono** passando da "quale numero nascosto aveva Millennium?" a "quale meccanica documentata di Deuteros adottiamo?".

| Dubbio aperto | Cosa dice Deuteros (esplicito nel manuale) | Decisione proposta |
|---|---|---|
| **Crew / Capacity** nella Service Bay (Tappa 6 flotta) | Si lavora con **team di personale** guidati da un leader con un **grado**. Dimensioni max team: **Ricerca 250**, **Produzione 200**, **Marinai 40** staff. Ogni **Service Bay ospita fino a 4 team**; ogni nave ha **4 stanze equipaggio** (Marinai = rosso, Artigiani = blu). | Riempire lo stub "Assign Crew/Capacity" con il modello a team di Marinai: 4 slot equipaggio per nave, team con leader+staff. |
| **Tempi di costruzione** (Punto A) | La velocità di produzione **non è un numero fisso per oggetto**: dipende dal **grado del leader** del team e dal **numero di staff** (più alto il grado/più staff = più veloce). I leader **vengono promossi con l'esperienza**. | Il "tempo di build" diventa una **meccanica** (grado team × staff × materiali), non un valore misterioso da indovinare. |
| **Grazer auto-scarico / trasporto** (Tappa 7) | Il trasporto base è **manuale via Pod** (Supply Pod trasporta materie prime; carico/scarico a mano). L'automazione esiste ma è un oggetto **da ricercare**: l'**ACC (Auto Cargo Computer)**. | Trasporto manuale confermato (coerente con la tua scelta "ibrido"). L'auto-scarico del Grazer diventa un'**automazione sbloccata dalla ricerca** (stile ACC), non un comportamento gratuito. |
| **Mining** (asteroidi/Grazer) | Max **8 derrick per stazione di risorse**; più rig = recupero più veloce. I **filoni si esauriscono** → parte un **survey** (durata variabile per rarità) durante il quale non si estrae. **AMA** per asteroidi grandi; **Grapple** recupera asteroidi piccoli **fino a 250T**. | Modello concreto per risorse e fascia asteroidi: rig, esaurimento filone, survey. |
| **Capacità magazzini** | Materie prime: max **50.000 T** per minerale. Equipaggiamento: max **15 pezzi** per tipo. | Numeri adottabili come cap. |
| **Fuel** | **MeH (Metanolo-Idrogeno)** prodotto **automaticamente** dove ci sono Metano + Idrogeno. (Più avanti: **HeD**, Elio-Deuterio, per le navi grandi.) | Modello carburante chiaro. |
| **Terraformer / Fleet Carrier / Mk V** (oggetti sospetti) | Specifici di **Millennium**, non coperti dal manuale Deuteros. | ⚠️ Restano da verificare coi tuoi dati di gioco: Deuteros **non** li risolve. |

> **Avvertenza di fedeltà.** I numeri qui (200/250/40, 8 derrick, 50.000T, 15, 250T…) sono valori **di Deuteros**, il seguito. Millennium 2.2 è più semplice. Per la *fedeltà pura a Millennium* sono indicativi, non autorevoli — ma **avendo scelto di evolvere verso Deuteros, diventano il nostro design di riferimento documentato**, il che è esattamente ciò che vogliamo.

---

## 3. Cosa abbiamo già ↔ meccaniche Deuteros

Buona notizia: le ultime sessioni hanno già costruito le **fondamenta** in direzione Deuteros.

| Già fatto nel nostro gioco | Corrisponde in Deuteros a |
|---|---|
| Flotta con **identità per nave**, nomi, Craft Roster | Lista navi / Stocktaker team roster |
| **Service Bay** con azioni (rinomina, demolisci, lancio) | Service Bays (bay shuttle / dock navi grandi) |
| **Lancio manuale** sonde con rotta/ETA | Set Course + ETA nel cockpit |
| **Trasporto manuale** minerali (Carrack) | Supply Pod + carico/scarico manuale |
| Stub **Assign Crew / Capacity** | Crew Selection (4 stanze equipaggio) |
| **38 corpi** + minerali + 6 forme di vita canoniche | Deposit Analysis + razze (incl. Metanoidi/Idroidi) |
| **SOLACORE terminale** (Log + Bollettino) | Master Computer + News Bulletins |

Manca lo strato **gestionale profondo** di Deuteros: personale/team, produzione guidata da team+tech-level, derrick, pod, fabbriche orbitali, e (atto 2) spazio profondo + Metanoidi.

---

## 4. Roadmap a tappe (bozza)

Principio: **ogni tappa lascia il gioco giocabile**, estende ciò che c'è, niente rework distruttivo. Prima di ogni tappa: verifica; dopo: test Playwright + commit.

**ATTO 1 — Approfondimento gestionale (su base Millennium fedele)**

1. **Personale & Team (Training).** Pool reclute finito; tre professioni (Ricerca/Produzione/Marinai); team con leader+grado+staff (max 250/200/40); promozioni per esperienza; perdite naturali (azzerate in cryo). → *riempie lo stub Crew/Capacity*.
2. **Produzione guidata da team.** Build-speed = grado leader × staff × materiali; tech level per oggetto con grado minimo del leader. → *scioglie il dubbio "tempi di build"*.
3. **Risorse & Derrick.** Max 8 rig/stazione; filoni che si esauriscono → survey; AMA/Grapple (≤250T) per asteroidi. → *modello mining per Grazer/fascia*.
4. **Navi da componenti & Pod.** Chassis + motore + fuel + pod (Supply/Tool/Cryo); carico/scarico manuale; ACC come automazione **ricercabile** (auto-cargo). → *formalizza trasporto; scioglie "auto-scarico Grazer"*.
5. **Ricerca come albero tech.** Team di ricerca; progetti con tech level; blueprint → produzione; ricerca di oggetti/tool trovati.

**ATTO 2 — Espansione (dopo l'atto 1, pezzo grosso)**

6. **Fabbriche Orbitali & Master Control.** Costruzione OF da 8 frame via shuttle+tool pod; multi-base; stazioni di superficie.
7. **Spazio profondo & Metanoidi.** Le razze (Idroidi vs Metanoidi), commercio/diplomazia/guerra, droni (DFCC), navi Star Class Galleon, Hyperlight. L'endgame vero di Deuteros.

---

## 5. Principio di fedeltà (aggiornato)

- I **contenuti** di Millennium (38 corpi, minerali, 6 forme di vita, conquista di Marte, obiettivo Terraformazione) **restano fedeli**: non si tolgono né semplificano senza ok. Vedi `feedback-fedelta-originale-100`.
- Le **meccaniche** evolvono verso Deuteros, **in aggiunta** (non in sostituzione) e documentate dal manuale Deuteros.
- Dove Deuteros e Millennium divergono su un numero, lo segnalo e **decidi tu**.

---

## Appendice — Glossario Deuteros rilevante

- **ACC** Auto Cargo Computer · **AOC** Auto Operations Computer (automazioni ricercabili)
- **Derrick** unità automatica di estrazione/raffinazione · **AMA** Asteroid Mining Attachment · **Grapple** recupero asteroidi ≤250T
- **Pod**: Supply (materie), Tool (equipaggiamento), Cryo (personale in stasi), CommsPod, Prison Pod
- **Chassis**: S (Shuttle), I (IOS), G (Star Class Galleon) · **Drive**: S/I/G/Star · **Fuel**: MeH, HeD
- **Drone** warcraft automatico · **DFCC** Drone Fleet Control Computer
- **Armi**: Blaser (EMP), Blaster (sonico), FuzLaser (fusione), PTL (torpedo), SDM (autodistruzione)
- **OF** Orbital Factory / OF Frame · **R Frame** sezione stazione di superficie · **Hyperlight** viaggio superluminale (endgame)
- **Razze**: Idroidi (ostili) vs Metanoidi (intelligenti, amanti della musica) — la guerra di sfondo di Deuteros

### Fonti
- Project Eon — reverse-engineering Millennium 2.2 + Deuteros: `github.com/yeager/project-eon` (docs/ tecnici; livello boot/grafica)
- Manuale Deuteros: `github.com/DeuterosX/DeuterosX/wiki/Deuteros:Manual` · Glossario: `…/Deuteros:Glossary`
- Istruzioni Millennium 2.2 (EN) citate da Project Eon come fonte di comportamento player-facing
- Altri remake/RE: `DeuterosOrg/Deuteros-Resurrected`, `codeberg.org/CyCl0ne/reDeuteros`
