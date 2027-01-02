"""how each sound sits against the music at its moment: hear.py folder"""
import sys,json,subprocess,numpy as np; from scipy.signal import butter,sosfilt
d=sys.argv[1]; SR=48000; R=lambda f: np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',d+'/'+f,'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
m,s=R('music.wav'),R('sfx.wav'); k=lambda x: sosfilt(butter(1,1500,'hp',fs=SR,output='sos'),x)*.8+sosfilt(butter(2,80,'hp',fs=SR,output='sos'),x)
m,s=k(m),k(s); e=lambda x,t: 10*np.log10(max(1e-9,max(np.mean(x[int((t+o)*SR):int((t+o+.1)*SR)]**2) for o in (-.05,0,.05,.1) if 0<=int((t+o)*SR)<len(x)-4800)))
L=json.load(open(d+'/log.json')); v=[(t,round(e(s,t)-e(m,t)),f) for t,f,_ in L]
import collections; print('quiet under the music (<-16 dB):',[(t,x,f[:22]) for t,x,f in v if x<-16]); print('louder than the music (>+6 dB):',[(t,x,f[:22]) for t,x,f in v if x>6]); print('median',np.median([x for _,x,_ in v]))
