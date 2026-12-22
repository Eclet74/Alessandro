# Millennium Beyond — Inventario delle schermate (UI map)

Pianificazione dell'interfaccia per la versione **browser stand-alone**.

## Vincoli tecnici

- **Stand-alone nel browser**: tutto client-side (HTML/CSS/JS + canvas/WebGL per la battaglia),
  nessun server; gira aprendo un file o da hosting statico.
- **Form factor fisso 16:9**, minimamente responsivo: si disegna a una risoluzione di
  riferimento (**1920×1080**) e si scala l'intero "palco" per riempire la finestra mantenendo
  il rapporto, con bande nere (letterbox) se serve. Il layout interno resta fisso; cambia solo
  la scala. (CSS: contenitore `aspect-ratio: 16/9`, `max-*` + centratura, oppure scala via
  `transform: scale()` calcolata da `min(vw/16, vh/9)`.)
- **Grafica fotorealistica ma statica**: ogni schermata è un **render di sfondo ad alta
  risoluzione** (nello spirito delle "schermate statiche" dell'originale) con sopra un livello di
  UI interattiva (pulsanti, letture, liste) in HTML/CSS. L'unica schermata realmente dinamica è
  la battaglia 3D.
- **Riuso**: le colonie riusano il template della base; i sei settori condividono una stessa
  cornice "console" → meno render unici del numero di schermate.

---

## Le schermate

### A. Frontend / meta — 6
1. **Titolo + menu principale** (logo, Nuova partita / Continua / Opzioni / Crediti)
2. **Intro cinematografica** — già fatta (`intro.html`)
3. **Opzioni** (audio, difficoltà, lingua)
4. **Vittoria**
5. **Sconfitta**
6. **Crediti**

### B. Hub — 1
7. **Vista Base Lunare** — la schermata centrale: spaccato della base con i **moduli cliccabili**
   che aprono i sei settori. È il fulcro da cui si dirama tutto.

### C. Settori della base — 6
8. **Energia** — ricerca/costruzione/installazione dei generatori (SolaGen Mark I–X)
9. **Risorse / Polo minerario** — scorte minerali, attivazione delle miniere
10. **Produzione** — cantiere: costruzione di navi e tecnologia, coda di produzione
11. **Ricerca** — progetti scientifici / albero tecnologico
12. **Supporto vitale** — popolazione, stato dei coloni, moduli abitativi
13. **Difesa** — sistemi automatici e lancio di navi da difesa

### D. Spazio / esplorazione — 3
14. **Mappa del sistema solare** — navigazione, selezione obiettivi, lancio delle sonde
    (data-driven: usa i dati dei corpi già in `docs/`)
15. **Rapporto geologico** — i dati che la sonda riporta su un corpo celeste
16. **Rampa di lancio / Flotta** — navi disponibili e invio verso una destinazione

### E. Colonie — 1
17. **Vista colonia** — template riusabile per ogni colonia (gestione semplificata: niente
    produzione propria, dipende dai rifornimenti dalla Luna)

### F. Combattimento — 1
18. **Battaglia 3D** — mira e fuoco sulle navi nemiche (flat/− o shading moderno); **unica
    schermata dinamica**, in canvas/WebGL

### Elementi diffusi (overlay, non schermate a sé)
- **HUD / barra di stato** sempre presente: data/tempo di gioco, energia, allarmi, pulsanti di
  avanzamento del tempo.
- **Modali**: bollettini/eventi (news marziane, epidemia, esplosione MkIII…), conferme,
  tooltip/aiuti.

---

## Conteggio

- **~18 schermate distinte** in totale.
- Ma i **render fotorealistici unici** sono meno, grazie al riuso:
  - 1 base lunare (hub) · 1 cornice "console" condivisa dai 6 settori (+ contenuti) · 1 mappa
    spaziale (+ sprite dei pianeti, già fatti) · 1 rapporto geologico · 1 rampa/flotta ·
    1 colonia (ritinta per atmosfera) · frontend (logo, sfondo menu, art vittoria/sconfitta) ·
    la battaglia è real-time, non un render.
  - In pratica **~8–10 render di sfondo** + overlay UI.

## MVP giocabile (prima tranche consigliata)

Per avere subito un ciclo di gioco provabile bastano **~8 schermate**:
**Base Lunare (hub)** → Energia → Risorse → Produzione → Ricerca → Supporto vitale →
Mappa del sistema → Rapporto geologico. (Difesa, Colonia e Battaglia nella seconda tranche.)

## Ordine di produzione proposto

1. **Cornice/HUD + sistema di scala 16:9** (lo scheletro riusato da tutte le schermate).
2. **Base Lunare (hub)** — da qui si naviga tutto.
3. Un **settore campione** (Energia) come modello dei pannelli, poi gli altri cinque.
4. **Mappa del sistema** + **Rapporto geologico**.
5. Colonia, Difesa, Battaglia.
6. Frontend (menu, vittoria/sconfitta) e aggancio dell'intro.
