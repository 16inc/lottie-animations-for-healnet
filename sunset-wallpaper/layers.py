import sys,os,cv2,numpy as np
OW=int(sys.argv[1]); OH=OW*9//16; s=OW/1672; H0,W0=941,1672; os.makedirs(f'L{OW}',exist_ok=True); full=(OW,int(round(H0*s)))
def big(nm):
    b=cv2.resize(cv2.imread(nm+'.png'),(W0*4,H0*4),interpolation=cv2.INTER_CUBIC)
    for y in range(0,H0,160):
        for x in range(0,W0,160):
            f=f'up/{nm}_{y}_{x}.png'; t=cv2.imread(f) if os.path.exists(f) else None
            if t is not None: h,w=t.shape[:2]; b[y*4:y*4+h,x*4:x*4+w]=cv2.addWeighted(t,.78,b[y*4:y*4+h,x*4:x*4+w],.22,0)
    return cv2.resize(b,full,interpolation=cv2.INTER_AREA)[:OH].astype(np.float32)
U=big('p1'); S=big('sky1'); mv=np.roll(S,-int(58*s),1); cm_=np.zeros((OH,OW),np.float32); cv2.ellipse(cm_,(int(816*s),int(66*s)),(int(30*s),int(20*s)),0,0,360,1,-1); cm_=cv2.GaussianBlur(cm_,(0,0),5*s)[...,None]; S=S*(1-cm_)+mv*cm_; kk=int(9.5*s)|1; md=cv2.medianBlur(S.clip(0,255).astype(np.uint8),kk).astype(np.float32); sp=(np.abs(S-md).max(2)>17).astype(np.uint8)*255; big_=cv2.morphologyEx(sp,cv2.MORPH_OPEN,np.ones((int(3.4*s),int(3.4*s)),np.uint8)); sp[cv2.dilate(big_,np.ones((int(6*s),)*2,np.uint8))>0]=0; sp=cv2.GaussianBlur(cv2.dilate(sp,np.ones((int(2.2*s)|1,)*2,np.uint8)).astype(np.float32)/255,(0,0),.7*s)[...,None]; print('specks',round(float(sp.mean())*100,2),'%'); S=S*(1-sp)+md*sp; lum=lambda a:a@np.array([.114,.587,.299],np.float32)
def pm(p,blur=0):
    m=np.zeros((OH,OW),np.uint8); cv2.fillPoly(m,[np.round(np.array(p)*s).astype(np.int32)],255,cv2.LINE_AA); m=m.astype(np.float32)/255; return cv2.GaussianBlur(m,(0,0),blur*s) if blur else m
