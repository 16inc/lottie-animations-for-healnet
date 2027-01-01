"""the view through the misty window: their own floss clouds, far out of focus, behind fogged glass with beads and a few runs"""
import cv2, numpy as np; P='/tmp/claude-0/s/795634908458/scratchpad/db'; rng=np.random.default_rng(7); W,H=2400,1800
lin=lambda h: (np.array([int(h[i:i+2],16) for i in (1,3,5)])/255.)**2.2
at=cv2.imread(P+'/sites/misty/src/assets/3d/clouds.webp',-1).astype(np.float32)/255; at=at[...,[2,1,0,3]]
cell=[at[r*576:(r+1)*576,c*768:(c+1)*768] for r in range(2) for c in range(3)]
y=np.linspace(0,1,H)[:,None,None]; top,mid,low=lin('#4FA9F5'),lin('#A9D6FF'),lin('#FFD6EA'); im=np.where(y<.55,top+(mid-top)*(y/.55),mid+(low-mid)*((y-.55)/.45)).astype(np.float32)*np.ones((H,W,1),np.float32)
def put(i,cx,cy,w,key,fill,rim,a=1.,blur=0,flip=False):
    global im
    c=cell[i][:,::-1] if flip else cell[i]; h=int(w*.75); c=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA if w<768 else cv2.INTER_CUBIC)
    if blur: c=cv2.GaussianBlur(c,(0,0),blur)
    col=(c[...,:1]*lin(key)*1.05+c[...,1:2]*lin(fill)*.55+c[...,2:3]*lin(rim)*.8).clip(0,1.2); al=c[...,3:]*a
    x0,y0=int(cx-w/2),int(cy-h/2); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+h); s=np.s_[Y0-y0:Y1-y0,X0-x0:X1-x0]; d=np.s_[Y0:Y1,X0:X1]; im[d]=im[d]*(1-al[s])+col[s]*al[s]
B=('#FFFFFF','#BFE0FF','#FFE9F4'); K=('#FFD0E6','#F7A9D0','#FFF0F8')
for i,cx,cy,w,pal,a,b,f in ((3,500,560,1100,B,.8,9,0),(1,1900,470,1200,B,.85,9,1),(0,1250,820,1300,K,.75,9,0),(4,160,980,1300,K,.95,6,0),(0,2260,1010,1400,K,.95,6,1),(5,760,1120,1150,B,.95,5,0),(2,1650,1160,1250,B,.95,5,1),(0,1150,1400,1700,K,.95,5,0),(1,300,1500,1700,B,1,4,1),(1,2100,1520,1700,B,1,4,0)): put(i,cx,cy,w,*pal,a,b,bool(f))
clear=im.copy(); fog=cv2.GaussianBlur(im,(0,0),34); fog=fog*.80+.20*lin('#E6F4FF')
n=cv2.resize(rng.random((90,120)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); n=cv2.GaussianBlur(n,(0,0),16)[...,None]; out=fog*(1+.10*(n-.5))
# beads: little lenses showing the sky upside down
m=np.zeros((H,W),np.float32); hi=np.zeros_like(m); sh=np.zeros_like(m)
for k in range(2600):
    r=float(np.clip(rng.lognormal(1.15,.55),1.6,15)); x,yy=rng.uniform(0,W),rng.uniform(0,H); cv2.ellipse(m,((x,yy),(2*r,2*r*rng.uniform(1,1.25)),0),1,-1,cv2.LINE_AA); cv2.circle(hi,(int((x-r*.35)*8),int((yy-r*.4)*8)),int(r*.26*8),1,-1,cv2.LINE_AA,3); cv2.circle(sh,(int(x*8),int((yy+r*.45)*8)),int(r*.55*8),1,-1,cv2.LINE_AA,3)
for k in range(16):                              # a few runs, wiping the fog as they go
    x=rng.uniform(0,W); y0=rng.uniform(0,H*.5); L=rng.uniform(200,800); pts=[]; 
    for t in np.arange(0,L,10): x+=rng.normal(0,.9); pts.append((x,y0+t))
    cv2.polylines(m,[np.int32(np.array(pts)*8)],False,.55,int(rng.uniform(5,9)),cv2.LINE_AA,3); cv2.ellipse(m,(pts[-1],(15,24),0),1,-1,cv2.LINE_AA)
m=cv2.GaussianBlur(m,(0,0),.7)[...,None]; flip=cv2.GaussianBlur(clear[::-1],(0,0),10); out=out*(1-.72*m)+(flip*.92)*(.72*m); out=out*(1-.18*cv2.GaussianBlur(sh,(0,0),1.5)[...,None]); out=out+.75*cv2.GaussianBlur(hi,(0,0),.8)[...,None]
cv2.imwrite(P+'/r/fog_bg.png',(np.clip(out,0,1)**(1/2.2)*255+.5).astype(np.uint8)[...,::-1]); cv2.imwrite(P+'/look/fog_bg.jpg',cv2.resize((np.clip(out,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],(800,600),interpolation=cv2.INTER_AREA))
