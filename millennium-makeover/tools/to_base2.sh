#!/bin/bash
# restart game in $1 and go to the moon base screen, screenshot to $2
S=/tmp/claude-0/s/918013351259/scratchpad
X="env -i PATH=/usr/bin:/bin DISPLAY=:99 xdotool"
pkill -f millennium.exe; pkill -f 'explorer /desktop'; sleep 2
$S/tools/run.sh "$1"; sleep 30
$X mousemove 320 240 click 1; sleep 8; $X key space; sleep 8
$X mousemove ${EASYX:-320} 287 click 1; sleep 10; $X mousemove 630 470; sleep 2
env -i PATH=/usr/bin:/bin DISPLAY=:99 import -window root -crop 640x480+0+0 "$2"
