#!/bin/bash
X="env -i PATH=/usr/bin:/bin DISPLAY=:99 xdotool"
$X mousemove $1 $2; sleep .3; $X mousedown 1; sleep .25; $X mouseup 1; sleep ${3:-3}
