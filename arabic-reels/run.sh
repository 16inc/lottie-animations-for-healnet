# the three reels, in short pieces: bash run.sh [workers]
P=/tmp/claude-0/s/795634908458/scratchpad; cd $P/ar/reel; export DIST=dist_r MOST=24; mkdir -p $P/old/rparts out
for b in out/*.busy; do [ -d "$b" ] && rmdir "$b"; done; for f in out/*.part.mp4; do [ -f "$f" ] && mv "$f" $P/old/rparts/$(date +%s)_$(basename $f); done
J="$(node -e 'const o=[]; const add=(n,b,s=48)=>{for(let a=0;a<b;a+=s)o.push(`${n}:${a}:${Math.min(b,a+s)}`)}; add("dot",786); add("night",912); add("secs",894); console.log(o.join(" "))')"
for i in $(seq ${1:-1}); do nice -n ${2:-19} node final.cjs 1080 1920 out "$J" & sleep 2; done; wait; ls out/*.mp4 | wc -l
