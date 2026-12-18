#!/usr/bin/env bash
# Web build (minimal test, user 18/12/2026): the game compiled to WebAssembly with Emscripten,
# as ONE html file with everything inside (code, game data, HD pack), to open with a double
# click from disk (file://): browsers refuse to load separate wasm or data files from file://.
# usage: ./build-web.sh D64_FILE HD_PACK_DIR [OUT.html]
# needs emsdk activated (source emsdk_env.sh)
set -euo pipefail
cd "$(dirname "$0")"
D64=$1; HD=$2; OUT=${3:-build/web/DrCreep.html}
mkdir -p build/web/obj "$(dirname "$OUT")"
STAGE=build/web/data; rm -rf "$STAGE"; mkdir -p "$STAGE"
cp -r run/data/audio run/data/castle run/data/castles run/data/char.rom "$STAGE/"
cp run/data/char.rom "$STAGE/CHAR.ROM"            # the game asks for CHAR.ROM (case matters here)
mkdir -p "$STAGE/save"; cp "$D64" "$STAGE/"; cp -r "$HD" "$STAGE/hd"
CXXFLAGS="-std=gnu++14 -O2 -w -DLINUX -DNDEBUG -Isrc -sUSE_SDL=2"
SRCS=$(ls src/*.cpp src/vic-ii/*.cpp src/sound/*.cpp src/resid-0.16/*.cpp src/graphics/*.cpp \
          src/castle/*.cpp src/castle/objects/*.cpp src/hd/*.cpp)
OBJS=""
for f in $SRCS; do
  o=build/web/obj/$(echo "$f" | tr / _).o
  if [ ! -f "$o" ] || [ "$f" -nt "$o" ] || [ src/stdafx.h -nt "$o" ]; then
    em++ $CXXFLAGS -c "$f" -o "$o" &
    while [ "$(jobs -r | wc -l)" -ge "$(nproc)" ]; do sleep 0.2; done
  fi
  OBJS="$OBJS $o"
done
wait
em++ -O2 $OBJS -o "$OUT" -sUSE_SDL=2 -sASYNCIFY -sASYNCIFY_STACK_SIZE=262144 \
  -sALLOW_MEMORY_GROWTH=1 -sINITIAL_MEMORY=268435456 -sSTACK_SIZE=4194304 \
  -sSINGLE_FILE=1 --shell-file web/shell.html --embed-file "$STAGE@/data" \
  --embed-file run/keyboard.png@/keyboard.png --embed-file run/joystick.png@/joystick.png \
  --embed-file run/keyboard_it.png@/keyboard_it.png --embed-file run/joystick_it.png@/joystick_it.png   # control screens
ls -la "$OUT"
