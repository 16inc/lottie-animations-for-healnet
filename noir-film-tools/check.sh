# join the pieces of every shot that is whole; say what is missing: bash check.sh
cd /tmp/claude-0/s/795634908458/scratchpad/tr/film; mkdir -p whole; python3 - <<'PY'
import glob,re,subprocess,os
L=dict(ident=720,enter=432,peek=288,street=288,drawer=288,file=1440,think1=144,think2=144,board=432,dive=288,home=576,live=288,wide=288,out=576,end=576)
for s,n in L.items():
    P=sorted((int(a),int(b),f) for f in glob.glob(f'final/{s}_*.mp4') if 'part' not in f for a,b in [re.search(r'_(\d+)_(\d+)\.mp4',f).groups()]); at=0; use=[]
    for a,b,f in P:
        if a==at: use.append(f); at=b
    if at<n: print(f'{s}: {at}/{n}'); continue
    if os.path.exists(f'whole/{s}.mp4'): print(s,'whole'); continue
    open(f'whole/{s}.txt','w').write(''.join(f"file '../{f}'\n" for f in use)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'whole/{s}.txt','-c','copy',f'whole/{s}.mp4'],check=True)
    c=subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f'whole/{s}.mp4'],capture_output=True,text=True).stdout.strip(); print(s,'joined',c,'of',n)
PY
