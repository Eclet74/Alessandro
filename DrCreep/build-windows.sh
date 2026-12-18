#!/usr/bin/env bash
# Compila DrCreep.exe per Windows (cross-compilazione da Linux) e crea il pacchetto zip.
# Requisiti: g++-mingw-w64-x86-64-posix, make, curl, zip
set -euo pipefail
cd "$(dirname "$0")"

SDL_VER=2.30.9
SDL_DIR="build/SDL2-${SDL_VER}"
if [ ! -d "$SDL_DIR" ]; then
  mkdir -p build
  curl -sSL -o build/sdl.tgz \
    "https://github.com/libsdl-org/SDL/releases/download/release-${SDL_VER}/SDL2-devel-${SDL_VER}-mingw.tar.gz"
  tar xzf build/sdl.tgz -C build
fi
SDL2="$SDL_DIR/x86_64-w64-mingw32"

make -f Makefile.mingw -j"$(nproc)" SDL2="$SDL2"
x86_64-w64-mingw32-strip build/DrCreep.exe

# Pacchetto: exe + cartella data + immagini dei controlli + documentazione
PKG=build/DrCreep-Windows
rm -rf "$PKG"; mkdir -p "$PKG"
cp build/DrCreep.exe "$PKG/"
cp -r run/data run/keyboard.png run/joystick.png run/keyboard_it.png run/joystick_it.png "$PKG/"
cp License.txt manual.pdf LEGGIMI.txt "$PKG/"
mkdir -p dist
rm -f dist/DrCreep-Windows.zip
(cd build && zip -qr9 ../dist/DrCreep-Windows.zip DrCreep-Windows)
echo "Creato dist/DrCreep-Windows.zip"
