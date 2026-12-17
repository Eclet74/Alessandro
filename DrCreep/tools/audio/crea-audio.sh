#!/usr/bin/env bash
# Crea il pacchetto audio moderno di Dr. Creep (run/data/audio) da musica ed effetti liberi.
# Requisiti: curl, unzip, ffmpeg, python3
# Uso: tools/audio/crea-audio.sh [cartella_download]
#
# Tutte le fonti sono CC0 (nessun obbligo) tranne la musica di Kevin MacLeod
# (CC-BY 4.0: va citato, vedi crediti.txt e i titoli di coda/schermate).
set -euo pipefail
cd "$(dirname "$0")/../.."
DL="${1:-build/audio-src}"
OUT=run/data/audio
mkdir -p "$DL/zip" "$DL/music" "$OUT"

# --- download ---------------------------------------------------------------------------
OGA=https://opengameart.org/sites/default/files
for z in horror_hit_soundpack_1 theremin_lasers Digital_SFX_Set sci-fi_sounds rpg_sound_pack \
         RPGsounds_Kenney 80-CC0-RPG-SFX_0; do
  [ -f "$DL/zip/$z.zip" ] || curl -sSf -o "$DL/zip/$z.zip" "$OGA/$z.zip"
  [ -d "$DL/zip/$z" ] || unzip -qo "$DL/zip/$z.zip" -d "$DL/zip/$z"
