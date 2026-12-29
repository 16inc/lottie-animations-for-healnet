#!/bin/bash
# the site's copies:  web.sh <film.mp4> <out dir>     webm and mp4 with sound, and a poster
F=$1; O=$2; mkdir -p $O
ffmpeg -y -v error -i $F -vf scale=1600:-2:flags=lanczos -c:v libsvtav1 -preset 6 -crf 36 -g 240 -pix_fmt yuv420p10le -c:a libopus -b:a 112k $O/hero-film.webm &
ffmpeg -y -v error -i $F -vf scale=1600:-2:flags=lanczos -c:v libx264 -preset slow -crf 24 -profile:v high -pix_fmt yuv420p -g 240 -c:a aac -b:a 128k -movflags +faststart $O/hero-film.mp4 & wait
ls -la $O
