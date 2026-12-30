import sys,subprocess,numpy as np,cv2
f=sys.argv[1]; W,H=960,540; p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',f,'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); n=W*H*3; prev=first=None; d=[]; bl=[]; keep={}
i=0
while True:
    b=p.stdout.read(n)
    if len(b)<n: break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.int16)
    if prev is None: first=a
    else:
        e=np.abs(a-prev); d.append(e.mean()); bl.append(e.max())
    if i%120==60: keep[i]=a.astype(np.uint8)
    prev=a; i+=1
d=np.array(d); L=np.abs(first-prev).mean(); print(f,'frames',i,'| typical step',d.mean().round(3),'median',np.median(d).round(3),'max',d.max().round(3),'at',int(d.argmax()),'| last->first',L.round(3),'| near-frozen steps',int((d<.005).sum())); print(' brightness first/last',first.mean().round(2),prev.mean().round(2))
if '4k' in f: K=list(keep.values()); cv2.imwrite('t_qc.jpg',np.concatenate([np.concatenate([cv2.resize(k,(640,360),interpolation=cv2.INTER_AREA) for k in K[r*3:r*3+3]],1) for r in range(4)],0))
