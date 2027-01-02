"""The music stem. python3 score.py out.wav   cues come from cues.json: [file, from bar, bars, film time, level in LUFS, fade in, fade out]"""
import sys,json,wave,subprocess,numpy as np
SR=48000; M='/tmp/claude-0/s/795634908458/scratchpad/tr/music/'
INFO=dict(cozy=(-.02,.60325),night=(.01,.603),detective=(.02,.6),dream=(.02,.6186))   # where beat one is, and how long a beat is
def load(n):
    """every piece at exactly 100 beats a minute, beat one at zero (after 1 s of lead)"""
    off,bt=INFO[n]; r=bt/.6 if n!='dream' else 1.
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',M+n+'.wav','-af',(f'atempo={r:.6f},' if abs(r-1)>1e-4 else '')+f'aresample={SR}','-ac','2','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
    return np.concatenate([np.zeros((SR,2),np.float32),x]),SR+int(round(off/r*SR))
def lufs(x):
    p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode(); return float(p[p.rindex('I:')+2:].split()[0])
def score(cues,length):
    MIX=np.zeros((int(length*SR),2),np.float32); C={}
    for n,b0,bars,at,lv,fi,fo in cues:
        if n not in C: x,o=load(n); C[n]=(x*10**((-17-lufs(x))/20),o)
        x,o=C[n]; a=o+int(b0*2.4*SR); z=min(len(x),a+int((bars*2.4+fo)*SR)); lead=min(a,int(fi*SR)); y=x[a-lead:z].copy()*10**((lv+17)/20)
        k=max(lead,int(.004*SR)); y[:k]*=np.sin(np.linspace(0,np.pi/2,k))[:,None]
        q=min(len(y),int(fo*SR)); 
        if q: y[-q:]*=np.cos(np.linspace(0,np.pi/2,q))[:,None]
        i=int(round(at*SR))-lead
        if i<0: y=y[-i:]; i=0
        e=min(len(MIX),i+len(y)); MIX[i:e]+=y[:e-i]
    return MIX
def save(x,out): subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',out],input=x.astype(np.float32).tobytes(),check=True)
if __name__=='__main__': c=json.load(open(sys.argv[2])); save(score(c['cues'],c['length']),sys.argv[1]); print('music',c['length'])
