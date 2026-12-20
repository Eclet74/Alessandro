#!/bin/bash
# tour.sh <gamedir> <prefix> : visita le schermate principali e salva screenshot <prefix>_<nome>.png
S=/tmp/claude-0/s/918013351259/scratchpad
X="env -i PATH=/usr/bin:/bin DISPLAY=:99 xdotool"
clk(){ $X mousemove $1 $2; sleep 0.6; $X mousedown 1; sleep 0.25; $X mouseup 1; }
shot(){ env -i PATH=/usr/bin:/bin DISPLAY=:99 import -window root -crop 640x480+0+0 "$2_$1.png"; }
PRE="$2"; GD="$1"
pkill -f millennium.exe; pkill -f 'explorer /desktop'; sleep 2
$S/tools/run.sh "$GD"; sleep 30
clk 320 240; sleep 9; shot intro "$PRE"; $X key space; sleep 7; shot menu "$PRE"
clk 320 287; sleep 10; $X mousemove 630 470; sleep 1; shot base "$PRE"
while read n x y; do
  clk 77 18; sleep 3; clk $x $y; sleep 5; $X mousemove 630 470; sleep 1; shot $n "$PRE"
done <<'L'
habitat 385 95
energy 255 95
research 190 190
production 450 190
resources 255 290
L
clk 77 18; sleep 3; clk 385 290; sleep 8; shot defense "$PRE"
