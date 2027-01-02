# the gameplay act at full quality, in pieces that can be picked up again
P=/tmp/claude-0/s/795634908458/scratchpad/tr; cd $P; mkdir -p gfull
one(){ o=gfull/g_$1_$2.mp4; [ -f $o ] && return; s=$(date +%s); nice -n 12 python3 game.py plan.json gfull/part_$1_$2.mp4 $1 $2 >/dev/null 2>gfull/$1.log && mv gfull/part_$1_$2.mp4 $o && echo $o $(( $(date +%s)-s ))s; }
export -f one; printf '%s\n' "0 4.2" "4.2 8.4" "8.4 12.6" "12.6 16.8" "16.8 21" "21 25.2" "25.2 29.4" "29.4 33.6" "33.6 37.8" "37.8 42" "42 46.2" "46.2 50.4" | xargs -P 2 -L 1 bash -c 'one $0 $1'; echo done; ls gfull
