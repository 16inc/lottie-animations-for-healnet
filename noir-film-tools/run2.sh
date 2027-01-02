# the rest of the film from the frozen final build: tidy what the last run left half done, then four workers
P=/tmp/claude-0/s/795634908458/scratchpad; cd $P/tr/film; export DIST=dist_h; mkdir -p $P/old/parts
for b in final/*.busy; do [ -d "$b" ] && rmdir "$b"; done; for f in final/*.part.mp4; do [ -f "$f" ] && mv "$f" $P/old/parts/$(date +%s)_$(basename $f); done
J="$(cat jobs1.txt | tr '\n' ' ') $(node -e 'const o=[];for(let a=0;a<1440;a+=144)o.push(`file:${a}:${a+144}`);for(let a=0;a<432;a+=144)o.push(`board:${a}:${a+144}`);o.push("live:0:144","live:144:288","wide:0:144","wide:144:288");console.log(o.join(" "))')"
for i in 1 2 3 4; do nice -n 10 node final.cjs 1920 1080 final "$J" & sleep 2; done; wait; ls final/*.mp4 | wc -l
