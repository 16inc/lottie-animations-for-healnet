# one reel, picture and sound together: bash join.sh dot frames
cd /tmp/claude-0/s/795634908458/scratchpad/ar; n=$1; O=/home/user/arabic-reels; mkdir -p $O; python3 - $n $2 <<'PY'
import glob,re,sys; n,N=sys.argv[1],int(sys.argv[2]); at=0; u=[]
for a,b,f in sorted((int(a),int(b),f) for f in glob.glob(f'reel/out/{n}_*.mp4') if 'part' not in f for a,b in [re.search(r'_(\d+)_(\d+)\.mp4',f).groups()]):
    if a==at: u.append(f); at=b
assert at>=N,(n,at,N); open(f'reel/out/{n}.txt','w').write(''.join(f"file '{f.split('/')[-1]}'\n" for f in u))
PY
[ $? = 0 ] || exit 1
ffmpeg -v error -y -f concat -safe 0 -i reel/out/$n.txt -i mix/$n.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest $O/$3.mp4
ffprobe -v error -count_packets -show_entries stream=codec_type,width,height,nb_read_packets,duration -of csv=p=0 $O/$3.mp4
