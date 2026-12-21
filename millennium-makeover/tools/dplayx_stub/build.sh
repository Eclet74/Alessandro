#!/bin/bash
# compila dplayx.dll (32 bit) con MinGW: apt-get install gcc-mingw-w64-i686
cd "$(dirname "$0")" && i686-w64-mingw32-gcc -shared -O2 -s -o dplayx.dll dplayx_stub.c dplayx.def -Wl,--kill-at -static-libgcc && echo dplayx.dll
