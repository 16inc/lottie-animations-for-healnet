import sys,numpy as np,wave
from numpy.fft import rfft
w=wave.open(sys.argv[1]); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).mean(1)/32768
H=441;N=2048; win=np.hanning(N); F=np.array([np.abs(rfft(win*x[i:i+N])) for i in range(0,len(x)-N,H)]); L=np.log1p(30*F); fl=np.maximum(0,np.diff(L,axis=0)); f=np.arange(F.shape[1])*sr/N
on=fl.sum(1); on=on-np.convolve(on,np.ones(40)/40,'same'); on=np.maximum(on,0); t=(np.arange(len(on))+1)*H/sr+N/2/sr
best=[]
for bpm in np.arange(70,140,0.05):
    per=60/bpm; z=np.sum(on*np.exp(2j*np.pi*t/per))+0.5*np.sum(on*np.exp(4j*np.pi*t/per)*1); best.append((abs(np.sum(on*np.exp(-2j*np.pi*t/per))),bpm,np.angle(np.sum(on*np.exp(-2j*np.pi*t/per)))))
for a,b,ph in sorted(best,reverse=True)[:1]+sorted([q for q in best if 96<q[1]<104],reverse=True)[:2]: print('bpm %.2f strength %.0f first beat %.3f'%(b,a,(-ph/(2*np.pi)*60/b)%(60/b)))
# energy per 2.4 s in bands
for s in np.arange(0,len(x)/sr,2.4):
    k=(t>=s)&(t<s+2.4); e=F[:-1][k]; b=lambda a,c: 20*np.log10(1e-6+np.sqrt((e[:,(f>=a)&(f<c)]**2).mean()))
    print('%5.1f  low %5.1f  mid %5.1f  high %5.1f  air %5.1f'%(s,b(40,200),b(200,1500),b(1500,6000),b(6000,16000)))
