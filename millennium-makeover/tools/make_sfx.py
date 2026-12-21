"""Nuovi effetti sonori per Millennium Remake.
Famiglia coerente "computer di bordo": campane FM pulite, pad caldi, riverbero da ambiente
metallico. Registrazioni CC0 (OpenGameArt: "50 CC0 Sci-Fi SFX" di rubberduck) per armi,
esplosioni e macchinari. Uscita: WAV 44.1 kHz 16 bit mono, stessi nomi dei file originali.
uso: make_sfx.py <cartella_cc0_scifi> <cartella_out>"""
import sys, subprocess, wave, numpy as np
from scipy import signal

SR = 44100
CC0, OUT = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(2200)


def t_(d): return np.arange(int(d*SR))/SR
def pad(x, d):
    n = int(d*SR); return np.pad(x, (0, max(0, n-len(x))))[:n]
def at(buf, x, t, g=1.0):
    i = int(t*SR); n = min(len(x), len(buf)-i)
    if n > 0: buf[i:i+n] += g*x[:n]
    return buf
def env_ad(d, a=0.005, k=6.0):
    t = t_(d); return np.minimum(t/a, 1)*np.exp(-k*t)
def lp(x, f, o=4): return signal.sosfilt(signal.butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=3): return signal.sosfilt(signal.butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def fade(x, fi=0.003, fo=0.02):
    x = x.copy(); a, b = int(fi*SR), int(fo*SR)
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)
    return x

# riverbero: sala metallica (riflessioni precoci + coda di rumore filtrato)
def reverb(x, rt=1.4, mix=0.25, bright=5000):
    n = int(rt*SR); t = np.arange(n)/SR
    ir = rng.standard_normal(n)*np.exp(-6.9*t/rt); ir = lp(ir, bright, 2)
    for d, g in ((0.011, .5), (0.019, .4), (0.027, .33), (0.041, .25)):
        ir[int(d*SR)] += g
    ir /= np.sqrt((ir**2).sum())
    wet = signal.fftconvolve(np.pad(x, (0, n)), ir)[:len(x)+n]
    dry = np.pad(x, (0, n))
    return (1-mix)*dry + mix*wet*3

def bell(f, d=1.2, idx=2.0, ratio=3.5, k=4.0):
    t = t_(d); e = env_ad(d, 0.002, k)
    mod = idx*np.exp(-k*1.6*t)*np.sin(2*np.pi*f*ratio*t)
    return e*(np.sin(2*np.pi*f*t + mod) + .18*np.sin(2*np.pi*2*f*t)*np.exp(-k*2*t))

def padchord(fs, d, att=.6, rel=1.0, cut=1800, det=0.004):
    t = t_(d); y = np.zeros_like(t)
    for f in fs:
        for dd in (-det, 0, det):
            ph = rng.uniform(0, 2*np.pi)
            y += signal.sawtooth(2*np.pi*f*(1+dd)*t + ph)
    y = lp(y, cut, 2)/(3*len(fs))
    e = np.minimum(t/att, 1)*np.minimum((d-t)/rel, 1).clip(0, 1)
    return y*e

def blip(f, d=.04, k=60): return np.sin(2*np.pi*f*t_(d))*env_ad(d, .001, k)
def noise(d): return rng.standard_normal(int(d*SR))

def static(d, level=1.0):
    n = bp(noise(d), 400, 3200)*.5
    flick = lp(np.abs(noise(d)), 12, 1); flick = .5+flick/flick.max()
    crack = np.zeros(int(d*SR))
    for i in rng.integers(0, len(crack), int(d*90)): crack[i] = rng.uniform(-1, 1)*3
    return (n*flick + hp(crack, 1500))*level

def chirps(d, rate=28):
    y = np.zeros(int(d*SR)); tt = 0
    while tt < d-.05:
        at(y, blip(rng.choice([1200, 1600, 1800, 2400, 2000]), .025, 90), tt, .5); tt += 1/rate*rng.uniform(.6, 1.4)
    return y

