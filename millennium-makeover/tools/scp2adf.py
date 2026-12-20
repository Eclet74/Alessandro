import struct, sys
src, dst = sys.argv[1], sys.argv[2]
d = open(src,'rb').read()
revs, start, end = d[5], d[6], d[7]
offs = struct.unpack_from('<168I', d, 0x10)
SYNC = 0x44894489
def flux_bits(t):
    o = offs[t]
    if not o: return None
    _, durtick, nflux, doff = struct.unpack_from('<4sIII', d, o+4)  # rev 0
    # concatenate up to 2 revs to catch sectors across the index
    out=[]
    for r in range(min(revs,2)):
        dur, n, fo = struct.unpack_from('<III', d, o+4+r*12)
        vals = struct.unpack_from('>%dH'%n, d, o+fo)
        acc=0
        for v in vals:
            if v==0: acc+=65536; continue
            ns=(acc+v)*25; acc=0
            cells=round(ns/2000)
            if cells<2: cells=2
            if cells>4: cells=4
            out.append('0'*(cells-1)+'1')
    return ''.join(out)
def decode(bits):
    secs={}
    i=bits.find('0100010010001001'*2)
    while i!=-1:
        p=i+32
        def L(k):
            s=bits[p+k*32:p+k*32+32]
            return int(s,2) if len(s)==32 else None
        def dec(odd,even): return (((odd&0x55555555)<<1)|(even&0x55555555))&0xffffffff
        try:
            info=dec(L(0),L(1)); sec=(info>>8)&0xff; trk=(info>>16)&0xff
            hcs=0
            for k in range(10): hcs^=L(k)
            hcs&=0x55555555; hc=dec(L(10),L(11))
            dcs=dec(L(12),L(13))
            raw=[L(14+k) for k in range(256)]
            c=0
            for v in raw: c^=v
            c&=0x55555555
            data=b''.join(struct.pack('>I',dec(raw[k],raw[128+k])) for k in range(128))
            if hc==hcs and dcs==c and sec<11 and sec not in secs: secs[sec]=(trk,data)
        except TypeError: pass
        i=bits.find('0100010010001001'*2, i+64)
    return secs
img=bytearray(); bad=0; nonstd=[]
for t in range(160):
    b=flux_bits(t)
    s=decode(b) if b else {}
    if len(s)<11: nonstd.append((t,len(s)))
    for k in range(11):
        if k in s: img+=s[k][1]
        else: img+=b'\0'*512; bad+=1
open(dst,'wb').write(img)
print('bad sectors',bad,'tracks incomplete',nonstd[:40])
