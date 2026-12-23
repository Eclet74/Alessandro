# Station AI Avatar — pacchetto SVG

Contenuto:
- `station_ai_avatar_v2.svg` — avatar vettoriale con espressioni e modalità animate.
- `snippets/avatar-control.js` — funzioni JavaScript per cambiare espressione e modalità.
- `snippets/avatar-control.css` — classi e animazioni già incluse nell'SVG, riportate qui come riferimento.
- `demo.html` — pagina di prova autonoma.

## Uso rapido

Aprire `demo.html` in un browser moderno. Per integrare l'avatar nel gioco, caricare l'SVG inline nel DOM oppure usare un elemento `<object>` / `<iframe>`.
Se lo si carica con `<img>`, lo script della pagina ospitante non potrà modificare i gruppi interni dell'SVG.

## Classi espressioni

- `expr-neutral`
- `expr-attentive`
- `expr-positive`
- `expr-confused`
- `expr-concerned`
- `expr-serious`
- `expr-alarm`
- `expr-satisfied`

## Classi modalità

- `mode-standby`
- `mode-listening`
- `mode-speaking`

Le classi di espressione e modalità si combinano: per esempio `expr-attentive mode-listening`.

## Nota tecnica

Le animazioni sono CSS contenute nell'SVG. Per un controllo affidabile dall'esterno, incorporare il contenuto SVG inline oppure caricarlo come documento SVG tramite `<object>` e accedere al suo `contentDocument` dopo il caricamento.