def klaxon(d, f1=640, f2=470, cyc=2):
    t = t_(d); seg = d/(2*cyc); f = np.where((t//seg) % 2 == 0, f1, f2)
    ph = 2*np.pi*np.cumsum(f)/SR
    y = sum(np.sin(k*ph)/k for k in range(1, 12, 2))
    y = lp(y, 2600, 2)*(.85+.15*np.sin(2*np.pi*9*t))
    edge = np.abs(np.sin(np.pi*t/seg))**.15
    return y*edge*fade(np.ones_like(t), .01, .15)

def boom(d=3.0, f0=48):
    t = t_(d); e = np.exp(-2.2*t)*np.minimum(t/.01, 1)
    return (np.sin(2*np.pi*f0*t*(1-.25*t/d)) + .6*lp(noise(d), 200, 2))*e

def load(name, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{CC0}/{name}', '-ac', '1', '-ar', str(sr),
                          '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(float)/32768

def loopify(x, d, xf=0.25):
    """allunga con dissolvenze incrociate fino a d secondi, poi incrocia la coda con
    l'inizio: loop senza scatti"""
    n, m = int(d*SR), int(xf*SR)
    x = x[int(.02*SR):len(x)-int(.05*SR)]
    w = np.linspace(0, 1, m)
    y = x.copy()
    while len(y) < n+m:
        y = np.concatenate([y[:-m], y[-m:]*(1-w) + x[:m]*w, x[m:]])
    a = y[:n].copy()
    a[:m] = a[:m]*w + y[n:n+m]*(1-w)
    return a

def save(name, x, peak=0.89, rms=None):
    x = x - np.mean(x)
    if rms: x = x*(rms/np.sqrt(np.mean(x**2)))
    m = np.abs(x).max()
    if m > peak: x = x*peak/m
    if rms is None: x = x*peak/max(np.abs(x).max(), 1e-9)
    w = wave.open(f'{OUT}/{name}', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1)*32767).astype('<i2').tobytes()); w.close()
    print(f'{name:30s} {len(x)/SR:5.2f}s')

UI = 0.55   # i click dell'interfaccia restano discreti

# ---------------- avvisi del computer di bordo ----------------
y = np.zeros(int(1.2*SR))
for i, f in enumerate((659.3, 880, 1318.5)): at(y, bell(f, 1.0, 1.6, 3.0, 5), .085*i, .8)
save('GoodNewsTone.wav', reverb(y, 1.1, .22)[:int(1.4*SR)])

y = np.zeros(int(1.0*SR))
at(y, bell(440, .9, 1.2, 2.0, 5), 0, .8); at(y, bell(349.2, .9, 1.2, 2.0, 4), .16, .9)
save('BadNewsTone.wav', reverb(lp(y, 3000), 1.0, .2)[:int(1.2*SR)])

save('HarshAlarm.WAV', reverb(klaxon(1.92), 1.2, .3)[:int(2.2*SR)])

y = np.zeros(int(3.4*SR))
at(y, static(1.0)*np.linspace(0, 1, int(1.0*SR))**.5, 0, .35)
at(y, static(.6)*np.linspace(1, 0, int(.6*SR)), 1.0, .35)
at(y, bp(chirps(1.3), 600, 4000), .45, .9)
at(y, bell(784, 1.4, 1.0, 2.0, 3.5), 1.75, .7); at(y, bell(1046.5, 1.4, 1.0, 2.0, 3.5), 1.95, .6)
save('MartianMessage.WAV', reverb(y, 1.3, .2)[:int(3.6*SR)])

y = np.zeros(int(7.1*SR))
at(y, padchord([55, 82.4, 116.5], 6.8, 2.5, 2.5, 700), 0, 1.2)
for i, f in enumerate((523.3, 554.4, 739.99)): at(y, bell(f, 3.0, 2.5, 1.41, 1.2), 1.8+.25*i, .35)
at(y, boom(3.5, 42), 3.4, .9)
save('M3Event.wav', reverb(y, 2.2, .3)[:int(7.6*SR)])

y = np.zeros(int(1.9*SR)); t = t_(1.9)
at(y, np.sin(2*np.pi*55*t)*.5*(.6+.4*np.sin(2*np.pi*3*t)), 0)
for i in range(3): at(y, bell(330, .35, 3.0, 1.5, 9), .1+.42*i, .6)
save('disease.wav', reverb(fade(y, .01, .3), 1.0, .22)[:int(2.1*SR)])

y = np.zeros(int(3.0*SR))
for i, f in enumerate((523.3, 659.3, 784, 1046.5)): at(y, bell(f, 2.0, 1.4, 3.0, 2.8), .11*i, .7)
at(y, padchord([261.6, 329.6, 392], 2.6, .3, 1.5, 2200), .3, .5)
save('Completed.wav', reverb(y, 1.6, .25)[:int(3.4*SR)])

y = np.zeros(int(6.6*SR))
at(y, padchord([73.4, 110, 146.8, 174.6], 3.4, 1.0, 1.0, 900), 0, 1.0)      # re minore
at(y, padchord([58.3, 116.5, 146.8, 174.6], 3.6, 1.0, 1.6, 1100), 3.0, 1.0)  # si bemolle
at(y, boom(2.5, 55), 0, .7); at(y, boom(2.5, 46), 3.0, .8)
at(y, bell(587.3, 2.5, 1.2, 2.0, 1.8), 3.2, .35)
save('Independance.wav', reverb(y, 2.4, .3)[:int(7.2*SR)])

y = np.zeros(int(2.7*SR))
at(y, padchord([130.8, 196, 261.6, 329.6, 392], 2.6, .9, 1.0, 2400), 0, 1.1)
at(y, bell(1046.5, 1.8, 1.2, 2.0, 2.5), .7, .5); at(y, bell(1568, 1.6, 1.0, 2.0, 2.8), .9, .35)
save('EarthReady.wav', reverb(y, 1.8, .28)[:int(3.2*SR)])

y = np.zeros(int(4.3*SR)); t = t_(4.3)
at(y, np.sin(2*np.pi*49*t)*(.5+.5*(np.sin(2*np.pi*2*t) > 0))*.6, 0)
for i in range(4):
    at(y, bell(466.2, .7, 3.0, 1.41, 5), .2+.9*i, .5); at(y, bell(659.3, .7, 3.0, 1.41, 5), .2+.9*i, .4)
at(y, static(4.3, .08), 0)
save('Traitors.wav', reverb(fade(y, .02, .5), 1.4, .25)[:int(4.6*SR)])

# ---------------- interfaccia ----------------
def click(f=2200, d=.06):
    return hp(noise(d)*env_ad(d, .0005, 140), 1500)*.6 + blip(f, d, 110)*.7
save('hour.wav', click(3000, .05), UI*.7)
save('ButtonClick.WAV', click(1900, .08), UI)
y = np.zeros(int(.4*SR)); at(y, click(1500, .06), 0); at(y, blip(1250, .12, 30)*.6, .045)
save('ButtonClick2.WAV', reverb(y, .4, .15)[:int(.45*SR)], UI)
y = np.zeros(int(.7*SR)); at(y, bell(1318.5, .5, 1.0, 2.0, 10), 0, .7); at(y, bell(1760, .5, 1.0, 2.0, 10), .06, .6)
save('button.wav', reverb(y, .6, .18)[:int(.75*SR)], UI)
save('bleep.wav', reverb(blip(1568, .18, 22), .4, .15)[:int(.25*SR)], UI)
save('syntheti.wav', blip(2093, .12, 35)+.5*pad(blip(3136, .08, 50), .12), UI*.9)
save('clickerx.wav', click(2600, .05), UI*.8)            # citato dall'exe 1.21 ma assente
save('ayuigo.wav', reverb(np.concatenate([blip(1760, .05, 70), blip(2349, .08, 50)]), .4, .15)[:int(.3*SR)], UI)
save('polish-xrikazen-78.wav', click(2400, .1), UI*.8)
y = np.zeros(int(.7*SR)); at(y, bell(987.8, .5, 1.8, 3.0, 9), 0, .6); at(y, blip(1975, .06, 60), .03, .4)
save('ResPick.wav', reverb(y, .5, .18)[:int(.75*SR)], UI)
# chiusura pannello: soffio filtrato in discesa + tonfo pneumatico
d = .56; t = t_(d); sw = np.zeros_like(t)
for i in range(len(t)//512):
    seg = noise(512/SR); f = 3500*(1-i/(len(t)//512))+300
    sw[i*512:(i+1)*512] = bp(seg, f*.7, min(f*1.3, 20000), 2)
y = sw*np.exp(-4*t)*.6; at(y, boom(.3, 70)*.8, .05)
save('closeWin-Mark_E_B-1125.wav', reverb(y, .6, .2)[:int(.6*SR)], .8)

# ---------------- armi, battaglia, radio ----------------
save('Laser-Public_D-33.wav', reverb(load('retro_laser_01.ogg'), .9, .2))
save('ray_gun-Public_D-418.wav', reverb(load('shoot_01.ogg'), .7, .18))
save('PulseSho-Mark_E_B-1130.wav', reverb(load('teleport_01.ogg'), .7, .18))
ex = load('explosion_01.ogg'); ex = ex + .8*lp(ex, 180, 2)
save('Explosio-Public_D-201.wav', reverb(ex, 1.6, .25))
save('Static_E-Davis_Br-1157.wav', fade(static(2.61), .05, .2), .6)
# battaglia lontana, sentita da dentro la plancia (passa-basso, rimbombi)
y = np.zeros(int(6.0*SR))
lz, sh = load('retro_laser_02.ogg'), load('shoot_02.ogg')
for k in range(14): at(y, lp(lz if k % 3 else sh, 2500), rng.uniform(0, 5.4), rng.uniform(.25, .5))
for k in range(5): at(y, lp(ex, 900), rng.uniform(0, 4.5), rng.uniform(.4, .8))
at(y, lp(load('rocket_01.ogg'), 600), .3, .6)
save('battle2.wav', reverb(fade(y, .05, .4), 1.8, .3)[:int(6.0*SR)])

# ---------------- macchinari e ambienti (loop senza scatti) ----------------
save('Generator.WAV', loopify(lp(load('loop_machine_02.ogg'), 5000), 3.0), .8)
save('Mining.wav', loopify(lp(load('loop_machine_01.ogg'), 4500), 5.9), .8)
save('factory.wav', loopify(lp(load('loop_machine_03.ogg'), 3500), 4.6), .75)
save('habitat.WAV', loopify(load('loop_ambient_01.ogg'), 5.5, .4), .7)
# spazio: ronzio profondo della stazione + eco di sonar
d = 4.6; t = t_(d)
hum = (np.sin(2*np.pi*55*t) + .5*np.sin(2*np.pi*110.4*t) + .25*np.sin(2*np.pi*165.2*t))*.3
air = lp(noise(d), 400, 2)*.25
y = hum+air
for k in range(5): at(y, bell(1174.7, .9, .6, 1.0, 6)*.25, .4+.92*k)
save('space.wav', loopify(reverb(y, 1.2, .3), 4.6, .3), .7)


# =====================================================================================
# Seconda revisione, dopo l'ascolto del committente: questi suoni sostituiscono i precedenti.
# =====================================================================================

def tvlp(x, f0, f1, tau, o=2, blk=256):
    """passa-basso con frequenza di taglio che scende nel tempo: f(t) = f1 + (f0-f1)*exp(-t/tau)"""
    y = np.zeros_like(x); zi = None
    for i in range(0, len(x), blk):
        fc = f1 + (f0-f1)*np.exp(-(i/SR)/tau)
        sos = signal.butter(o, min(fc, SR/2*0.95), 'low', fs=SR, output='sos')
        if zi is None: zi = np.zeros((sos.shape[0], 2))
        y[i:i+blk], zi = signal.sosfilt(sos, x[i:i+blk], zi=zi)
    return y

def brown(d):
    b = np.cumsum(noise(d)); b = hp(b, 20); return b/np.abs(b).max()

def loop_wrap(x, d):
    """loop di d secondi: la coda oltre d (riverbero, decadimenti) rientra all'inizio"""
    n = int(d*SR); y = x[:n].copy(); tail = x[n:]
    while len(tail):
        k = min(len(tail), n); y[:k] += tail[:k]; tail = tail[k:]
    return y

def explosion(d=3.0, big=1.0):
    t = t_(d)
    crack = hp(noise(.04)*np.exp(-t_(.04)/.008), 900)*1.2
    boom = np.sin(2*np.pi*np.cumsum(30+70*np.exp(-t/.08))/SR)*np.exp(-t/.55)*1.1
    body = tvlp(brown(d)+.35*noise(d), 4000, 140, .22)*np.minimum(t/.004, 1)*np.exp(-t/(.8*big))*1.6
    debris = np.zeros_like(t)
    for _ in range(int(40*big)):
        tt = rng.uniform(.08, 1.6); i = int(tt*SR); k = int(.01*SR)
        if i+k < len(t): debris[i:i+k] += rng.uniform(-1, 1)*np.exp(-np.arange(k)/(k/4))*np.exp(-tt/.6)
    y = boom + body + .5*bp(debris, 1800, 6000)
    y[:len(crack)] += crack
    return np.tanh(1.4*y)

save('Explosio-Public_D-201.wav', reverb(explosion(3.0), 1.8, .22))

# cannone a raggi: fascio di energia, sibilo in discesa con ronzio e coda metallica
d = .55; t = t_(d)
f = 220 + 1600*np.exp(-t/.09)
ph = 2*np.pi*np.cumsum(f)/SR
y = np.sin(ph + 2.5*np.exp(-t/.15)*np.sin(.5*ph)) * np.exp(-t/.16)
y += .35*np.sign(np.sin(ph*.5))*np.exp(-t/.08)*.5          # ronzio
y += .25*bp(noise(d), 2000, 8000)*np.exp(-t/.03)
save('ray_gun-Public_D-418.wav', reverb(lp(y, 9000), .8, .2)[:int(.9*SR)])

# allarme rosso: "whoop" d'allarme di bordo, tono aspro in salita, due volte
y = np.zeros(int(1.95*SR))
for k in range(2):
    d = .85; t = t_(d); f = 330 + 700*(t/d)**.75
    ph = 2*np.pi*np.cumsum(f)/SR
    w = sum(np.sin(h*ph)/h for h in (1, 3, 5, 7, 9, 11))
    w = np.tanh(2*w)*fade(np.ones_like(t), .012, .03)
    at(y, w, .02+k*.97)
save('HarshAlarm.WAV', reverb(lp(y, 3800), 1.3, .28)[:int(2.3*SR)])

# epidemia: bordone dissonante, toni che si sfregano scendendo, battito cardiaco
d = 2.6; t = t_(d); y = np.zeros_like(t)
dr = lp(signal.sawtooth(2*np.pi*55*t) + signal.sawtooth(2*np.pi*58.3*t), 380, 2)*(.6+.4*np.sin(2*np.pi*4.3*t))
at(y, dr*np.minimum(t/.3, 1)*np.minimum((d-t)/.5, 1).clip(0, 1)*.5, 0)
for k, t0 in enumerate((.15, 1.15)):
    dd = .95; tt = t_(dd); g = np.exp(-tt/.5)*np.minimum(tt/.01, 1)
    for f0 in (880, 932.3):
        f = f0*2**(-tt/dd)
        at(y, np.sin(2*np.pi*np.cumsum(f)/SR)*g*.35, t0)
def thump(): tt = t_(.25); return np.sin(2*np.pi*np.cumsum(70-30*tt/.25)/SR)*np.exp(-tt/.06)
for t0 in (.6, .82, 1.65, 1.87): at(y, thump(), t0, .9)
save('disease.wav', reverb(y, 1.4, .25)[:int(2.9*SR)])

# indipendenza: momento drammatico. Rullo di timpani in crescendo, accordo minore dissonante,
# finale sospeso che non risolve
y = np.zeros(int(6.6*SR))
def timp(f=65, d=1.2):
    tt = t_(d); return (np.sin(2*np.pi*f*tt) + .5*np.sin(2*np.pi*f*1.5*tt))*np.exp(-tt/.45) + .3*lp(noise(d), 300)*np.exp(-tt/.05)
tt0 = 0.0; step = .16
while tt0 < 2.1:
    at(y, timp(), tt0, .15 + .55*(tt0/2.1)**2); step = max(.045, step*.93); tt0 += step
at(y, timp(55, 2.5), 2.15, 1.3); at(y, boom(3.0, 40), 2.15, 1.0)
stab = padchord([73.4, 110, 146.8, 155.6, 174.6], 3.0, .03, 2.0, 1400, .006)     # re minore con mi bemolle: dissonante
at(y, stab, 2.15, 1.5)
susp = padchord([73.4, 103.8, 146.8, 207.7], 2.6, .8, 1.4, 900)                  # re-la bemolle: tritono sospeso
at(y, susp, 3.9, 1.1)
tt = t_(3.6); trem = (signal.sawtooth(2*np.pi*587.3*tt)+signal.sawtooth(2*np.pi*622.3*tt))*(.5+.5*np.sin(2*np.pi*11*tt))
at(y, lp(trem, 2500, 2)*np.minimum(tt/1.2, 1)*np.minimum((3.6-tt)/1.0, 1).clip(0, 1)*.12, 2.9)
save('Independance.wav', reverb(np.tanh(y*1.1), 2.6, .3)[:int(7.4*SR)])

# battaglia: loop di 6 s di musica ritmata (120 BPM, re minore) con esplosioni lontane
D = 6.0; y = np.zeros(int((D+3)*SR)); s16 = .125
bassline = [0, 0, 12, 0, 0, 0, 3, 0, -2, -2, 10, -2, 0, 0, 5, 7]
for i in range(48):
    n = bassline[i % 16] if i < 32 else [5, 5, 17, 5, 3, 3, 15, 3, 0, 0, 12, 0, -2, 0, 1, 2][i % 16]
    f = 73.42*2**(n/12); dd = .12; tt = t_(dd)
    note = tvlp(signal.sawtooth(2*np.pi*f*tt) + .5*signal.sawtooth(2*np.pi*f*1.005*tt), 1600, 250, .04)*fade(np.ones_like(tt), .002, .02)
    at(y, note, i*s16, .55 if i % 4 else .75)
def tom(f0=120):
    tt = t_(.35); return np.sin(2*np.pi*np.cumsum(f0*(.5+.5*np.exp(-tt/.05)))/SR)*np.exp(-tt/.12) + .2*lp(noise(.35), 900)*np.exp(-tt/.03)
def snare():
    tt = t_(.2); return bp(noise(.2), 1200, 6000)*np.exp(-tt/.05) + .4*np.sin(2*np.pi*190*tt)*np.exp(-tt/.04)
def hat(): tt = t_(.04); return hp(noise(.04), 7000)*np.exp(-tt/.01)
for b in range(12):
    at(y, tom(110), b*.5, .9 if b % 2 == 0 else .0)
    if b % 2 == 1: at(y, snare(), b*.5, .55)
    if b % 4 == 3: at(y, tom(150), b*.5+.375, .6)
for i in range(48): at(y, hat(), i*s16, .12 if i % 2 else .2)
tt = t_(D); stringz = lp(signal.sawtooth(2*np.pi*293.7*tt)+signal.sawtooth(2*np.pi*311.1*tt), 1800)*(.5+.5*np.sin(2*np.pi*8*tt))
at(y, stringz*.06, 0)
EXREC = None
try:
    EXREC = load('chunky_explosion_joth_cc0.mp3')[:int(2.8*SR)]
except Exception: pass
for t0, g in ((1.3, .55), (4.15, .45)):
    at(y, lp(fade(EXREC, .002, .5) if EXREC is not None and len(EXREC) else explosion(2.8, .8), 900), t0, g*1.3)
y = reverb(y, 1.2, .18)
save('battle2.wav', fade(loop_wrap(np.tanh(y*1.2), D), 0, 0), .7)

# fabbrica: presse metalliche, sbuffi pneumatici, nastro trasportatore (loop di 4.6 s)
D = 4.6; y = np.zeros(int((D+2)*SR)); t = t_(D+2)
def clank():
    tt = t_(1.2); c = sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt/dd) for f, a, dd in
                          ((182, .8, .35), (431, .6, .25), (719, .45, .18), (1130, .35, .12), (1870, .25, .08)))
    c += lp(noise(1.2), 2500)*np.exp(-tt/.015)*.8 + np.sin(2*np.pi*55*tt)*np.exp(-tt/.08)*.9
    return c
def hiss(): tt = t_(.5); return bp(noise(.5), 2000, 9000)*np.minimum(tt/.03, 1)*np.exp(-tt/.15)
for t0 in (0.1, 2.4): at(y, clank(), t0, .8); at(y, hiss(), t0+.45, .13)
hum = (np.sin(2*np.pi*50*t) + .4*np.sin(2*np.pi*100*t) + .2*np.sin(2*np.pi*150*t))*.18
at(y, hum, 0)
for i in range(int(D*8)): at(y, bp(noise(.02), 600, 2500)*np.exp(-t_(.02)/.004), i/8, .12)   # rulli del nastro
tt = t_(1.4); f = 300+500*np.sin(np.pi*tt/1.4)
at(y, np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*tt/1.4)*.08, 1.0)                        # servomotore
at(y, np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*tt/1.4)*.08, 3.3)
save('factory.wav', loop_wrap(reverb(y, 1.1, .25), D), .8)

