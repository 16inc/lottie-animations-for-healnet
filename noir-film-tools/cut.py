# put the rough cut together: python3 cut.py out.mp4 W H fps folder
import subprocess,sys,json,re
out,W,H,fps,src=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
edl=json.loads(subprocess.check_output(['node','-e','const e=require("./edl.cjs");console.log(JSON.stringify(e[process.argv[1]||"A"]))',sys.argv[6] if len(sys.argv)>6 else 'A']))
import os
inp=[];f='';n=0
for s,a,b in edl:
    p=f'{src}/{s}.mp4'
    if not os.path.exists(p): print('missing',s); continue
    inp+=['-i',p]; f+=f'[{n}:v]trim=start_frame={round(a*fps)}:end_frame={round(b*fps)},setpts=PTS-STARTPTS,fps={fps}[v{n}];'; n+=1
f+=''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1[v]'
subprocess.check_call(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',f,'-map','[v]','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',out]); print(out,sum(b-a for s,a,b in edl))
