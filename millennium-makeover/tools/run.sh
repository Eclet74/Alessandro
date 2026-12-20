#!/bin/bash
# usage: run.sh <gamedir>
S=/tmp/claude-0/s/918013351259/scratchpad
pgrep -f "Xvfb :99" >/dev/null || (env -i PATH=/usr/bin:/bin Xvfb :99 -screen 0 1024x768x24 >/dev/null 2>&1 &)
sleep 2
cd "$1" && env -i HOME=/root PATH=/usr/bin:/bin DISPLAY=:99 WINEPREFIX=$S/wineprefix WINEDEBUG=-all nohup /usr/lib/wine/wine64 explorer /desktop=Mill,640x480 millennium.exe > $S/game.log 2>&1 &