done
INC=https://incompetech.com/music/royalty-free/mp3-royaltyfree
for t in "Graveyard Shift" "Halls of the Undead" "Phantom from Space" "Supernatural Radio A"; do
  u=$(python3 -I -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$t.mp3")
  [ -f "$DL/music/$t.mp3" ] || curl -sSf -o "$DL/music/$t.mp3" "$INC/$u"
done

src() { find "$DL/zip" -type f ! -name '._*' ! -path '*__MACOSX*' -path "*$1" | head -1; }

# --- music: stereo 44.1 kHz Ogg Vorbis, loudness normalised -----------------------------------
music() {  # mp3 out
  ffmpeg -v error -y -i "$DL/music/$1.mp3" -map 0:a -vn -map_metadata -1 -af "loudnorm=I=-18:TP=-1.5:LRA=11" \
         -ar 44100 -ac 2 -c:a libvorbis -q:a 3 "$OUT/$2"
}
music "Graveyard Shift"      titolo.ogg
music "Halls of the Undead"  gioco_1.ogg
music "Phantom from Space"   gioco_2.ogg
music "Supernatural Radio A" gioco_3.ogg

# --- effects: mono 44.1 kHz, silence trimmed, max length, short fade-out ------------------------
sfx() {  # pattern out max_seconds [extra filters]
  local f; f=$(src "$1"); [ -n "$f" ] || { echo "manca $1" >&2; exit 1; }
  ffmpeg -v error -y -i "$f" -map 0:a -vn -map_metadata -1 -af "silenceremove=start_periods=1:start_threshold=-50dB,atrim=0:$3,afade=t=out:st=$(python3 -c "print(max(0,$3-0.25))"):d=0.25,loudnorm=I=-16:TP=-1.5${4:+,$4}" \
         -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/$2"
}
sfx "Short/Space 1.wav"        cannone.ogg        1.3
sfx "Audio/impactMetal_001.ogg" botola.ogg        1.0
sfx "inventory/metal-small1.wav" timer.ogg        0.6
# (0.60.2) porta.ogg: "Creaks of the gate" (SoundDino, see below)
sfx "Long/Spirit 1.wav"        teletrasporto.ogg  2.1
sfx "Digital_SFX_Set/twoTone1.mp3" destinazione.ogg 0.6
sfx "Audio/forceField_000.ogg" fulmini.ogg        1.5
sfx "giant/giant2.wav"         frankenstein.ogg   1.0
sfx "Bassy/Bassy 1.wav"        morte.ogg          2.5
sfx "Short/Smooth 1.wav"       mappa.ogg          0.5
sfx "Audio/impactMetal_003.ogg" nastro.ogg        1.0
sfx "shade/shade13.wav"        mummia.ogg         1.2
sfx "inventory/metal-ringing.wav" chiave.ogg      0.6

# effects the original game does not have (SOUND_HD_* in src/creep.h)
sfx "Audio/doorOpen_000.ogg"   botola_apre.ogg    0.6
sfx "OGG/doorClose_1.ogg"      botola_chiude.ogg  0.7
sfx "lock_01.ogg"              serratura.ogg      0.5
sfx "OGG/metalClick.ogg"       cannone_muove.ogg  0.25 "volume=0.35"
sfx "battle/sword-unsheathe.wav" palo.ogg         0.5  "volume=0.5"
sfx "Audio/forceField_001.ogg" campo_acceso.ogg   0.9  "volume=0.7"
sfx "zapThreeToneDown.mp3"     morte_fulmine.ogg  1.2
sfx "phaserDown1.mp3"          morte_laser.ogg    0.45
sfx "creature_roar_01.ogg"     morte_mostro.ogg   0.7
sfx "highDown.mp3"             morte_caduta.ogg   0.5

# (0.53.0) victory tune of the castle escape screen: "Victory sting" by congusbongus (CC0, OpenGameArt)
[ -f "$DL/music/victory_sting.ogg" ] || curl -sSf -o "$DL/music/victory_sting.ogg" "$OGA/victory%20sting_0.ogg"
ffmpeg -v error -y -i "$DL/music/victory_sting.ogg" -map 0:a -vn -map_metadata -1 \
       -af "atrim=0:10,afade=t=out:st=9.4:d=0.6,loudnorm=I=-16:TP=-1.5" -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/fuga.ogg"

# (0.62.1) castle exit door: the door sound used for every door before 0.60.2
sfx "world/door.wav"           porta_uscita.ogg   1.0

# (0.60.2) effects from sounddino.com (free licence, commercial use and editing allowed, no
# attribution required; credited anyway). The site limits downloads, so they are not fetched
# here: put the MP3s downloaded from the site in $DL/sounddino/. Without them the effects
# already in $OUT are kept.
SD="$DL/sounddino"
sdfx() {  # file out start length fade_start [loudness, default -16 LUFS]
  [ -f "$SD/$1" ] || { echo "$SD/$1 not found: $2 kept as it is" >&2; return 0; }
  ffmpeg -v error -y -i "$SD/$1" -map 0:a -vn -map_metadata -1 -af "silenceremove=start_periods=1:start_threshold=-50dB,atrim=$3:$(python3 -c "print($3+$4)"),asetpts=PTS-STARTPTS,afade=t=out:st=$5:d=$(python3 -c "print($4-$5)"),loudnorm=I=${6:--16}:TP=-1.5" \
         -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/$2"
}
sdpiece() {  # file out start length loudness: a piece cut out of a recording, faded in and out
  [ -f "$SD/$1" ] || { echo "$SD/$1 not found: $2 kept as it is" >&2; return 0; }
  local fo; fo=$(python3 -c "print(max(0.1,$4-0.6))")
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$SD/$1" -map 0:a -vn -map_metadata -1 \
         -af "afade=t=in:d=0.25,afade=t=out:st=$fo:d=0.6,loudnorm=I=$5:TP=-3" -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/$2"
}
sdloop() {  # file out start end crossfade: a seamless loop (the tail is faded into the head)
  [ -f "$SD/$1" ] || { echo "$SD/$1 not found: $2 kept as it is" >&2; return 0; }
  local tmp; tmp=$(mktemp -d)
  ffmpeg -v error -y -i "$SD/$1" -map 0:a -vn -af "atrim=$3:$4" -ar 44100 -ac 1 -c:a pcm_s16le "$tmp/in.wav"
  python3 -I - "$tmp/in.wav" "$tmp/loop.wav" "$5" <<'PY'
import sys, wave, numpy as np
w = wave.open(sys.argv[1]); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
n = int(float(sys.argv[3]) * 44100); r = np.linspace(0, 1, n, dtype=np.float32)
head = x[:n] * r + x[-n:] * (1 - r)          # the tail fades into the head: the end runs on into it
y = np.concatenate([head, x[n:-n]])
o = wave.open(sys.argv[2], 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(44100)
o.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes())
PY
  ffmpeg -v error -y -i "$tmp/loop.wav" -af "loudnorm=I=-16:TP=-1.5" -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/$2"
  rm -rf "$tmp"
}
# gate rising when a door opens: (0.66.1, user) the recording from 1.5 s to its end (the
# metallic middle and the settling), 30 ms fade in so the cut does not click, faded out at the end
[ -f "$SD/creaks-of-the-gate.mp3" ] && ffmpeg -v error -y -ss 1.5 -i "$SD/creaks-of-the-gate.mp3" -map 0:a -vn -map_metadata -1 \
  -af "afade=t=in:d=0.03,afade=t=out:st=1.5:d=0.38,loudnorm=I=-16:TP=-1.5" -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/porta.ogg"
# (0.67.0) monster cries when lightning, a force field or the ray gun kills them (the death
# scenes last 1.5-1.8 s): Frankenstein "The monster growls in pain" (5.0-7.2 s, the loudest
# stretch), the mummy "Mummy growl sound" (the whole growl, 1.75 s)
sdfx versi/the-monster-growls-in-pain.mp3 frankie_verso.ogg 4.9 2.2 1.6
sdfx versi/mummy-growl-sound.mp3 mummia_verso.ogg 0 1.75 1.35
# (0.61.0) opening music of the castle picture at start-up: the whole piece, faded out at the end
sdfx film-and-television-horror-film.mp3 intro.ogg 0 29.0 27.0
# (0.62.0) victory tune of the castle escape screen: replaces the OpenGameArt sting made above
sdfx victory.mp3 fuga.ogg 0 4.2 3.9
# (0.62.0) player's death cry: the second part of the file (the moan), over the death sound
sdfx the-sound-of-a-scream-a-mans-moan.mp3 urlo.ogg 2.85 1.8 1.4
# (0.62.0) door button: the first of the clicks in the file
sdfx the-sound-of-pressing-a-button-a-switch.mp3 click_porta.ogg 0 0.15 0.10
# (0.62.2) key turned in a lock: picking clicks ending with the latch (replaces rubberduck's lock)
sdfx picklock/opening-a-locked-cabinet-with-a-pick.mp3 serratura.ogg 0 0.85 0.7
# (0.62.2) electric hum of the lightning machines, looped while one is on in the room
sdloop electric-shock-by-high-voltage-wire.mp3 ronzio_fulmini.ogg 0.4 7.4 0.6
# (0.64.0) turning fans in the industrial rooms (backdrop "industriale"), looped
sdloop ventole/server-room-fans-humming.mp3 ventole.ogg 20 40 1.0
# (0.63.0) room ambience pieces: cut from longer SoundDino recordings, played one at a time
# at random by cCreep::hdRoomAmbient. Ids 40-49 gears, 50-59 drips, 60-69 ghostly moans
G=ingranaggi; W=gocce; L=lamento
sdpiece $G/the-sound-of-the-mechanism-turn-the-gears.mp3      ingranaggi_0.ogg 0 4.1 -27
sdpiece $G/clockwork-sound.mp3                                ingranaggi_1.ogg 0 6.6 -27
sdpiece $G/gears-with-leather-belts-sound-near-the-lathe.mp3  ingranaggi_2.ogg 0 7 -27
sdpiece $G/gears-with-leather-belts-sound-near-the-lathe.mp3  ingranaggi_3.ogg 10 7 -27
sdpiece $G/gears-with-leather-belts-sound-near-the-lathe.mp3  ingranaggi_4.ogg 20 7 -27
sdpiece $G/clock-mechanism-the-clock-is-ticking.mp3           ingranaggi_5.ogg 0 6 -27
sdpiece $G/clock-mechanism-the-clock-is-ticking.mp3           ingranaggi_6.ogg 9 6 -27
sdpiece $G/the-wooden-mechanism-is-spinning.mp3               ingranaggi_7.ogg 0 7 -27
sdpiece $G/the-wooden-mechanism-is-spinning.mp3               ingranaggi_8.ogg 20 7 -27
sdpiece $G/the-wooden-mechanism-is-spinning.mp3               ingranaggi_9.ogg 40 7 -27
sdpiece $W/water-drips-in-an-empty-dungeon.mp3                gocce_0.ogg 5 8 -26
sdpiece $W/water-drips-in-an-empty-dungeon.mp3                gocce_1.ogg 25 8 -26
sdpiece $W/water-drips-in-an-empty-dungeon.mp3                gocce_2.ogg 50 8 -26
sdpiece $W/the-sound-of-a-damp-dungeon-where-water-drips-from-the-ceiling-room.mp3 gocce_3.ogg 5 8 -26
sdpiece $W/the-sound-of-a-damp-dungeon-where-water-drips-from-the-ceiling-room.mp3 gocce_4.ogg 40 8 -26
sdpiece $W/the-sound-of-a-damp-dungeon-where-water-drips-from-the-ceiling-room.mp3 gocce_5.ogg 80 8 -26
sdpiece $W/sound-of-dripping-water-with-echo-effect.mp3       gocce_6.ogg 2 8 -26
sdpiece $W/sound-of-dripping-water-with-echo-effect.mp3       gocce_7.ogg 18 8 -26
sdpiece $W/water-dripping-in-a-cave.mp3                       gocce_8.ogg 2 8 -26
sdpiece $W/water-dripping-in-a-cave.mp3                       gocce_9.ogg 18 8 -26
sdpiece $L/ghost-scream.mp3                                   lamento_0.ogg 0 5.3 -25
sdpiece $L/the-ghost-cries-in-the-mountains.mp3               lamento_1.ogg 0 6 -25
sdpiece $L/the-ghost-cries-in-the-mountains.mp3               lamento_2.ogg 14 6 -25
sdpiece $L/ghost-asks-for-help.mp3                            lamento_3.ogg 3.9 6.4 -25
sdpiece $L/ghost-asks-for-help.mp3                            lamento_4.ogg 10.8 8.3 -25
sdpiece $L/ghost-asks-for-help.mp3                            lamento_5.ogg 24.2 3.0 -25
sdpiece $L/ghost-asks-for-help.mp3                            lamento_6.ogg 35.2 4.4 -25
sdpiece $L/ghost-sound-ghost.mp3                              lamento_7.ogg 0.6 4.7 -25
sdpiece $L/ghost-sound-ghost.mp3                              lamento_8.ogg 10.6 4.4 -25
sdpiece $L/ghost-sound-ghost.mp3                              lamento_9.ogg 63.0 3.8 -25

# (0.68.1, user) the mummy leaving its tomb: "Mummy wake up sound", the rising grumble and the
# roar at the end (replaces the RPG Sound Pack piece made above)
[ -f "$SD/mummia/mummy-wake-up-sound.mp3" ] && ffmpeg -v error -y -ss 2.5 -t 2.25 -i "$SD/mummia/mummy-wake-up-sound.mp3" \
  -map 0:a -vn -map_metadata -1 -af "afade=t=in:d=0.15,afade=t=out:st=1.75:d=0.5,loudnorm=I=-16:TP=-1.5" \
  -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/mummia.ogg"

# (0.67.7, user) alchemy rooms: a short gurgle now and then (ids 70-77), pieces of bubbling
# flasks and beakers with a quick fade in and out
sdamb() {  # file out start length loudness: a quiet room ambience piece, soft fades
  # (0.69.0, user) fade in a quarter of the piece (up to 0.4 s), fade out 40% (up to 1 s)
  [ -f "$SD/$1" ] || { echo "$SD/$1 not found: $2 kept as it is" >&2; return 0; }
  local fi fo fs; fi=$(python3 -c "print(min(0.4,$4*0.25))"); fo=$(python3 -c "print(min(1.0,$4*0.4))")
  fs=$(python3 -c "print($4-$fo)")
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$SD/$1" -map 0:a -vn -map_metadata -1 \
         -af "afade=t=in:d=$fi:curve=qsin,afade=t=out:st=$fs:d=$fo:curve=qsin,loudnorm=I=$5:TP=-3" -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/$2"
}
sdlow() {  # file out start srclen rate: (0.71.0, user) a lower, slower simmer: the piece is
  # played at rate x speed (pitch down), high hiss cut, a little more body, soft fades
  [ -f "$SD/$1" ] || { echo "$SD/$1 not found: $2 kept as it is" >&2; return 0; }
  local len fi fo fs; len=$(python3 -c "print($4/$5)")
  fi=$(python3 -c "print(min(0.4,$len*0.25))"); fo=$(python3 -c "print(min(1.0,$len*0.4))"); fs=$(python3 -c "print($len-$fo)")
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$SD/$1" -map 0:a -vn -map_metadata -1 \
    -af "aresample=44100,asetrate=44100*$5,aresample=44100,lowpass=f=1600,equalizer=f=160:t=q:w=1:g=3,afade=t=in:d=$fi:curve=qsin,afade=t=out:st=$fs:d=$fo:curve=qsin,loudnorm=I=-27:TP=-3" \
    -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/$2"
}
# alchemy flasks 70-77: a light low boil releasing bubbles (the deep "bubbles in boiling water"
# and the gurgling pot, both slowed down; the hissing beaker pieces of 0.68.0 are gone)
B=gorgoglii
sdlow $B/bubbles-in-boiling-water.mp3     gorgoglio_0.ogg 0.2 1.9 0.85
sdlow $B/bubbles-in-boiling-water.mp3     gorgoglio_1.ogg 1.6 2.0 0.80
sdlow $B/bubbles-in-boiling-water.mp3     gorgoglio_2.ogg 2.9 2.0 0.85
sdlow $B/bubbles-in-boiling-water.mp3     gorgoglio_3.ogg 0.8 1.6 0.75
sdlow $B/boiling-and-gurgling-water.mp3   gorgoglio_4.ogg 0.0 1.7 0.70
sdlow $B/boiling-and-gurgling-water.mp3   gorgoglio_5.ogg 2.4 1.8 0.68
sdlow $B/boiling-and-gurgling-water.mp3   gorgoglio_6.ogg 4.4 1.6 0.72
sdlow $B/boiling-and-gurgling-water.mp3   gorgoglio_7.ogg 5.9 1.7 0.70

# (0.69.0, user) discreet sporadic ambience for more room themes:
# electrical laboratory 80-85: short crackling buzzes of the high voltage wire
E=electric-shock-by-high-voltage-wire.mp3
sdamb $E scintille_0.ogg 0.3 1.4 -31
sdamb $E scintille_1.ogg 1.9 1.4 -31
sdamb $E scintille_2.ogg 3.6 1.5 -31
sdamb $E scintille_3.ogg 5.0 1.4 -31
sdamb $E scintille_4.ogg 6.0 1.3 -31
# boiler rooms 90-95: steam hissing out of the boiler (a sigh of steam now and then)
C=caldaia/the-sound-of-hissing-steam-inside-the-boiler.mp3
sdamb $C vapore_0.ogg 2 2.6 -32
sdamb $C vapore_1.ogg 10 3.0 -32
sdamb $C vapore_2.ogg 18 2.4 -32
sdamb $C vapore_3.ogg 27 3.2 -32
sdamb $C vapore_4.ogg 36 2.8 -32
sdamb $C vapore_5.ogg 44 2.5 -32
K=ingranaggi/clock-mechanism-the-clock-is-ticking.mp3
# (0.71.0, user) the libraries: the big clock ticking for ever, quietly (tick and tock one a
# second, in step with its pendulum; looped by the game as effect 35)
T=$(mktemp -d); [ -f "$SD/$K" ] && python3 tools/audio/tick_loop.py "$SD/$K" "$T/tick.wav" && \
  ffmpeg -v error -y -i "$T/tick.wav" -af "loudnorm=I=-30:TP=-3" -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/orologio_loop.ogg"

# (0.76.0, user) the last two room themes without ambience:
# forge rooms ("forgia"): the fire of the furnace crackling low, looped (effect 36), and now and
# then a blacksmith's hammering on the anvil far off (100-105: muffled, with a little echo)
sdloop forgia/fire-in-the-fireplace-looped.mp3 fuoco_forgia.ogg 0.5 30.5 1.0
sdfar() {  # file out start length loudness: a distant piece (high end cut, a short echo)
  [ -f "$SD/$1" ] || { echo "$SD/$1 not found: $2 kept as it is" >&2; return 0; }
  local fs; fs=$(python3 -c "print($4-0.7)")
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$SD/$1" -map 0:a -vn -map_metadata -1 \
    -af "lowpass=f=2400,aecho=0.8:0.55:140|290:0.30|0.18,afade=t=in:d=0.08,afade=t=out:st=$fs:d=0.7:curve=qsin,loudnorm=I=$5:TP=-3" \
    -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/$2"
}
A=forgia/the-sound-of-the-blacksmiths-work-hitting-the-anvil.mp3
sdfar $A incudine_0.ogg 4.2 2.4 -33
sdfar $A incudine_1.ogg 10.0 2.4 -33
sdfar $A incudine_2.ogg 13.0 2.4 -33
sdfar $A incudine_3.ogg 20.0 2.2 -33
sdfar $A incudine_4.ogg 24.2 2.4 -33
sdfar $A incudine_5.ogg 29.0 2.4 -33
# mausoleums ("mausoleo"): a gust of wind among the tombs now and then (110-115), long soft fades
sdwind() {  # file out start length loudness
  [ -f "$SD/$1" ] || { echo "$SD/$1 not found: $2 kept as it is" >&2; return 0; }
  local fs; fs=$(python3 -c "print($4-2.6)")
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$SD/$1" -map 0:a -vn -map_metadata -1 \
    -af "lowpass=f=3500,afade=t=in:d=1.8:curve=qsin,afade=t=out:st=$fs:d=2.6:curve=qsin,loudnorm=I=$5:TP=-3" \
    -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/$2"
}
V=mausoleo/whistling-gusts-howling-wind.mp3
sdwind $V vento_0.ogg 0.5 6.5 -31
sdwind $V vento_1.ogg 8.0 6.5 -31
sdwind $V vento_2.ogg 13.5 7.0 -31
sdwind $V vento_3.ogg 18.0 6.5 -31
sdwind $V vento_4.ogg 29.5 7.0 -31
sdwind $V vento_5.ogg 34.5 6.5 -31

# (0.76.0, user) the dungeons: now and then chains rattling far off, with the echo of the vaults
# (130-133; the sloshing water pieces of the drips, gocce_3-5 and 8-9, go to the flooded crypts)
sdecho() {  # file out start length loudness
  [ -f "$SD/$1" ] || { echo "$SD/$1 not found: $2 kept as it is" >&2; return 0; }
  local tot fs; tot=$(python3 -c "print($4+1.2)"); fs=$(python3 -c "print($4+0.2)")
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$SD/$1" -map 0:a -vn -map_metadata -1 \
    -af "apad=pad_dur=1.2,lowpass=f=3000,aecho=0.8:0.7:180|420|700:0.40|0.25|0.12,afade=t=in:d=0.05,afade=t=out:st=$fs:d=1.0:curve=qsin,loudnorm=I=$5:TP=-3,atrim=0:$tot" \
    -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/$2"
}
sdecho catene/the-sound-of-chains-on-the-legs-of-a-prisoner.mp3 catene_0.ogg 0.0 4.0 -32
sdecho catene/the-sound-of-chains-on-the-legs-of-a-prisoner.mp3 catene_1.ogg 5.4 4.2 -32
sdecho catene/the-prisoner-sits-in-chains.mp3                   catene_2.ogg 1.6 2.4 -32
sdecho catene/the-prisoner-sits-in-chains.mp3                   catene_3.ogg 6.6 3.0 -32

# The game's decoder (stb_vorbis) reads only plain Vorbis files: a file that also carries a
# picture stream (album art copied from an MP3) is silently skipped and the C64 sound plays
for f in "$OUT"/*.ogg; do
  [ "$(ffprobe -v error -show_entries stream=codec_name -of csv=p=0 "$f" | tr -d '\n')" = vorbis ] \
    || echo "WARNING: $f is not a plain Vorbis file"
done

cp tools/audio/audio.txt tools/audio/crediti.txt "$OUT/"
echo "Pacchetto audio creato in $OUT"
