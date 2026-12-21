"""Pagina HTML autonoma per ascoltare prima/dopo ogni suono (audio incorporato in base64)."""
import sys, subprocess, base64, os, html
ORIG, NEW, OUT = sys.argv[1:4]
ITEMS = [
 ('Musica', [('tubular-vectors.mod','Tema del titolo — «Lightless Dawn», Kevin MacLeod'),
             ('therapy.xm','Musica di gioco 1 — «Spacial Harvest», Kevin MacLeod'),
             ('stardust-memories.mod','Musica di gioco 2 — «Space Fighter Loop», Kevin MacLeod ★')]),
 ('Avvisi del computer di bordo', [('GoodNewsTone.wav','Buone notizie'),('BadNewsTone.wav','Cattive notizie'),
   ('HarshAlarm.WAV','Allarme rosso ★'),('MartianMessage.WAV','Trasmissione in arrivo'),('M3Event.wav','Evento grave'),
   ('disease.wav','Epidemia ★'),('Completed.wav','Completato'),('Independance.wav','Dichiarazione d\'indipendenza ★'),
   ('EarthReady.wav','Terra pronta per la ricolonizzazione'),('Traitors.wav','Traditori')]),
 ('Interfaccia', [('ButtonClick.WAV','Click'),('ButtonClick2.WAV','Interruttore'),('button.wav','Conferma'),
   ('bleep.wav','Bip'),('syntheti.wav','Bip breve'),('ayuigo.wav','Selezione'),('polish-xrikazen-78.wav','Tick'),
   ('ResPick.wav','Scelta risorsa'),('hour.wav','Avanzamento ora'),('closeWin-Mark_E_B-1125.wav','Chiusura pannello'),
   ('clickerx.wav','Click (mancava nella versione 1.21)')]),
 ('Combattimento e radio', [('Laser-Public_D-33.wav','Laser'),('ray_gun-Public_D-418.wav','Cannone a raggi ★'),
   ('PulseSho-Mark_E_B-1130.wav','Colpo a impulsi'),('Explosio-Public_D-201.wav','Esplosione ★'),
   ('battle2.wav','Battaglia (sentita dalla plancia) ★'),('Static_E-Davis_Br-1157.wav','Disturbo radio')]),
 ('Macchinari e ambienti', [('Generator.WAV','Generatore ★'),('Mining.wav','Miniera ★'),('factory.wav','Fabbrica ★'),
   ('habitat.WAV','Habitat'),('space.wav','Spazio')]),
]
def mp3(path, music):
    if not os.path.exists(path): return None
    cmd = ['ffmpeg','-v','error','-i',path] + (['-t','45','-af','afade=t=out:st=41:d=4'] if music else []) + \
          ['-ac','2' if music else '1','-ar','44100','-b:a','128k' if music else '96k','-f','mp3','-']
    return base64.b64encode(subprocess.run(cmd, capture_output=True).stdout).decode()
def find(d, name):
    for f in os.listdir(d):
        if f.lower() == name.lower(): return os.path.join(d, f)
    return os.path.join(d, name)
rows = []
for sec, items in ITEMS:
    rows.append(f'<h2>{html.escape(sec)}</h2>')
    for fn, label in items:
        music = sec == 'Musica'
        a, b = mp3(find(ORIG, fn), music), mp3(find(NEW, fn), music)
        au = lambda d: f'<audio controls preload="none" src="data:audio/mpeg;base64,{d}"></audio>' if d else '<span class="na">—</span>'
        rows.append(f'<div class="row"><div class="lab">{html.escape(label)}<small>{fn}</small></div>'
                    f'<div class="c">{au(a)}</div><div class="c">{au(b)}</div></div>')
page = f'''<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><title>Millennium — prima e dopo, audio</title>
<style>body{{background:#0b0c0e;color:#e8e4da;font:15px/1.45 Inter,system-ui,sans-serif;max-width:1050px;margin:0 auto;padding:28px}}
h1{{font-weight:300;letter-spacing:.12em}}h2{{font-weight:400;color:#d8a24a;border-bottom:1px solid #2a2d31;padding-bottom:6px;margin-top:34px}}
.row{{display:grid;grid-template-columns:1.2fr 1fr 1fr;gap:14px;align-items:center;padding:7px 0;border-bottom:1px solid #16181b}}
.head{{color:#8d9196;font-size:13px;text-transform:uppercase;letter-spacing:.1em}}small{{display:block;color:#6d7177;font-size:12px}}
audio{{width:100%;height:34px}}.na{{color:#555}}p{{color:#b9b5ab}}</style></head><body>
<h1>MILLENNIUM — AUDIO</h1><p>Ascolto a confronto: a sinistra l'originale del remake 2006, a destra la nuova versione.
Le righe con ★ sono state rifatte dopo il tuo ascolto. Per la musica sono i primi 45 secondi; nel gioco i brani girano in loop senza interruzioni.</p>
<div class="row head"><div></div><div>Originale</div><div>Nuovo</div></div>
{''.join(rows)}
<p style="margin-top:30px;font-size:13px">Musica: Kevin MacLeod (incompetech.com), licenza Creative Commons Attribution 4.0.
Effetti registrati: «50 CC0 Sci-Fi SFX» di rubberduck e «Chunky Explosion» di joth (OpenGameArt, CC0). Avvisi, interfaccia e ambienti sintetizzati per questo makeover.</p>
</body></html>'''
open(OUT, 'w').write(page); print(OUT, len(page)//1024, 'KB')
