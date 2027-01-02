import sys,subprocess,numpy as np,os
for f in sys.argv[1:]:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    if len(x)<1600: print(f,'short'); continue
    h=320; e=np.sqrt(np.array([np.mean(x[i:i+h]**2) for i in range(0,len(x)-h,h)])+1e-12); e=np.convolve(e,[.25,.5,.25],'same'); p=int(e.argmax()); on=np.where(e>e.max()*.1)[0]
    bars=''.join(' .:-=+*#%@'[min(9,int(9.99*(v/e.max())**.6))] for v in np.interp(np.linspace(0,len(e)-1,50),np.arange(len(e)),e))
    s=x[max(0,int(p*h-3200)):int(p*h+3200)]; sp=abs(np.fft.rfft(s))**2; fr=np.fft.rfftfreq(len(s),1/16000)
    print(f'{os.path.basename(f)[:44]:44s} len {len(x)/16000:5.2f} peak@{p*.02:5.2f} loud {on[0]*.02:.2f}-{on[-1]*.02:.2f} {(sp*fr).sum()/sp.sum():5.0f}Hz |{bars}|')
