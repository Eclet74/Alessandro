#!/bin/bash
# Assembla la versione web giocabile.
# uso: build_web.sh <cartella-gioco-Millennium> <TinyCore15Wine11.0-web.zip> <cartella-output>
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
GAME="$1"; WINEZIP="$2"; OUT="$3"
mkdir -p "$OUT"
cp -r "$HERE/web/." "$OUT/"
cp "$WINEZIP" "$OUT/TinyCore15Wine11.0-web.zip"
TMP=$(mktemp -d); cp -r "$GAME/." "$TMP/"
cp -r "$HERE/assets/." "$TMP/"          # applica il makeover
(cd "$TMP" && rm -f "$OUT/millennium.zip" && zip -q -r -9 "$OUT/millennium.zip" .)
rm -rf "$TMP"
echo "Pronto: servi $OUT con un server HTTP (es. python3 -m http.server) e apri index.html"
