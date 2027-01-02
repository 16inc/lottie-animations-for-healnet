"""Where the sounds are inside each recording."""
import sys,subprocess,numpy as np,glob,os
for f in sorted(sys.argv[1:]):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    if not len(x): print(f,'EMPTY'); continue
    h=160; e=np.sqrt(np.array([np.mean(x[i:i+h]**2) for i in range(0,len(x)-h,h)])+1e-12); d=20*np.log10(e/e.max()+1e-5); on=[]; last=-99
    for i in range(1,len(d)):
        if d[i]>-22 and d[i]-d[max(0,i-4):i].min()>9 and i-last>8: p=i+int(np.argmax(d[i:i+8])); on.append(f'{i/100:.2f}({d[p]:.0f})'); last=i
    sp=np.abs(np.fft.rfft(x[:16000*6]))**2; fr=np.fft.rfftfreq(min(len(x),96000),1/16000); cen=(sp*fr).sum()/sp.sum()
    act=np.where(d>-30)[0]; print(f'{os.path.basename(f)[:-4]:14s} len {len(x)/16000:5.2f} active {act[0]/100:.2f}-{act[-1]/100:.2f} peak {20*np.log10(abs(x).max()):5.1f}dB centre {cen:5.0f}Hz  ',' '.join(on[:16]))
