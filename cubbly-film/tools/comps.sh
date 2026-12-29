#!/bin/bash
# composites 3D shots, N at a time:  LAYERS= KEYS= comps.sh <N> <out dir> "<shot> <from> <to>" ...
N=$1; export O=$2; shift 2; cd "$(dirname "$0")/.."
printf '%s\n' "$@" | xargs -P $N -I{} bash -c 'set -- {}; python3 tools/comp.py $1 $O/$1 $2 $3 2>&1 | grep -E "^[A-Z] [0-9]|rror"'; echo COMPS DONE
