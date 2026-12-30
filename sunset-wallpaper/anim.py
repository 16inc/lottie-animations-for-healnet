import sys,cv2,numpy as np
cv2.setNumThreads(1); OW=int(sys.argv[1]); OH=OW*9//16; s=OW/1672; k=OW/3840; T=24.0; FPS=60; N=int(T*FPS); TAU=2*np.pi; D=f'L{OW}/'
S=np.load(D+'sky.npy'); MID=np.load(D+'mid.npy').astype(np.float32); BR=np.load(D+'branch.npy').astype(np.float32); MOON=np.load(D+'moon.npy'); STARS=np.load(D+'stars.npy')
X,Y=np.meshgrid(np.arange(OW,dtype=np.float32),np.arange(OH,dtype=np.float32)); x0,y0=X/s,Y/s                       # x0,y0 = place in the original picture
ss=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1)); lum=lambda a:a@np.array([.114,.587,.299],np.float32)
def pm(p,blur):
    m=np.zeros((OH,OW),np.uint8); cv2.fillPoly(m,[(np.array(p)*s).astype(np.int32)],255); return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),blur*s)
def noise(sx,sy,seed,shape=None):
    h,w=shape or (OH,OW); r=np.random.default_rng(seed); n=r.standard_normal((int(941/sy)+4,int(1672*w/OW/sx)+4)).astype(np.float32); M=np.float32([[s*sx,0,-s*sx],[0,s*sy,-s*sy]]); return cv2.warpAffine(n,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
wv=lambda n,t,p=0:np.sin(TAU*n*t/T+p)
gust=lambda t:.62+.24*wv(1,t,.6)+.14*wv(3,t,2.1)
# ---- sky: slow drift, faster overhead than at the horizon, always crossfading into itself
SH=int(770*s); h=np.clip((705-y0[:SH])/705,0,1); dx=(40+235*h+.045*(x0[:SH]-790))*k; dy=(-24*h-.03*np.clip(715-y0[:SH],0,None))*k; tw1,tw2=noise(150,70,1)[:SH]*7*k*h,noise(190,90,2)[:SH]*5*k*h
glow=np.exp(-(((x0-790)/560)**2+((y0-700)/210)**2))[...,None].astype(np.float32); SKY=S[:SH]; LOW=S[SH:]
# ---- stars
st=[]; rr=np.random.default_rng(9); DARK=ss((78-lum(cv2.GaussianBlur(S,(0,0),6*s)))/34)
for x,y,b in STARS:
    q=min(1,b/150); st.append((x*s,y*s,b*1.25,(.42+.55*q)*s*.85,rr.integers(2,8),rr.uniform(0,TAU),rr.integers(7,17),rr.uniform(0,TAU),.18+.30*rr.random(),rr.uniform(-1,1)))
def dot(img,x,y,sig,col,a=1.0):
    R=int(sig*3.6)+2; ix,iy=int(x),int(y); xa,xb,ya,yb=max(0,ix-R),min(img.shape[1],ix+R+1),max(0,iy-R),min(img.shape[0],iy+R+1)
    if xa>=xb or ya>=yb: return
    gx=np.exp(-.5*((np.arange(xa,xb)-x)/sig)**2); gy=np.exp(-.5*((np.arange(ya,yb)-y)/sig)**2); img[ya:yb,xa:xb]+=(gy[:,None]*gx[None]*a)[...,None].astype(np.float32)*np.array(col,np.float32)
my,mx=88*s,(1457-1350)*s; ry,rx=np.mgrid[0:int(420*s),0:int(520*s)].astype(np.float32); hox,hoy=int((1457-300)*s),0; hd=np.hypot(rx+hox-1457*s,ry-88*s)/s; HALO=(np.exp(-hd/46)*np.clip((hd-27)/6,0,1)*.30+np.exp(-hd/120)*.10)[...,None]*np.array([150,125,135],np.float32); HALO*=np.minimum(1,np.minimum(rx,ry.max()-ry)/(60*s))[...,None]; HALO=HALO[:,:OW-hox]
# ---- wind
pole=1-pm([(1338,336),(1470,336),(1520,870),(1452,870),(1428,410),(1338,410)],7)
def crown(p,base,hgt): return pm(p,7)*np.clip((base-y0)/hgt,0,1)
WT=crown([(1488,190),(1690,180),(1690,700),(1560,690),(1470,690),(1400,700),(1290,650),(1320,540),(1420,480),(1560,470),(1590,410),(1480,300)],760,420)*pole*1.5+crown([(306,480),(470,480),(472,650),(420,655),(385,655)],690,170)+crown([(575,575),(745,575),(748,735),(640,750),(604,712)],770,180)*.9+crown([(855,680),(1020,680),(1030,770),(855,765)],800,110)*.6*(1-pm([(912,660),(956,660),(956,690),(930,690),(930,835),(912,835)],3))+crown([(1000,690),(1130,640),(1330,620),(1400,680),(1400,790),(1010,790)],810,150)*.75
HEDGE=pm([(0,655),(180,680),(430,720),(440,800),(420,880),(250,930),(0,941)],8)*.35
p1,p2,p3,p4=noise(120,120,3)*1.3+x0/260,noise(26,26,4)*2.2,noise(26,26,5)*2.2,noise(60,60,6)*1.5
FL=np.clip(WT,0,1)+HEDGE; MY=int(170*s)
bh,bw=BR.shape[:2]; bx,by=x0[:bh,:bw],y0[:bh,:bw]; WB=np.clip(np.hypot(bx*.9,by+30)/520,0,1.35)**1.35; q1,q2,q3=noise(170,170,11,(bh,bw))*.9+bx/300,noise(30,30,12,(bh,bw))*2.4,noise(30,30,13,(bh,bw))*2.4; BX,BY=X[:bh,:bw],Y[:bh,:bw]
# ---- lights
ML=lum(MID[...,:3]); warm=ss((ML-46)/52)*ss((MID[...,2]-MID[...,0]-34)/40)
def win(xa,ya,xb,yb): 
    y_,z_,x_,w_=[int(v*s) for v in (ya,yb,xa,xb)]; m=warm[y_:z_,x_:w_]; return y_,z_,x_,w_,cv2.GaussianBlur(m,(0,0),.5*s)[...,None]
def fade(t,a,b,e=.5): return ss((t-a)/e)*(1-ss((t-b)/e))
fl=lambda t,p:.5*wv(37,t,p)+.3*wv(61,t,2*p)+.2*wv(89,t,3*p)
WIN=[(win(212,664,292,712),lambda t:1.03+.05*wv(5,t)+.05*fl(t,1)*(.5+.5*wv(2,t))),(win(296,676,328,706),lambda t:1.05+.07*wv(7,t,1)),(win(460,732,484,795),lambda t:1+.06*wv(4,t,2)),(win(498,738,536,794),lambda t:1-.80*fade(t,13.2,19.0,.35)+.04*wv(3,t)),(win(764,776,800,800),lambda t:1-.84*fade(t,4.0,10.4,.30)),(win(716,772,745,790),lambda t:1.02+.05*wv(6,t)),(win(884,776,908,800),lambda t:1.05+.10*wv(3,t,4)),(win(974,780,1048,812),lambda t:1-.7*fade(t,16.4,22.6,.4)+.05*wv(5,t,3)),(win(1572,718,1650,782),lambda t:1.03+.06*wv(4,t,5)+.03*fl(t,2))]
def lamp(t):
    f=1+.025*wv(13,t)+.018*wv(29,t,1.3)
    for c,w,d in ((3.1,.05,.42),(3.27,.035,.30),(14.6,.045,.36),(14.75,.03,.55),(14.98,.06,.25),(20.9,.04,.22)): f-=d*np.exp(-((t-c)/w)**2)
    return f
LX,LY=1380*s,383*s; ld=np.hypot(x0-1380,(y0-384)*1.12); cone=np.clip((y0-386)/40,0,1)*np.exp(-np.clip(y0-386,0,None)/150)*np.exp(-((x0-1380)/(26+.42*np.clip(y0-386,0,None)))**2)
LG=(np.exp(-ld/13)*.55+np.exp(-ld/62)*.22+cone*.13).astype(np.float32); lya,lyb,lxa,lxb=int(170*s),int(800*s),int(1060*s),OW; ed=np.minimum(1,np.minimum(np.minimum(x0-1060,y0-170),800-y0)/90).clip(0,1); LG=(LG*ed)[lya:lyb,lxa:lxb,None]*np.array([70,150,255],np.float32); HEAD=win(1356,372,1406,396)
# ---- road
RY=int(812*s); ROAD=pm([(1040,822),(1290,846),(1672,905),(1672,960),(330,960),(600,890),(880,836)],3)[RY:]; ry0=y0[RY:]; rx0=x0[RY:]; per=60/(ry0-790); refl=(ROAD*ss((ML[RY:]-22)/70)).astype(np.float32); u=(rx0-800)*per
rw=[(n,a,(rx0*fx*per+per*62*fy+ph).astype(np.float32)) for n,a,fx,fy,ph in ((5,.30,.020,.9,0),(7,.26,-.031,1.7,1.1),(9,.22,.052,2.6,2.7),(12,.16,-.083,4.1,.4),(16,.12,.14,6.3,3.9))]
# ---- mist: a strip that wraps round
FY,FZ=int(690*s),int(935*s); tw=int(1672*s*.5); rf=np.random.default_rng(21); fog=np.zeros((FZ-FY,tw),np.float32)
for sc,am in ((150,1),(74,.55),(36,.3),(17,.15)):
    gw,gh=max(2,round(836/sc)),int(245/(sc*.5))+3; n=rf.standard_normal((gh,gw)).astype(np.float32); n=np.concatenate([n]*3,1); n=cv2.resize(n,(tw*3,int((FZ-FY)*1.0)),interpolation=cv2.INTER_CUBIC); fog+=am*n[:,tw:2*tw]
fog=ss((fog+.35)/2.1); FOG=np.concatenate([fog]*4,1); fv=(np.exp(-((y0[FY:FZ]-803)/38)**2)*.17+np.exp(-((y0[FY:FZ]-770)/60)**2)*.05).astype(np.float32); fv=fv*(1-pm([(-60,600),(250,640),(455,690),(462,900),(420,960),(-60,960)],14)[FY:FZ])*(1-pm([(1392,740),(1720,740),(1720,960),(1392,960)],22)[FY:FZ]*.7); FC=cv2.GaussianBlur(S[int(560*s):int(700*s)].mean(0,keepdims=True),(0,0),70*s)[0][None]*np.array([.86,.80,.80],np.float32)
def roll(w): 
    w=w%tw; i=int(w); f=w-i; a=FOG[:,i:i+OW+1]; return a[:,:-1]*(1-f)+a[:,1:]*f
# ---- little lives
r=np.random.default_rng(33); FF=[(r.choice([r.uniform(40,430),r.uniform(440,900),r.uniform(1290,1640)]),r.uniform(690,905),r.uniform(18,60),r.uniform(8,26),r.integers(1,3),r.integers(1,4),*r.uniform(0,TAU,3),r.integers(3,7),r.uniform(.6,1)) for _ in range(20)]
MO=[(r.uniform(12,36),r.uniform(7,22),r.integers(7,15),r.integers(8,17),*r.uniform(0,TAU,3),r.integers(23,41),r.uniform(3,10)) for _ in range(8)]
MOTE=[(r.uniform(0,1672),r.uniform(120,860),r.uniform(20,90),r.uniform(20,60),*r.uniform(0,TAU,3),r.integers(2,6)) for _ in range(34)]
METEOR=[(6.2,.95,(955,38),(585,204),1.0),(17.6,.62,(1335,150),(1130,232),.62)]
def meteor(img,t):
    for t0,du,a,b,am in METEOR:
        p=(t-t0)/du
        if not -.02<p<2.0: continue
        a,b=np.array(a)*s,np.array(b)*s; L=b-a; n=int(np.hypot(*L)/(.8*s)); u=np.linspace(0,1,n); hp=min(1,p); en=np.sin(np.pi*np.clip(p,0,1))**.5 if p<1 else 0
        tail=np.clip((u-(hp-.52))/.52,0,1)**2.2*(u<=hp); trail=.12*(u<=hp)*np.exp(-np.clip(p-u,0,None)*3.2)*np.sin(np.pi*u)**.6*(1-ss((p-1)/.95)); I=(tail*en*np.sin(np.pi*np.clip(u*.92+.06,0,1))**.5+trail)*am
        lay=np.zeros((int(abs(L[1])+40*s),int(abs(L[0])+40*s)),np.float32); ox,oy=min(a[0],b[0])-20*s,min(a[1],b[1])-20*s; pts=np.stack([a[0]+L[0]*u-ox,a[1]+L[1]*u-oy],1)
        for i in range(n-1):
            if I[i]>.004: cv2.line(lay,tuple((pts[i]*16).astype(int)),tuple((pts[i+1]*16).astype(int)),float(I[i]),max(1,int(round(1.15*s*(.45+.55*u[i])))),cv2.LINE_AA,4)
        g=cv2.GaussianBlur(lay,(0,0),.42*s)+.55*cv2.GaussianBlur(lay,(0,0),2.6*s); iy,ix=int(oy),int(ox); ya,xa=max(0,-iy),max(0,-ix); hh,ww=g.shape; sub=img[iy+ya:iy+hh,ix+xa:ix+ww]; sub+=g[ya:ya+sub.shape[0],xa:xa+sub.shape[1],None]*np.array([255,238,228],np.float32)*1.05
        if p<1: q=a+L*hp; dot(img,q[0],q[1],1.5*s,(255,245,235),.85*am*en); dot(img,q[0],q[1],6*s,(210,150,140),.22*am*en)
LEAF=[(1.2,9.5,(610,46),(372,800),1.0,.4),(11.0,9.0,(232,330),(70,902),.85,2.2),(8.2,8.6,(800,80),(655,862),.7,4.0)]
def leaves(img,t):
    for t0,du,a,b,sc,ph in LEAF:
        p=(t-t0)/du
        if not 0<p<1: continue
        e=p*p*(3-2*p)*.35+p*.65; x=(a[0]+(b[0]-a[0])*e+34*np.sin(TAU*(1.6*p)+ph)*np.sin(np.pi*min(1,p*1.4))*1.0)*s; y=(a[1]+(b[1]-a[1])*e-9*np.cos(TAU*3.2*p+2*ph))*s; an=ph+.9*np.sin(TAU*1.6*p+ph+1.2)+p*3.0; fl_=.30+.70*abs(np.cos(TAU*1.1*p+ph)); al=ss(p/.05)*ss((1-p)/.10)
        l,w=9.5*sc*s,4.3*sc*s*fl_; u=np.linspace(-1,1,17); top=np.sin(np.pi*(u+1)/2)**.8*(1-.25*u); P=np.concatenate([np.stack([u*l,top*w],1),np.stack([u[::-1]*l,-top[::-1]*w],1)]); R=np.array([[np.cos(an),-np.sin(an)],[np.sin(an),np.cos(an)]]); G=int(l*1.6)+3; Q=((P@R.T+G+np.array([x%1,y%1]))*16).astype(np.int32); m=np.zeros((2*G+1,2*G+1),np.uint8); cv2.fillPoly(m,[Q],255,cv2.LINE_AA,4); m=(m/255.*al)[...,None].astype(np.float32); ix,iy=int(x)-G,int(y)-G
        if ix<0 or iy<0 or ix+2*G+1>OW or iy+2*G+1>OH: continue
        sub=img[iy:iy+2*G+1,ix:ix+2*G+1]; c=np.array([12,30,72],np.float32)*(.65+.6*fl_)*(1-.72*ss((y/s-570)/130)); sub[:]=sub*(1-m)+c*m
rd=np.random.default_rng(5); DITH=((rd.random((OH,OW),dtype=np.float32)+rd.random((OH,OW),dtype=np.float32)-1)*.75)[...,None]
VIG=(1-.10*ss((np.hypot((x0-836)/980,(y0-470)/640)-.62)/.6))[...,None].astype(np.float32)
def over(base,L): a=L[...,3:]*(1/255.); base*=(1-a); base+=L[...,:3]
RM=lambda im,a,b,bd=cv2.BORDER_REPLICATE:cv2.remap(im,a.astype(np.float32),b.astype(np.float32),cv2.INTER_LINEAR,borderMode=bd)
C_p1=np.cos(p1); C_p2=np.cos(p2); C_p3=np.cos(p3); C_p4=np.cos(p4); C_q1=np.cos(q1); C_q1x=np.cos(q1*1.7); C_q2=np.cos(q2); C_q3=np.cos(q3); S_p1=np.sin(p1); S_p2=np.sin(p2); S_p3=np.sin(p3); S_p4=np.sin(p4); S_q1=np.sin(q1); S_q1x=np.sin(q1*1.7); S_q2=np.sin(q2); S_q3=np.sin(q3)
def frame(i):
    t=(i%N)/FPS; cam=np.sin(TAU*t/T); cb=np.cos(TAU*t/T); out=np.empty((OH,OW,3),np.float32); g=gust(t)
    br=wv(2,t,.4)*.6+wv(3,t,1.7)*.4                                                       # the sunset breathing
    mxw,myw=tw1*wv(1,t,.3)+tw2*wv(2,t,1.1),tw2*wv(1,t,2.0)+tw1*.5*wv(2,t,.2); acc=0
    for o in (0,.5):
        f=(t/T+o)%1; w=float(np.sin(np.pi*f)**2)
        if w>1e-5: acc=acc+RM(SKY,X[:SH]-dx*(f-.5)-mxw,Y[:SH]-dy*(f-.5)-myw,cv2.BORDER_REFLECT)*w
    out[:SH]=acc; out[SH:]=LOW; out*=1+glow*(.055*br+.02)
    sl=np.zeros((int(345*s),OW,3),np.float32)
    for x,y,b,sg,n1,f1,n2,f2,am,tint in st: tw_=1-am+am*(.65*wv(n1,t,f1)+.35*wv(n2,t,f2)); dot(sl,x+cam*1.2*k,y,sg,(1+.05*tint,.97,1-.06*tint),b*tw_)
    for x,y,b,sg,n1,f1,n2,f2,am,tint in st:
        if b>150: dot(sl,x+cam*1.2*k,y,sg*3.4,(1,.86,.86),b*.10*(1+.5*wv(n1,t,f1)))
    out[:len(sl)]+=sl*DARK[:len(sl),:,None]; mh,mw=MOON.shape[:2]; xm=int(1350*s); out[:mh,xm:xm+mw]+=MOON*1.02; hh,hw=HALO.shape[:2]; out[:hh,hox:hox+hw]+=HALO*(1+.16*wv(2,t,1)); meteor(out,t)
    # houses, trees and road, with the wind through the trees
    sw=(1.6*wv(4,t,0)*C_p1+1.6*wv(4,t,TAU/4)*S_p1+.9*(wv(7,t)*C_p4+wv(7,t,TAU/4)*S_p4))*g*2.0; ft=(wv(15,t)*C_p2+wv(15,t,TAU/4)*S_p2+.6*(wv(23,t)*C_p3+wv(23,t,TAU/4)*S_p3))*g*.95; fu=(wv(17,t)*C_p3+wv(17,t,TAU/4)*S_p3)*g*.8
    z=1/1.004; m=RM(MID[MY:],((X-OW/2)*z+OW/2-(WT*(sw+1.4*g)+FL*ft)*k-cam*3.2*k)[MY:],((Y-OH*.9)*z+OH*.9-(WT*sw*.18+FL*fu)*k)[MY:]-MY)
    for (ya,yb,xa,xb,mk),fn in WIN+[(HEAD,lambda t:lamp(t)*1.12)]:
        gv=fn(t); q=m[ya-MY:yb-MY,xa:xb,:3]; tint=np.array([.82,.93,1],np.float32) if gv<.95 else 1; q*=1-mk+mk*gv*tint if gv<.95 else 1-mk+mk*gv
    sh=sum(a*np.sin(TAU*n*t/T+ph) for n,a,ph in rw); m[RY-MY:,:,:3]*=(1+refl*(.13*br+.05+.16*sh))[...,None]; over(out[MY:],m)
    fo=roll(26*0+tw*t/T)*.6+roll(tw*.37-tw*t/T+tw*4)*.4; al=(fv*fo*(1+.15*wv(1,t,2)))[...,None]; q=out[FY:FZ]; q*=1-al; q+=al*FC*(1+.05*br)
    lf=lamp(t); out[lya:lyb,lxa:lxb]+=LG*(lf*1.0+.02*wv(3,t))
    for ax,ay,n1,n2,f1,f2,f3,n3,off in MO:
        x=1380+ax*wv(n1,t,f1)+.35*ax*wv(n3,t,f3); y=386+off+ay*wv(n2,t,f2)+.3*ay*wv(n3+3,t,f1); d=np.hypot(x-1380,(y-388)*1.3); dot(out,(x+cam*3.2*k/s)*s,y*s,.62*s,(120,190,255),1.05*np.exp(-d/34)*lf)
    for x,y,ax,ay,n1,n2,f1,f2,f3,n3,b in FF:
        bl=max(0,wv(n3,t,f3))**2.2*b
        if bl>.01: xx,yy=(x+ax*wv(n1,t,f1)+.2*ax*wv(5,t,f2))*s,(y+ay*wv(n2,t,f2))*s; dot(out,xx,yy,.95*s,(110,225,255),.95*bl); dot(out,xx,yy,5.2*s,(20,120,190),.30*bl)
    for x,y,ax,ay,f1,f2,f3,n3 in MOTE: dot(out,((x+ax*wv(1,t,f1))%1672)*s,(y+ay*wv(1,t,f2))*s,.8*s,(70,130,235),.16*(.5+.5*wv(n3,t,f3)))
    # the branch in front
    sb=(1.0*(wv(4,t)*C_q1+wv(4,t,TAU/4)*S_q1)+.45*(wv(7,t,.7)*C_q1x+wv(7,t,.7+TAU/4)*S_q1x))*g; lf1=(wv(17,t)*C_q2+wv(17,t,TAU/4)*S_q2+.6*(wv(26,t)*C_q3+wv(26,t,TAU/4)*S_q3))*g; lf2=(wv(19,t)*C_q3+wv(19,t,TAU/4)*S_q3)*g
    m=RM(BR,BX*.985-(WB*(9.5*sb+5*g)+1.9*lf1-9)*k-cam*9*k,BY*.985-(WB*(5.5*sb*.8+2.5*g)+1.7*lf2-10)*k-cb*3*k); e=np.ones((bh,bw,1),np.float32); over(out[:bh,:bw],m); leaves(out,t)
    out*=VIG; out+=DITH; return np.clip(out+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    mode=sys.argv[2]
    if mode=='pick':
        for i in map(int,sys.argv[3].split(',')): cv2.imwrite(f't_f{OW}_{i}.png',frame(i))
    else:
        import subprocess; a,b,step,out=int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]; enc=sys.argv[7:]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r',str(FPS//step),'-i','-',*enc,out],stdin=subprocess.PIPE)
        for i in range(a,b,step): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); p.wait()
