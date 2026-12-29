#!/bin/bash
# draws whole scenes, two at a time:  draw.sh <layers dir> "<scene> <from> <to>" ...
O=$1; shift; cd "$(dirname "$0")/.."; export O
one() { set -- $1; node tools/shoot.cjs $1 $O/$1 $2 $3 2>&1 | grep -E "ERR|clip|frames|rror"; }; export -f one
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'one "{}"'; echo DRAWN
