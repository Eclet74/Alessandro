"""Incapsula un brano audio moderno in un modulo XM (FastTracker 2), perché il gioco carica la
musica con i nomi .mod/.xm attraverso FMOD FMUSIC. Il brano diventa una coppia di campioni
16 bit (canale sinistro e destro) in loop, suonati una volta sola su due canali pannati;
poi la canzone ripete un pattern vuoto, quindi i campioni girano all'infinito senza scatti.
uso: make_music.py <audio sorgente> <uscita.xm|.mod> <inizio s> <durata s> [rate] [titolo]
Nota: anche i file .mod ricevono contenuto XM; FMOD riconosce il formato dal contenuto."""
import sys, struct, subprocess, math, numpy as np

src, out, start, dur = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
RATE = int(sys.argv[5]) if len(sys.argv) > 5 else 24000
TITLE = (sys.argv[6] if len(sys.argv) > 6 else 'Millennium')[:20]
XF = 4.0   # dissolvenza incrociata del loop, secondi

raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-t', str(dur+XF), '-i', src,
                      '-ac', '2', '-ar', str(RATE), '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(float)
n, m = int(dur*RATE), int(XF*RATE)
assert len(x) >= n+m, 'sorgente troppo corta'
a = x[:n].copy()
w = np.sqrt(np.linspace(0, 1, m))[:, None]           # dissolvenza a potenza costante
a[:m] = a[:m]*w + x[n:n+m]*np.sqrt(1-w**2)
# loudness: porta l'RMS a TARGET (frazione del fondo scala) con un limitatore morbido,
# perché FMOD mixa i canali dei moduli parecchio più piano di un file audio normale
TARGET = float(sys.argv[7]) if len(sys.argv) > 7 else 0.30
a /= 32768
a *= TARGET/np.sqrt(np.mean(a**2))
a = np.tanh(a*1.2)/np.tanh(1.2)            # limitatore morbido: niente clipping
a = (a*32000).astype(np.int16)

semis = 12*math.log2(RATE/8363)
rel = int(math.floor(semis)); fine = int(round((semis-rel)*128))
if fine > 127: rel, fine = rel+1, fine-128

def s(txt, nn): return txt.encode('ascii', 'replace')[:nn].ljust(nn, b'\0')

def pattern(rows, cells):
    data = bytearray()
    for r in range(rows):
        for ch in range(2):
            c = cells.get((r, ch))
            if c is None: data += b'\x80'
            else: data += bytes([0x80 | 0x1F]) + bytes(c)   # nota, strumento, volume, effetto, parametro
    return struct.pack('<IBHH', 9, 0, rows, len(data)) + data

def instrument(name, pcm, pan):
    d = np.diff(pcm.astype(np.int32), prepend=0).astype(np.int16)    # codifica delta di XM
    hdr = struct.pack('<I', 263) + s(name, 22) + struct.pack('<BH', 0, 1)
    hdr += struct.pack('<I', 40) + bytes(96) + bytes(48) + bytes(48)
    hdr += bytes([0, 0, 0, 0, 0, 0, 0, 0, 0, 0]) + bytes([0, 0, 0, 0]) + struct.pack('<H', 0) + bytes(22)
    assert len(hdr) == 263
    nb = len(pcm)*2
    smp = struct.pack('<IIIBbBBbB', nb, 0, nb, 64, fine, 0x01 | 0x10, pan, rel, 0) + s(name, 22)
    return hdr + smp + d.astype('<i2').tobytes()

NOTE = 49   # C-4
p0 = pattern(1, {(0, 0): (NOTE, 1, 0x10+64, 0x08, 0x00), (0, 1): (NOTE, 2, 0x10+64, 0x08, 0xFF)})
p1 = pattern(256, {})   # 256 righe a velocità 31 / 32 BPM: circa 10 minuti
orders = bytes([0, 1]) + bytes(254)
head = b'Extended Module: ' + s(TITLE, 20) + b'\x1a' + s('Millennium makeover', 20) + struct.pack('<H', 0x0104)
head += struct.pack('<IHHHHHHHH', 276, 2, 1, 2, 2, 2, 1, 31, 32) + orders
with open(out, 'wb') as f:
    f.write(head + p0 + p1 + instrument(TITLE+' L', a[:, 0], 0) + instrument(TITLE+' R', a[:, 1], 255))
print(out, f'{dur:.0f}s @ {RATE} Hz, rel {rel} fine {fine}')