# generatore e miniera: scambiati
save('Generator.WAV', loopify(lp(load('loop_machine_01.ogg'), 4500), 3.0), .8)
save('Mining.wav', loopify(lp(load('loop_machine_02.ogg'), 5000), 5.9), .8)

# Terza revisione dell'esplosione: "più petardo che boato". Il corpo va spostato tra 80 e 300 Hz
# (dove casse e cuffie lo riproducono), niente schiocco né detriti acuti, mezzo secondo di
# massa piena e poi un rombo che si spegne lento, come l'originale.
def heavy_explosion(d=2.6):
    t = t_(d)
    env = np.minimum(t/.012, 1)*np.where(t < .35, 1.0, np.exp(-(t-.35)/.55))
    flutter = 1 + .35*lp(noise(d), 9, 1)/np.std(lp(noise(d), 9, 1))*.3        # rombo irregolare
    body = tvlp(brown(d), 900, 160, .35, o=3)
    body = hp(body, 75, 4)
    body = body/np.abs(body).max()*env*flutter
    thud = np.sin(2*np.pi*np.cumsum(72+110*np.exp(-t/.15))/SR)*np.exp(-t/.6)*np.minimum(t/.006, 1)
    mid = bp(brown(d), 110, 300, 3)*env*1.4                              # "spinta" percepibile
    y = 1.0*body + .6*thud + mid
    return hp(lp(np.tanh(1.8*y), 1300, 4), 55, 2)                                            # saturazione: peso, armoniche gravi
save('Explosio-Public_D-201.wav', reverb(heavy_explosion(), 1.6, .2, bright=1500))

# Quarta revisione: l'esplosione sintetica suonava "come un colpo". Ora è una registrazione vera:
# "Chunky Explosion" di joth (OpenGameArt, CC0), tagliata a 3.2 s, medi attenuati verso il
# colore grave dell'originale.
x = load('chunky_explosion_joth_cc0.mp3')[:int(3.2*SR)]
x = .55*x + .45*lp(x, 650, 2) + .25*lp(x, 140, 2)
save('Explosio-Public_D-201.wav', fade(x, .002, .6))
