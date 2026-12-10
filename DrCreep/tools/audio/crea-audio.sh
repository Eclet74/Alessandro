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
sfx "world/door.wav"           porta.ogg          1.0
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
sfx "Audio/doorClose_000.ogg"  botola_chiude.ogg  0.6
sfx "lock_01.ogg"              serratura.ogg      0.5
sfx "OGG/doorClose_1.ogg"      porta_entra.ogg    0.7
sfx "OGG/metalClick.ogg"       cannone_muove.ogg  0.25 "volume=0.35"
sfx "battle/sword-unsheathe.wav" palo.ogg         0.5  "volume=0.5"
sfx "Audio/forceField_001.ogg" campo_acceso.ogg   0.9  "volume=0.7"
sfx "zapThreeToneDown.mp3"     morte_fulmine.ogg  1.2
sfx "phaserDown1.mp3"          morte_laser.ogg    0.45
sfx "creature_roar_01.ogg"     morte_mostro.ogg   0.7
sfx "highDown.mp3"             morte_caduta.ogg   0.5
# doorbell: an electric bell "ding-dong" synthesised here (two bell tones with partials)
ffmpeg -v error -y -f lavfi -i "aevalsrc='if(lt(t,0.45),1,0)*exp(-6*t)*(0.6*sin(2*PI*988*t)+0.3*sin(2*PI*2470*t)+0.15*sin(2*PI*3950*t))+if(gte(t,0.45),1,0)*exp(-4*(t-0.45))*(0.6*sin(2*PI*784*t)+0.3*sin(2*PI*1960*t)+0.15*sin(2*PI*3140*t))':s=44100:d=1.4" \
       -af "afade=t=in:d=0.005,loudnorm=I=-18:TP=-1.5" -ar 44100 -ac 1 -c:a libvorbis -q:a 4 "$OUT/campanello.ogg"

cp tools/audio/audio.txt tools/audio/crediti.txt "$OUT/"
echo "Pacchetto audio creato in $OUT"
