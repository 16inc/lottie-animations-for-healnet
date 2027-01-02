"""music, sound effects and the mix for the cut: python3 build.py <edl name> <folder>"""
import sys,json,subprocess,numpy as np,score,sfx,os
SR=48000; SFXUP=8; name,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
E=json.loads(subprocess.check_output(['node','-e','const e=require("/tmp/claude-0/s/795634908458/scratchpad/tr/film/edl.cjs");console.log(JSON.stringify([e[process.argv[1]],e.cues(e[process.argv[1]])]))',name])); cut,(cues,tail)=E; L=sum(b-a for _,a,b in cut)+tail
T=sfx.Track(cut,L); sfx.detective(T); sfx.room(T); 
if hasattr(sfx,'game'): sfx.game(T)
sfx.out(T); M=score.score(cues,L); S=T.MIX*10**(SFXUP/20)
pk=lambda x:20*np.log10(abs(x).max()+1e-9)
g=10**((-14.5-score.lufs(M+S))/20); M=M*g; S=S*g; mix=M+S
def limit(x,c=.84):
    env=np.maximum(1,abs(x).max(1)/c); n=int(.004*SR); from_=np.lib.stride_tricks.sliding_window_view(np.pad(env,(n,n),mode='edge'),2*n+1)[:, ::16].max(1) if len(env)<1 else None
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    e=uniform_filter1d(maximum_filter1d(env,2*n+1),2*n+1); return x/np.maximum(e,env)[:,None]
mix=limit(mix); print('length',round(L,2),'music',round(score.lufs(M),1),'sfx',round(score.lufs(S),1),'mix',round(score.lufs(mix),1),'peak',round(pk(mix),1),'sounds',len(T.log),'camera sounds',len(sfx.USED))
score.save(limit(M),out+'/music.wav'); score.save(limit(S),out+'/sfx.wav'); score.save(mix,out+'/mix.wav'); json.dump(sorted(T.log),open(out+'/log.json','w'))
