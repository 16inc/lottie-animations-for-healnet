# bash enc.sh <folder with all.mkv and sfx.wav>
cd $1; mkdir -p p1 p2; C="-pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -movflags +faststart"; F="scale=out_color_matrix=bt709:out_range=tv"
two() { ffmpeg -y -v error -i all.mkv -vf $F -c:v libx264 -preset medium -b:v $2 -pass 1 -passlogfile $1/x $C -an -f null - && ffmpeg -y -v error -i all.mkv -i sfx.wav -vf $F -c:v libx264 -preset medium -b:v $2 -maxrate $3 -bufsize $4 -pass 2 -passlogfile $1/x $C -c:a aac -b:a $5 -shortest $6; }
two p1 10000k 16000k 20000k 256k big.mp4 & two p2 $2 7000k 9000k 128k small.mp4 & wait; echo ENC DONE
