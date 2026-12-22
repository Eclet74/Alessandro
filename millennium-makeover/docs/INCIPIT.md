# Millennium Beyond — Incipit narrativo

> Testo introduttivo per l'avvio del gioco: fissa l'ambientazione e consegna al
> giocatore il ruolo di Comandante della Base Lunare. Fonte della lore:
> `originale/` e l'articolo caricato (anno 2200, cataclisma terrestre, avamposto
> lunare, missione di terraformazione). Prosa originale, non tratta dall'articolo.

---

## Versione estesa (schermata introduttiva)

**2200 d.C.**

Non lo vedemmo arrivare in tempo.

L'asteroide colpì la Terra e non si limitò a bruciare le città: ferì il pianeta
nel profondo. Sotto la crosta qualcosa si ruppe per sempre. I vulcani tornarono
a parlare tutti insieme, dopo milioni di anni di silenzio, e l'aria si riempì di
un respiro velenoso. In pochi mesi il cielo si chiuse come un coperchio. La
stessa serra che un tempo scaldava la vita ora la soffocava.

Delle miliardi di voci che affollavano la Terra, non ne resta nessuna.

Nessuna, tranne le nostre.

Lassù, su una piccola base scientifica aggrappata alla polvere della Luna, poche
decine di coloni hanno visto spegnersi il mondo da cui venivano. Quella base non
era nata per sopravvivere a una fine: era nata per cercare nuovi inizi. Doveva
trovare mondi lontani da plasmare a immagine della Terra, con la lenta arte della
**terraformazione**.

Il destino ha un suo modo amaro di chiudere i cerchi.

Perché ora quell'arte non servirà a colonizzare un pianeta straniero. Servirà a
riportare in vita il nostro.

Comandante, la base che vi è stata affidata è fragile. L'energia non basta
nemmeno ad avviare le miniere; i minerali più preziosi non si trovano nella
roccia lunare, ma più lontano, tra i mondi freddi del sistema solare esterno. Ci
sarà da studiare, da costruire, da esplorare. E non saremo soli: i Marziani
osservano, e rivendicano per sé ciò che resta della Terra.

La strada da casa a casa passa per Marte, per gli anelli di Saturno, per le lune
gelate di Urano e Nettuno. È lunga anni. Ma al suo termine c'è un cielo che
torna azzurro.

Tutto comincia da qui, da questa base, da questo istante.

**Benvenuto al comando.**

---

## Versione breve (schermata del titolo)

> 2200 d.C. La Terra è morta sotto un cielo di veleno.
> Dei suoi miliardi di figli restano poche decine, su una base lunare nata per
> dare vita ad altri mondi.
> Ora quell'arte avrà un solo scopo: riportare la vita a casa.
>
> **Il destino dell'umanità è nelle tue mani.**

---

## Intro cinematografica — title card in dissolvenza

Approccio scelto: frasi brevi che compaiono e svaniscono una alla volta su fondo
nero, con bagliore d'orizzonte (il pianeta spento) e micro-zoom. Sobrio, "cold
open" da film. Anteprima animata e autonoma in [`intro.html`](intro.html).

_(Alternativa scartata: title crawl in prospettiva stile Star Wars, in
[`crawl.html`](crawl.html) — troppo scontato.)_

Testo delle schermate:

> **2200 d.C.**
>
> **MILLENNIUM BEYOND**
>
> Un asteroide ha ferito la Terra nel profondo. I vulcani si sono risvegliati
> tutti insieme e un respiro velenoso ha chiuso il cielo. Della civiltà umana non
> resta più nulla sulla superficie del pianeta.
>
> Gli unici sopravvissuti sono i coloni di un piccolo avamposto scientifico sulla
> Luna, costruito per cercare nuovi mondi da plasmare a immagine della Terra.
>
> Ora quell'arte — la terraformazione — avrà un solo scopo: riportare la vita sul
> pianeta che fu la nostra culla. Ma la base è fragile, le risorse scarse, e i
> Marziani già rivendicano ciò che resta della Terra…
>
> *Il destino dell'umanità è nelle tue mani.*

---

## Note per l'implementazione

- La versione estesa può scorrere su fondo nero con l'immagine della Luna/Terra, a
  blocchi, con dissolvenze (coerente con lo stile a schermate statiche dell'originale).
- L'ultima riga ("Benvenuto al comando") introduce la schermata della Base Lunare.
- La versione breve va bene come sottotitolo del menu principale o come caption del
  logo.
- Tono: sobrio, epico ma non enfatico; la posta in gioco basta da sola.

---

## Note aperte (da rivedere)

- **Meta narrativa da decidere**: la Terra come traguardo (terraformarla e tornarci, come
  nell'originale) *oppure* trovare/colonizzare un nuovo mondo. La lore dell'intro va riallineata
  di conseguenza: oggi il testo dice ancora «riportare la vita sul pianeta che fu la nostra culla».
- **«Arte della terraformazione»**: la terraformazione non è un'arte — trovare una definizione
  migliore (p. es. «processo», «tecnica», «scienza del rimodellare i mondi»). Compare nella versione
  estesa e nel paragrafo dell'intro animata.
- Font e grafica più elaborati (logo, titoli) da definire in un secondo momento.
