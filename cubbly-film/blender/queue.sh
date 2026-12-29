#!/bin/bash
# renders the light passes for every key frame, one at a time:  queue.sh <outdir> <shot>...
O=$1; shift; cd "$(dirname "$0")"
for s in "$@"; do K=$(python3 -c "import json;print(*json.load(open('keys.json'))['$s'])"); for m in sunonly shade; do T=""; for k in $K; do [ -s $O/$s-$m/$(printf %04d $k).exr ] || T="$T $k"; done; [ -n "$T" ] && nice -n 8 python3 $([ $s = H ] && echo "hands.py $m" || echo "desk.py $s $m") $O/$s-$m 1920 1080 ${SPP:-20} $T 2>&1 | grep -E "^done|Error"; done; done; echo QUEUE DONE "$@"
