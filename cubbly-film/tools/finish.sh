#!/bin/bash
# the whole film from finished frames:  LAYERS= COMPS= finish.sh <out dir>     two halves encoded side by side, joined without re-encoding, then the sound
set -e; O=$1; cd "$(dirname "$0")/.."; mkdir -p $O; T=$(python3 -c "import sys;sys.path.insert(0,'tools');from edl import TOTAL;print(TOTAL)"); H=$((T/2))
python3 tools/cut.py $O/a.mp4 0 $H & A=$!; python3 tools/cut.py $O/b.mp4 $H $T & B=$!; wait $A; wait $B
printf "file 'a.mp4'\nfile 'b.mp4'\n" > $O/list.txt; ffmpeg -y -v error -f concat -safe 0 -i $O/list.txt -c copy $O/picture.mp4
python3 tools/sound.py $O/snd | tail -1
ffmpeg -y -v error -i $O/picture.mp4 -i $O/snd/sfx.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart $O/cubbly-film-1080p60.mp4
ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration -of csv=p=0 $O/cubbly-film-1080p60.mp4