x0_=np.arange(OW,dtype=np.float32)[None]/s; ss=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
g=cv2.imread('m_fg.png',0); st=cv2.imread('m_star.png',0); src=cv2.imread('src.png')
# region where foreground can be
g2=g.copy(); cv2.circle(g2,(1457,88),70,0,-1); g2[(st>0)&(np.arange(H0)[:,None]<340)&(np.arange(W0)[None]>400)]=0; cv2.line(g2,(655,160),(850,72),0,15); cv2.fillPoly(g2,[np.array([(560,0),(838,0),(838,60),(800,100),(740,76),(640,46),(560,60)])],255); cv2.rectangle(g2,(1018,625),(1335,800),255,-1)
reg=cv2.GaussianBlur(cv2.resize(cv2.dilate(g2,np.ones((5,5),np.uint8)),full,interpolation=cv2.INTER_LINEAR)[:OH].astype(np.float32)/255,(0,0),1.5*s)
solid=pm([(0,500),(20,498),(150,530),(165,545),(300,541),(318,565),(368,640),(362,662),(410,664),(552,663),(592,722),(640,745),(735,745),(860,745),(1000,745),(1060,752),(1385,752),(1395,700),(1430,694),(1540,694),(1600,672),(1672,690),(1672,941),(0,941)],.5)
r=lum(U)/(lum(S)+4); a=ss((.86-r)/.42); d=np.linalg.norm(U-S,axis=2); up=np.zeros((OH,OW),np.float32); up[:int(130*s)]=1; up=cv2.GaussianBlur(up,(0,0),12*s); lampbox=np.maximum(pm([(1348,366),(1366,358),(1396,358),(1412,370),(1442,370),(1442,384),(1412,383),(1397,388),(1380,391.5),(1363,388),(1348,383)],.7),pm([(918,670),(954,670),(954,683),(918,683)],.7))
a=np.maximum(a,ss((d-16)/26)*np.maximum(up*pm([(330,0),(850,0),(850,130),(330,130)],4),lampbox)); a=np.maximum(a*reg,solid); zone=pm([(1330,300),(1490,300),(1499,330),(1499,474),(1330,474)],.6); zone=np.maximum(zone,pm([(1488,300),(1504,300),(1520,311),(1521,325),(1497,337)],.6)); allow=np.maximum(lampbox*(ss((x0_-1330)/4)),pm([(1435.5,341),(1449.6,341),(1451.4,372),(1457,376),(1457,398),(1472,482),(1449,482),(1441,398),(1437,392)],.35)); a=np.clip(a*(1-zone*(1-allow)),0,1); ln=np.zeros((OH,OW),np.uint8); cv2.line(ln,(int(655*s),int(158*s)),(int(852*s),int(74*s)),255,int(9*s)); a*=1-cv2.GaussianBlur(ln.astype(np.float32)/255,(0,0),1.2*s); a[:int(200*s),int(837*s):int(1300*s)]=0; a[a<.02]=0
F=np.clip(U-(1-a[...,None])*S,0,255)*np.clip(a*9,0,1)[...,None]; br=pm([(0,0),(845,0),(845,118),(560,128),(400,215),(305,290),(280,365),(150,425),(0,425)],3)
np.save(f'L{OW}/sky.npy',S.astype(np.float32)); np.save(f'L{OW}/mid.npy',np.dstack([F,a*255])*(1-br)[...,None]); np.save(f'L{OW}/branch.npy',(np.dstack([F,a*255])*br[...,None])[:int(470*s),:int(900*s)])
cm=np.zeros((OH,OW),np.float32); cv2.circle(cm,(int(1457*s),int(88*s)),int(47*s),1,-1); cm=cv2.GaussianBlur(cm,(0,0),7*s)[...,None]; mo=np.clip(U-S,0,255)*cm; np.save(f'L{OW}/moon.npy',mo[:int(190*s),int(1350*s):int(1570*s)])
# stars: read from the picture
L=lum(src.astype(np.float32)); pk=L-cv2.GaussianBlur(L,(0,0),4); mx=cv2.dilate(pk,np.ones((7,7),np.uint8)); ok=(pk==mx)&(pk>7)&(g2==0); ok[340:]=0; yy,xx=np.nonzero(ok); her=cv2.imread('m_her.png',0); L2=[]
for y,x in zip(yy,xx):
    if her[y,x] or np.hypot(x-1457,y-88)<60 or abs((y-154)+(x-668)*.407)<9 and 640<x<900: continue
    if S[int(y*s),int(x*s)].mean()>92: continue
    L2.append((x,y,pk[y,x]))
rng=np.random.default_rng(4)
for _ in range(26): L2.append((rng.uniform(1070,1300),rng.uniform(8,215)**1.0,rng.choice([9,12,16,26,60],p=[.35,.3,.2,.1,.05])))
np.save(f'L{OW}/stars.npy',np.array(L2,np.float32)); print('stars',len(L2),'bright',sum(l[2]>60 for l in L2))
np.save(f'L{OW}/alpha.npy',a)
t=np.dstack([a*255]*3); mag=np.array([200,60,220],np.float32); c=F+(1-a[...,None])*mag; cv2.imwrite(f't_a{OW}.jpg',cv2.resize(c,(1672,941),interpolation=cv2.INTER_AREA))
