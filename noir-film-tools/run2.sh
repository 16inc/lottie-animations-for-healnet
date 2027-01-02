# the rest of the film from the frozen final build, in short pieces so that stopping never costs much: bash run2.sh [workers]
P=/tmp/claude-0/s/795634908458/scratchpad; cd $P/tr/film; export DIST=dist_h; mkdir -p $P/old/parts
for b in final/*.busy; do [ -d "$b" ] && rmdir "$b"; done; for f in final/*.part.mp4; do [ -f "$f" ] && mv "$f" $P/old/parts/$(date +%s)_$(basename $f); done
J="$(node -e '
const o=[]; const add=(n,a,b,s=48)=>{for(;a<b;a+=s)o.push(`${n}:${a}:${Math.min(b,a+s)}`)};
add("street",0,288); add("think1",0,144); add("think2",0,144); add("drawer",0,288); add("file",0,1440); add("board",0,432); add("end",0,576); add("out",252,576,54); add("home",0,576); add("live",0,288); add("wide",0,288); console.log(o.join(" "))')"
for i in $(seq ${1:-4}); do nice -n 10 node final.cjs 1920 1080 final "$J" & sleep 2; done; wait; ls final/*.mp4 | wc -l
