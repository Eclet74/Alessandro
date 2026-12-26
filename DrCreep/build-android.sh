#!/usr/bin/env bash
# Android build (user 26/12/2026): an APK to install directly (no store), arm64-v8a.
# The game and the game data travel inside the APK; at the first start the data is copied to
# the app's internal storage (see androidPrepare in src/stdafx.cpp).
#
# usage: ./build-android.sh D64_FILE HD_PACK_DIR [OUT.apk]
# needs: ANDROID_HOME with platforms;android-34, build-tools;35.0.0 and ndk;27.2.12479018
#        (sdkmanager), a JDK (javac, keytool), cmake, zip, python3
# The APK contains the D64 given here: like the web build, it is for private sharing only.
set -euo pipefail
cd "$(dirname "$0")"
D64=$1; HD=$2; OUT=${3:-build/android/DrCreep-HD.apk}

: "${ANDROID_HOME:?set ANDROID_HOME to the Android SDK}"
NDK=${ANDROID_NDK:-$ANDROID_HOME/ndk/27.2.12479018}
BT=$ANDROID_HOME/build-tools/35.0.0
JAR=$ANDROID_HOME/platforms/android-34/android.jar
ABI=arm64-v8a; API=21
TC=$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin
CXX="$TC/aarch64-linux-android$API-clang++"
W=build/android; mkdir -p "$W/obj"

VERSION=$(sed -n 's/.*DRCREEP_HD_VERSION *"\([^"]*\)".*/\1/p' src/version.h)
IFS=. read -r V1 V2 V3 <<< "$VERSION"
VCODE=$(( V1 * 10000 + V2 * 100 + V3 ))

# --- SDL2 (same release as the web build), compiled once -----------------------------------
SDL_VER=2.32.10
SDL_SRC=${SDL_SRC:-$W/SDL-release-$SDL_VER}
if [ ! -d "$SDL_SRC" ]; then
  curl -sSL -o "$W/sdl.zip" "https://github.com/libsdl-org/SDL/archive/refs/tags/release-$SDL_VER.zip"
  (cd "$W" && unzip -q sdl.zip)
fi
if [ ! -f "$W/sdl-build/libSDL2.so" ]; then
  cmake -S "$SDL_SRC" -B "$W/sdl-build" -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_TOOLCHAIN_FILE="$NDK/build/cmake/android.toolchain.cmake" \
    -DANDROID_ABI=$ABI -DANDROID_PLATFORM=$API -DSDL_SHARED=ON -DSDL_STATIC=OFF -DSDL_TEST=OFF > "$W/sdl-cmake.log"
  cmake --build "$W/sdl-build" > "$W/sdl-build.log"
fi

# --- the game: libmain.so --------------------------------------------------------------------
# -fsigned-char: ARM makes plain char unsigned, and the game code (written on x86) relies on
# it being signed: unsigned, the title scene loops forever (0.78.1)
CXXFLAGS="-std=gnu++14 -O2 -w -fPIC -fsigned-char -DLINUX -DNDEBUG -Isrc -I$SDL_SRC/include -I$W/sdl-build/include -I$W/sdl-build/include-config-release"
SRCS=$(ls src/*.cpp src/vic-ii/*.cpp src/sound/*.cpp src/resid-0.16/*.cpp src/graphics/*.cpp \
          src/castle/*.cpp src/castle/objects/*.cpp src/hd/*.cpp)
OBJS=""
for f in $SRCS; do
  o=$W/obj/$(echo "$f" | tr / _).o
  if [ ! -f "$o" ] || [ "$f" -nt "$o" ] || [ src/stdafx.h -nt "$o" ]; then
    "$CXX" $CXXFLAGS -c "$f" -o "$o" &
    while [ "$(jobs -r | wc -l)" -ge "$(nproc)" ]; do sleep 0.2; done
  fi
  OBJS="$OBJS $o"
done
wait
mkdir -p "$W/apk/lib/$ABI"
"$CXX" -shared -o "$W/apk/lib/$ABI/libmain.so" $OBJS -L"$W/sdl-build" -lSDL2 -llog -landroid -static-libstdc++ -Wl,--no-undefined
cp "$W/sdl-build/libSDL2.so" "$W/apk/lib/$ABI/"
"$TC/llvm-strip" --strip-unneeded "$W/apk/lib/$ABI/"*.so

# --- game data as assets, with the list the game copies at start -----------------------------
A=$W/assets; rm -rf "$A"; mkdir -p "$A/data/save"
cp -r run/data/audio run/data/castle run/data/castles run/data/char.rom "$A/data/"
cp run/data/char.rom "$A/data/CHAR.ROM"
cp "$D64" "$A/data/"; cp -r "$HD" "$A/data/hd"
cp run/keyboard.png run/joystick.png run/keyboard_it.png run/joystick_it.png "$A/"
( cd "$A" && { echo "$VERSION-$(date +%s)"; find . -type f ! -name files.txt | sed 's|^\./||' | sort; } > files.txt )

# --- Java side (SDL's activity) -> classes.dex -----------------------------------------------
rm -rf "$W/classes" "$W/dex"; mkdir -p "$W/classes" "$W/dex"
javac -nowarn --release 8 -cp "$JAR" -d "$W/classes" $(find "$SDL_SRC/android-project/app/src/main/java" -name '*.java') 2> "$W/javac.log" || { cat "$W/javac.log"; exit 1; }
"$BT/d8" --release --min-api $API --lib "$JAR" --output "$W/dex" $(find "$W/classes" -name '*.class')

# --- resources, manifest, package, sign ------------------------------------------------------
sed -e "s/@VERSION_CODE@/$VCODE/" -e "s/@VERSION_NAME@/$VERSION/" android/AndroidManifest.xml > "$W/AndroidManifest.xml"
rm -rf "$W/res.zip"; "$BT/aapt2" compile --dir android/res -o "$W/res.zip"
"$BT/aapt2" link -o "$W/base.apk" -I "$JAR" --manifest "$W/AndroidManifest.xml" -A "$A" "$W/res.zip" \
  --min-sdk-version $API --target-sdk-version 34 --version-code $VCODE --version-name "$VERSION" -0 ogg -0 png -0 jpg
cp "$W/dex/classes.dex" "$W/apk/"
( cd "$W/apk" && zip -qr ../base.apk classes.dex lib )
"$BT/zipalign" -f -p 4 "$W/base.apk" "$W/aligned.apk"
KS=${DRCREEP_KEYSTORE:-$HOME/.drcreep-android.keystore}
if [ ! -f "$KS" ]; then
  keytool -genkeypair -keystore "$KS" -storepass drcreep -keypass drcreep -alias drcreep \
    -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Dr Creep HD" > /dev/null 2>&1
fi
mkdir -p "$(dirname "$OUT")"
"$BT/apksigner" sign --ks "$KS" --ks-pass pass:drcreep --ks-key-alias drcreep --out "$OUT" "$W/aligned.apk"
"$BT/apksigner" verify "$OUT"
echo "Created $OUT ($(du -h "$OUT" | cut -f1), version $VERSION)"
