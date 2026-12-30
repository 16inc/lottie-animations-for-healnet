import cv2,numpy as np; from lama import lama
P=cv2.imread('p0.png'); B=cv2.imread('sky0.png'); H,W=P.shape[:2]
# ---- the sky, second pass
m=np.zeros((H,W),np.uint8); lum=cv2.cvtColor(B,cv2.COLOR_BGR2GRAY)
for p in ([(0,0),(316,0),(316,70),(250,112),(120,112),(0,96)],[(488,52),(552,52),(552,104),(488,104)],[(806,40),(840,40),(840,80),(806,80)]): cv2.fillPoly(m,[np.array(p)],255)
bl=cv2.GaussianBlur(B.astype(np.float32),(0,0),5).mean(2); st=((B.astype(np.float32).mean(2)-bl)>9)&(np.arange(H)[:,None]<330)&(np.arange(W)[None]>540)&(B[...,0]>95); m|=cv2.dilate(st.astype(np.uint8)*255,np.ones((7,7),np.uint8))
B=B.astype(np.float32); lo=np.clip((np.arange(H)-690)/24,0,1)[:,None,None]; ref=B[np.abs(2*690-np.arange(H)).clip(0,H-1)]; B=B*(1-lo)+ref*lo           # below the horizon: what is above it, mirrored
g=np.zeros((H,W),np.float32); cv2.ellipse(g,(520,705),(170,85),0,0,360,1,-1); g=cv2.GaussianBlur(g,(0,0),16)[...,None]; mir=B[:,(2*800-np.arange(W)).clip(0,W-1)]; B=(B*(1-g)+mir*g).clip(0,255).astype(np.uint8)
s=cv2.resize(B,(W//2,H//2),interpolation=cv2.INTER_AREA); ms=(cv2.resize(m,(W//2,H//2),interpolation=cv2.INTER_AREA)>8).astype(np.uint8)*255; a=cv2.resize(lama(s,ms),(W,H),interpolation=cv2.INTER_CUBIC); B=np.where(m[...,None]>0,a,B); cv2.imwrite('sky1.png',B)
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); B=B.astype(np.float32)
c=np.clip((330-X)/60,0,1)*np.clip((125-Y)/45,0,1); c=c[...,None]; mv=np.zeros_like(B); mv[:130,:400]=B[:130,400:800][:,::-1]; mv=cv2.GaussianBlur(mv,(0,0),2.5); B=B*(1-c)+mv*c                       # behind the branch: the sky beside it, mirrored
row=cv2.GaussianBlur(B[:,900:1030].mean(1,keepdims=True),(1,31),0); tex=B[:,850:1050]-cv2.GaussianBlur(B[:,850:1050],(0,0),14)
for cx0,cx1 in ((1085,1672),(0,560)):
    g=np.clip((X-cx0)/50 if cx0 else (cx1-X)/50,0,1)*np.clip((Y-622)/30,0,1)*np.clip((790-Y)/20,0,1); g=g[...,None]; t=np.tile(np.concatenate([tex,tex[:,::-1]],1),(1,5,1))[:,:W]; B=B*(1-g)+(row*np.array([.8,.9,.97])+t*.5)*g
B=B.clip(0,255); cv2.imwrite('sky1.png',B.astype(np.uint8))
Q=P.astype(np.float32); rng=np.random.default_rng(7); hole=cv2.imread('m_her.png',0)
def put(img,al): 
    global Q; Q=Q*(1-al[...,None])+img*al[...,None]
def soft(p,s): m=np.zeros((H*2,W*2),np.uint8); cv2.fillPoly(m,[(np.array(p)*2).astype(np.int32)],255,cv2.LINE_AA); return cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),s)
# 1 bare sky where the smudge was
inn=cv2.GaussianBlur((cv2.dilate(hole,np.ones((3,3),np.uint8))>0).astype(np.float32),(0,0),1.2); band=np.clip((Y-560)/20,0,1)*np.clip((766-Y)/8,0,1); extra=soft([(1030,672),(1080,672),(1080,720),(1036,706)],2); put(B,np.maximum(inn*band*(X>1000),0))
# 2 the ground: road first, then verge, kerb, hedges, a house
kx=np.linspace(1036,1290,60); t=(kx-1036)/254; kt=816+9*t+1.5*t*t; kb=821.2+15.5*t+6.4*t*t
rd=soft([(1036,822)]+list(zip(kx,kb+1))+[(1290,862),(1036,850)],2.0); sh=np.zeros_like(Q); sh[:-16]=Q[16:]; sh=cv2.GaussianBlur(sh,(0,0),2.2); up=np.clip((862-Y)/26,0,1); put(sh,rd*up*np.clip((X-1040)/40,0,1)*np.clip((1296-X)/30,0,1))
ex=np.clip((X-1040)/22,0,1)*np.clip((1292-X)/10,0,1); put(np.array([6,8,15],np.float32),soft([(1036,768),(1290,768)]+list(zip(kx[::-1],kb[::-1])),.8)*ex); gm=soft(list(zip(kx,kt-1.0))+list(zip(kx[::-1],kb[::-1])),1.0)*ex; gt=np.clip((X-1036)/254,0,1)[...,None]; gr=np.array([20,22,34],np.float32)*(1-gt)+np.array([16,33,54],np.float32)*gt; gr=gr*(1+.22*cv2.GaussianBlur(rng.standard_normal((H,W)).astype(np.float32),(0,0),.9)[...,None]*1.6); put(gr,gm)
for dy,al,cl,cr in ((0,.95,(70,72,112),(78,112,172)),(1.6,.7,(34,30,42),(40,48,74))):
    m=np.zeros((H*4,W*4),np.uint8)
    for i in range(59): cv2.line(m,(int(kx[i]*4),int((kb[i]+dy)*4)),(int(kx[i+1]*4),int((kb[i+1]+dy)*4)),255,int(2+7*t[i]),cv2.LINE_AA)
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255; put(np.array(cl,np.float32)*(1-gt)+np.array(cr,np.float32)*gt,m*al*np.clip((X-1036)/60,.0,1)*np.clip((1290-X)/8,0,1))
hs=P[766:819,806:912][:,::-1].astype(np.float32); hh,hw=hs.shape[:2]; e=np.minimum(1,np.minimum(np.arange(hw),np.arange(hw)[::-1])/5)[None]*np.minimum(1,np.arange(hh)[::-1]/2+.2)[:,None]
im=np.zeros_like(Q); al=np.zeros((H,W),np.float32); im[766:819,1046:1046+hw]=hs*.92; al[766:819,1046:1046+hw]=e; put(im,al)
hd=P[770:828,1291:1386][:,::-1].astype(np.float32); hh,hw=hd.shape[:2]; im=np.zeros_like(Q); al=np.zeros((H,W),np.float32); im[769:769+hh,1290-hw:1290]=hd; al[769:769+hh,1290-hw:1290]=np.minimum(1,np.arange(hw)/14)[None]*np.minimum(1,np.arange(hh)[::-1]/3)[:,None]; put(im,al)
# 3 treetops, leaf by leaf (drawn 4x, scaled down)
K=4; ox,oy=980,560; cw,ch=400,270
def tree(cx,top,base,wid,dens,dark):
    m=np.zeros((ch*K,cw*K),np.uint8); hi=np.zeros_like(m); hgt=base-top; tr=lambda x,y:(int((x-ox)*K),int((y-oy)*K))
    cv2.line(m,tr(cx,base+22),tr(cx+1,base-hgt*.3),255,int(5*K*wid/110)); cl=[]
    for i in range(int(26*dens)):
        u=((i+rng.random())/int(26*dens))**.85; y=top+hgt*(.05+.87*u); half=wid*.5*np.sin(np.pi*min(1,.10+.66*u))**.75; x=cx+rng.uniform(-1,1)*half; r=wid*rng.uniform(.085,.135)*(.8+.45*u); cl.append((x,y,r)); cv2.line(m,tr(x,y),tr(cx+(x-cx)*.35,min(base,y+hgt*.32)),255,int(1.2*K))
    for x,y,r in cl:
        cv2.ellipse(m,tr(x,y),(int(r*K*.78),int(r*K*.62)),rng.uniform(-20,20),0,360,255,-1)
        for _ in range(int(95*dens)):
            q=r*(.35+.95*rng.random()**.6); th=rng.uniform(0,2*np.pi); lx,ly=x+q*np.cos(th)*1.15,y+q*np.sin(th)*.9; s=rng.uniform(.9,1.9); an=rng.uniform(0,180); cv2.ellipse(m,tr(lx,ly),(int(s*K),max(1,int(s*K*.5))),an,0,360,255,-1,cv2.LINE_AA)
            if rng.random()<.05: cv2.ellipse(hi,tr(lx,ly),(int(s*K*.8),max(1,int(s*K*.4))),an,0,360,int(rng.uniform(30,170)),-1,cv2.LINE_AA)
    core=[(cx+wid*.5*np.sin(np.pi*min(1,.16+.62*u))**.8*.74*sg,top+hgt*(.46+.50*u)) for sg,us in ((-1,np.linspace(.0,1,12)),(1,np.linspace(1,.0,12))) for u in us]; cv2.fillPoly(m,[np.array([tr(*p) for p in core])],255)
    m=cv2.resize(m,(cw,ch),interpolation=cv2.INTER_AREA).astype(np.float32)/255; hi=cv2.resize(hi,(cw,ch),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    n=cv2.GaussianBlur(rng.standard_normal((ch,cw)).astype(np.float32),(0,0),1.6)*2.6; col=np.array(dark,np.float32)*(1+.28*n[...,None]).clip(.5,1.7); col=col+hi[...,None]*np.array([10,34,66],np.float32); col=col.clip(0,255)
    im=np.zeros_like(Q); al=np.zeros((H,W),np.float32); im[oy:oy+ch,ox:ox+cw]=col; al[oy:oy+ch,ox:ox+cw]=m; put(im,al)
tree(1120,690,776,104,1.1,(8,11,22)); tree(1236,676,778,112,1.1,(8,10,21))
tree(1058,700,780,92,1.0,(6,9,18)); tree(1176,664,782,122,1.25,(6,8,17)); tree(1296,640,786,118,1.25,(5,7,16)); tree(1066,716,784,74,1.4,(6,9,18)); tree(1322,668,788,84,1.4,(5,7,16)); tree(1214,694,784,80,1.4,(5,7,16))
Q=Q.clip(0,255).astype(np.uint8); cv2.imwrite('p1.png',Q)
cv2.imwrite('t_tr.jpg',np.concatenate([cv2.resize(P[540:860,840:1440],None,fx=2,fy=2),cv2.resize(Q[540:860,840:1440],None,fx=2,fy=2)],0)); cv2.imwrite('t_s1.jpg',cv2.resize(B.astype(np.uint8),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))

v=Q[560:860,1000:1420]; cv2.imwrite('t_tz.jpg',cv2.resize(v,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
