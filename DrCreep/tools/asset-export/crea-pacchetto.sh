#!/usr/bin/env bash
# Crea DrCreep-Asset-Grafici.zip: estrattore Windows + asset gia' disponibili nello zip DrCreep-master.
# Uso: ./crea-pacchetto.sh /percorso/DrCreep-master [cartella_uscita] [file.d64]
# Se si passa il .D64, la grafica estratta viene inclusa in 0_asset_estratti.
set -euo pipefail
SRC="$(cd "$1" && pwd)"; OUT="$(mkdir -p "${2:-build}" && cd "${2:-build}" && pwd)"
HERE="$(cd "$(dirname "$0")" && pwd)"
P="$OUT/DrCreep-Asset-Grafici"; rm -rf "$P"; mkdir -p "$P"

# 1. Estrattore (Windows, statico) + char.rom
mkdir -p "$P/1_estrattore"
x86_64-w64-mingw32-g++ -std=c++17 -O2 -static -s -o "$P/1_estrattore/CreepAssets.exe" "$HERE/creep_assets.cpp"
cp "$SRC/run/data/char.rom" "$P/1_estrattore/"

# 2. Font C64 e palette (non richiedono il D64): generati con l'estrattore nativo su un disco vuoto
g++ -std=c++17 -O2 -o "$OUT/creep_assets" "$HERE/creep_assets.cpp"
python3 -I -c "open('$OUT/vuoto.d64','wb').write(bytes(174848))"
(cd "$OUT" && cp "$SRC/run/data/char.rom" . && ./creep_assets vuoto.d64 tmp_out >/dev/null || true)
mkdir -p "$P/2_font_e_palette"
cp -r "$OUT/tmp_out/font" "$OUT/tmp_out/palette" "$P/2_font_e_palette/"
if [ -n "${3:-}" ]; then
  (cd "$OUT" && ./creep_assets "$(cd "$(dirname "$3")" && pwd)/$(basename "$3")" "$P/0_asset_estratti")
fi
rm -rf "$OUT/tmp_out" "$OUT/vuoto.d64" "$OUT/char.rom" "$OUT/creep_assets"

# 3. Progetti originali dei castelli (fogli a mano di Ed Hobbs) + copertina
mkdir -p "$P/3_progetti_castelli_originali"
cp -r "$SRC/_Castle_Layout_Designs/"* "$P/3_progetti_castelli_originali/"

# 4. Screenshot e immagini della documentazione
mkdir -p "$P/4_screenshot"
for d in screenshots howtoplay howtobuild; do
  mkdir -p "$P/4_screenshot/$d"
  find "$SRC/www/htdocs/images/$d" -maxdepth 1 -type f \( -name '*.png' -o -name '*.jpg' \) -exec cp {} "$P/4_screenshot/$d/" \;
done

# 5. Interfaccia: schemi comandi e icona in PNG
mkdir -p "$P/5_interfaccia"
python3 -I - "$SRC" "$P/5_interfaccia" "$HERE/../../win/icon1.ico" <<'PY'
import sys
from PIL import Image
src, dst, ico = sys.argv[1:4]
for n in ("keyboard", "joystick"):
    Image.open(f"{src}/run/{n}.bmp").save(f"{dst}/{n}.png", optimize=True)
im = Image.open(ico); sizes = sorted(im.info.get("sizes", [im.size]))
im.size = sizes[-1]; im.load(); im.save(f"{dst}/icona.png")
PY

cp "$HERE/LEGGIMI-ASSET.txt" "$P/LEGGIMI.txt"
cp "$SRC/License.txt" "$P/"
rm -f "$OUT/DrCreep-Asset-Grafici.zip"
(cd "$OUT" && zip -qr9 DrCreep-Asset-Grafici.zip DrCreep-Asset-Grafici)
echo "Creato $OUT/DrCreep-Asset-Grafici.zip"
