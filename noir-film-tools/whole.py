"""the finished film: python3 whole.py out.mp4 mix.wav   (shots in whole/, gameplay in ../gfull/game.mp4)"""
import subprocess,sys,json
out,mix=sys.argv[1:3]; E=json.loads(subprocess.check_output(['node','-e','console.log(JSON.stringify(require("./edl.cjs").ALL))'])); inp=[]; f=''; B=10
def src(s): return '../gfull/game.mp4' if s=='game' else f'whole/{s}.mp4'
n=0; parts=[]
for i,(s,a,b) in enumerate(E):
    nxt=E[i+1][0] if i+1<len(E) else None; A,Z=round(a*60),round(b*60); inp+=['-i',src(s)]; k=n; n+=1
    base=f'[{k}:v]trim=start_frame={A}:end_frame={Z},setpts=PTS-STARTPTS,fps=60,format=yuv420p,setsar=1'
    if (s,nxt) in (('live','game'),('game','wide')):   # the next shot's first picture comes up through the last few frames
        inp+=['-i',src(nxt)]; j=n; n+=1; L=Z-A
        f+=base+f'[m{k}];[{j}:v]trim=start_frame=0:end_frame=1,setpts=PTS-STARTPTS,fps=60,format=yuva420p,setsar=1,tpad=stop_mode=clone:stop={B},fade=t=in:st=0:d={B/60:.5f}:alpha=1,setpts=PTS+{(L-B)/60:.5f}/TB[q{k}];[m{k}][q{k}]overlay=eof_action=pass:format=auto,format=yuv420p,trim=end_frame={L},setpts=PTS-STARTPTS[v{k}];'
    else: f+=base+f'[v{k}];'
    parts.append(f'[v{k}]')
f+=''.join(parts)+f'concat=n={len(parts)}:v=1:a=0,tpad=stop_mode=clone:stop_duration=1.2[v]'
subprocess.run(['ffmpeg','-v','error','-stats','-y',*inp,'-i',mix,'-filter_complex',f,'-map','[v]','-map',f'{n}:a','-c:v','libx264','-preset','slow','-crf','14','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',out],check=True)
