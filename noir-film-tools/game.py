"""The gameplay act: python3 game.py plan.json out.mp4 [from to] [--small]
plan: {"clips":[{"f":"file","in":s,"len":s,"way":"cut|push|whipl|whipr|whipu|a|b|c","z":[from,to],"at":[x,y],"rate":1}]}
"way" is how the clip ARRIVES. len counts from its arrival beat to the next one. Glass sweeps (a, b, c) start 1.2 s before the beat and fill the picture on it."""
import sys,json,subprocess,numpy as np,cv2,os
cv2.setNumThreads(1); D='/tmp/claude-0/s/795634908458/scratchpad/tr/film/sweep/'; W,H,FPS=1920,1080,60; FOOT='/tmp/claude-0/s/795634908458/scratchpad/tr/foot/w/'
def find(n,full=False):
    import glob; g=([] if full else glob.glob(f'{FOOT}{n}*[a-z0-9].mp4'))+glob.glob(f'{FOOT}../footage/{n}*.mp4')+glob.glob(f'{FOOT}../../foot2/footage/{n}*.mp4'); g=[x for x in g if '.part.' not in x]; return g[0]
def smooth(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
class Clip:
    """a clip at 2304x1296, so there is room to move in; read forward only. time(i) says which moment of the clip output frame i shows"""
    SW,SH=2304,1296
    def __init__(s,f,c):
        s.f=f; s.c=c; s.crop=''
        if 'crop' in c: k,x,y=c['crop']; w,h=int(3840/k)//2*2,int(2160/k)//2*2; s.crop=f"crop={w}:{h}:{int(min(max(x*3840-w/2,0),3840-w))}:{int(min(max(y*2160-h/2,0),2160-h))},"
        s.p=None; s.n=-1; s.a=s.b=None; s.dead=False; s.first=0
    def time(s,i):
        c=s.c; k=i/FPS-c['pre']
        if 'curve' in c: return float(np.interp(k,*zip(*c['curve'])))
        return c['in']+k*c.get('rate',1)
    def pull(s):
        b=s.p.stdout.read(s.SW*s.SH*3)
        if len(b)<s.SW*s.SH*3: s.dead=True; print('  ran out of',os.path.basename(s.f),'at',s.n/FPS,flush=True); return
        s.a=s.b; s.b=np.frombuffer(b,np.uint8).reshape(s.SH,s.SW,3); s.n+=1
    def at(s,i):
        x=max(0,s.time(i)*FPS)
        if s.p is None: s.first=max(0,int(x)-1); s.n=s.first-1; s.p=subprocess.Popen(['ffmpeg','-v','quiet','-threads','2','-ss',f'{max(0,s.first/FPS-.004):.4f}','-i',s.f,'-vf',s.crop+f'scale={s.SW}:{s.SH}:flags=bicubic:in_color_matrix=bt709','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE,bufsize=s.SW*s.SH*3)
        lo=int(np.floor(x+1e-3)); w=x-lo; need=lo+(1 if w>.04 else 0)
        while s.n<need and not s.dead: s.pull()
        if w<=.04 or s.a is None: return s.b if s.n==lo or s.a is None else s.a
        return cv2.addWeighted(s.a,1-w,s.b,w,0) if s.n==lo+1 else s.b
    def close(s):
        if s.p: s.p.stdout.close(); s.p.terminate(); s.p.wait()
def view(src,z=1.,x=0.,y=0.,border=cv2.BORDER_REFLECT_101):
    """z: 1 shows the whole picture, 2 half of it. x, y: shift of the picture in picture widths and heights"""
    k=W/Clip.SW*z; M=np.float32([[k,0,W/2-Clip.SW/2*k+x*W],[0,k,H/2-Clip.SH/2*k+y*H]]); return cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_AREA if k<.8 else cv2.INTER_LINEAR,borderMode=border)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); SW={}
def glass(v,i):
    if v not in SW: SW[v]=json.load(open(f'{D}{v}/path.json'))
    b,w,m=(cv2.imread(f'{D}{v}/{k}_{i:03d}.png') for k in 'bwm'); a=1-np.clip((w.astype(np.float32)-b).mean(2)/255,0,1); return b.astype(np.float32),a,m[:,:,1].astype(np.float32)/255,SW[v][i]
def sweep(A,B,v,i):
    """B is found inside the glass while A is still going on behind it"""
    ring,a,mask,(x,y,s,*_)=glass(v,i); g=max(0,(i/60-.62)/.56)**2.6; k=smooth(0,.5,i/60); cx,cy=W/2+x*H,H/2-y*H; R=s*H
    back=A.astype(np.float32)
    if k>0: q=cv2.resize(A,(W//2,H//2),interpolation=cv2.INTER_AREA); back=cv2.resize(cv2.GaussianBlur(q,(0,0),.1+4.5*k),(W,H)).astype(np.float32)*(1-.42*k)
    dx,dy=X-cx,Y-cy; r=np.sqrt(dx*dx+dy*dy)/R; mag=1+.34*(1-min(1,g))*(1-.30*np.minimum(1,r)**2)
    near=cv2.remap(B,cx+dx/mag,cy+dy/mag,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32); edge=1-.38*np.clip((r-.80)/.2,0,1)**2*(1-min(1,g)); near*=edge[:,:,None]
    ang=(-dx*.5-dy*.8)/np.maximum(1,np.sqrt(dx*dx+dy*dy))/.943; arc=np.clip(1-np.abs(r-.88)/.035,0,1)*np.clip((ang-.6)/.4,0,1); near+=arc[:,:,None]*60*(1-min(1,g))
    # a soft shadow of the glass on what is behind it
    sh=cv2.GaussianBlur(cv2.resize(np.maximum(a,mask),(W//4,H//4)),(0,0),9); sh=cv2.resize(np.roll(sh,(5,4),(0,1)),(W,H)); back*=(1-.45*sh*(1-mask))[:,:,None]
    o=back*(1-mask[:,:,None])+near*mask[:,:,None]; return o*(1-a[:,:,None])+ring
IRIS=.45
def iris(A,B,k,x=.508,y=.50):
    """the world changes around her: a soft circle that grows from the middle of the picture, with a thin light on its edge"""
    e=k*k*(3-2*k); R=(e**1.25)*1.12*W/2*1.15+2; soft=18+60*k; r=np.sqrt((X-x*W)**2+(Y-y*H)**2); m=np.clip((R-r)/soft+.5,0,1); m=m*m*(3-2*m); rim=np.exp(-((r-R)/(soft*.55))**2)*(1-k)**.5*min(1,k*8)
    return A.astype(np.float32)*(1-m[:,:,None])+B.astype(np.float32)*m[:,:,None]+rim[:,:,None]*np.float32([70,52,62])
FILM,DIVE=1.5,1.08; QUAD=None
SH=np.ones((1080,1920),np.float32); SH[:28]=SH[-28:]=.42; SH[:,:44]=SH[:,-44:]=.42; SH=cv2.GaussianBlur(SH,(0,0),1.5)[:,:,None]
def film(src,B,t,to):
    """the picture on the outdoor cinema screen changes into the next clip, then we fall into it. src: the cinema at 2304 wide, t: seconds in that clip, to: seconds left"""
    global QUAD
    if QUAD is None: QUAD=np.array(json.load(open(FOOT+'../quad.json'))).T
    def corners(t,to):
        q=np.polyval(QUAD,t).reshape(4,2)/2; e=min(1,max(0,(DIVE-to)/DIVE)); e=16*e**5 if e<.5 else 1-(2-2*e)**5/2; e=.55*e+.45*smooth(0,DIVE,DIVE-to); R=np.array([[0,0],[W,0],[W,H],[0,H]],float); R=(R-[W/2,H/2])*1.055+[W/2,H/2]
        qc,rc=q.mean(0),R.mean(0); a,b=np.linalg.norm(q-qc),np.linalg.norm(R-rc); z=np.exp(np.log(a)*(1-e)+np.log(b)*e); m=(z-a)/(b-a); return qc+(rc-qc)*m+((q-qc)/a*(1-e)+(R-rc)/b*e)*z
    now=corners(t,to); nxt=corners(t+1/FPS,to-1/FPS); N=max(1,min(12,int(np.abs(nxt-now).max()/9)+1)); o=np.zeros((H,W,3),np.float32); k=smooth(FILM,FILM-.35,-(-to)) if False else smooth(0,.35,FILM-to); q0=np.float32(np.polyval(QUAD,t).reshape(4,2)*Clip.SW/3840); box=np.float32([[0,0],[W,0],[W,H],[0,H]]); pic=(B.astype(np.float32)*SH).clip(0,255); m0=np.ones((H,W),np.float32); m0[:2]=m0[-2:]=0; m0[:,:2]=m0[:,-2:]=0
    for j in range(N):
        c=np.float32(corners(t+j/N/FPS*.95,to-j/N/FPS*.95)); bg=cv2.warpPerspective(src,cv2.getPerspectiveTransform(q0,c),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101).astype(np.float32); M=cv2.getPerspectiveTransform(box,c); f=cv2.warpPerspective(pic,M,(W,H),flags=cv2.INTER_AREA); m=cv2.warpPerspective(m0,M,(W,H))[:,:,None]*k; o+=bg*(1-m)+f*m
    return o/N
IN,OUT,TURN=.20,.36,.28   # a push starts IN before the beat and settles OUT after it; a whip takes TURN on each side
RX=np.minimum(X,W-1-X); RY=np.minimum(Y,H-1-Y)
def push(a,b,s):
    """fall through one picture and the next one comes forward out of it. a, b: (source, zoom, x, y); s: seconds from the beat"""
    def at(s):
        p=(s+IN)/IN; za=1+1.1*p**3 if s<0 else min(4.2,2.1+1.1*3*s/IN); q=min(1,max(0,s/OUT)); return za,1-.32*(1-q)**3.9
    (za,zb),(ya,yb)=at(s),at(s+1/FPS); w=smooth(-.05,.03,s); N=max(1,min(14,int(max(0 if s>.16 else (ya-za)*W/2/za,(yb-zb)*W/2)/9)+1)); o=np.zeros((H,W,3),np.float32)
    for j in range(N):
        za,zb=at(s+j/N/FPS*.95); f=None
        if s<.16: f=view(a[0],a[1]*za,a[2],a[3]).astype(np.float32)
        if w>0:
            g=view(b[0],b[1]*zb,b[2]*zb,b[3]*zb).astype(np.float32)
            if zb<.999:
                e=(1-zb); d=np.minimum(RX-e*W/2,RY-e*H/2); m=np.clip(d/(30+620*e),0,1); m=m*m*(3-2*m); m=m*w
                if f is None: f=cv2.GaussianBlur(g,(0,0),9)
                g=f*(1-m[:,:,None])+g*m[:,:,None]
            elif w<1: g=f*(1-w)+g*w
            f=g
        o+=f
    return o/N
def whip(a,b,way,s):
    """a fast turn: the next picture is right beside this one"""
    def at(s):
        x=min(1,max(0,(s+TURN)/(2*TURN))); return 16*x**5 if x<.5 else 1-(2-2*x)**5/2
    dx,dy=dict(whipl=(-1,0),whipr=(1,0),whipu=(0,-1),whipd=(0,1))[way]; L=W if dx else H; p0,p1=at(s),at(s+1/FPS); N=max(1,min(28,int((p1-p0)*L/7)+1)); o=np.zeros((H,W,3),np.float32); A=view(*a) if p0<1 else None; B=view(*b); Z=np.concatenate([A,B] if (dx+dy)<0 else [B,A],1 if dx else 0) if A is not None else None
    if Z is None: return B
    for j in range(N):
        q=at(s+j/N/FPS*.95)*L; u=q if (dx+dy)<0 else L-q; i=int(u); f=u-i; i=min(i,L-1); z=Z[:,i:i+W+1] if dx else Z[i:i+H+1]
        if dx: o+=z[:,:W]*(1-f)+(z[:,1:W+1] if z.shape[1]>W else z[:,:W])*f
        else: o+=z[:H]*(1-f)+(z[1:H+1] if z.shape[0]>H else z[:H])*f
    return o/N
def main():
    plan=json.load(open(sys.argv[1])); out=sys.argv[2]; nums=[float(a) for a in sys.argv[3:] if a[0]!='-']; step=3 if '--fast' in sys.argv else 1; C=plan['clips']; t=0
    for c in C: c['t']=t; t=round(t+c['len'],4); c.setdefault('way','cut'); c['pre']=1.2 if c['way'] in 'abc' else IRIS if c['way']=='iris' else FILM if c['way']=='film' else IN if c['way']=='push' else TURN if c['way'][:4]=='whip' else 0; c['c']=Clip(find(c['f'],'crop' in c),c)
    total=t; a,b=(nums+[0,total])[:2] if nums else (0,total); size='1920x1080' if '--small' not in sys.argv and step==1 else '640x360'
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r',str(60//step),'-i','-','-vf',f'scale={size}:out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium' if size[0]=='1' else 'veryfast','-crf','9' if size[0]=='1' else '20','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
    def drawn(c,T):
        """clip c as it looks at film time T, with its own slow move"""
        k=T-c['t']; src=c['c'].at(int(round((k+c['pre'])*FPS))); l=c.get('lift')
        if l: g=1+(l[0]-1)*smooth(l[1],l[2],k); src=cv2.LUT(src,(255*(np.arange(256)/255)**(1/g)).round().astype(np.uint8)) if g>1.001 else src
        z0,z1=c.get('z',[1.,1.]); e=min(1,max(0,(k+c['pre'])/(c['len']+c['pre']))); x,y=c.get('at',[0,0]); z=z0+(z1-z0)*(e*e*(3-2*e)*.35+e*.65); return src,z,x*(z-1),y*(z-1)
    for n in range(int(round(a*FPS)),int(round(b*FPS)),step):
        T=n/FPS; i=max(j for j,c in enumerate(C) if c['t']<=T+1e-6); c=C[i]; ago=T-c['t']; nx=C[i+1] if i+1<len(C) else None
        for o in C[:max(0,i-1) if ago<.5 else i]:
            if o['c'].p and not o.get('gone'): o['c'].close(); o['gone']=1
        to=nx['t']-T if nx else 9; ago=T-c['t']
        if nx and nx['way'] in 'abc' and to<=1.2-1e-6: A=view(*drawn(c,T)); B=view(*drawn(nx,T)); f=sweep(A,B,nx['way'],min(71,int(round((1.2-to)*FPS))))
        elif nx and nx['way']=='film' and to<=FILM-1e-6: src,*_=drawn(c,T); z=nx['z'][0]; nx['z']=[1,1]; B=view(*drawn(nx,T)); nx['z']=[z,z]; f=film(src,B,c['in']+ago,to)
        elif nx and nx['way']=='iris' and to<=IRIS-1e-6: f=iris(view(*drawn(c,T)),view(*drawn(nx,T)),1-to/IRIS,*nx.get('mid',[.508,.50]))
        else:
            pv=C[i-1] if i else None
            if nx and nx['way']=='push' and to<=IN-1e-6: f=push(drawn(c,T),drawn(nx,T),-to)
            elif pv and c['way']=='push' and ago<OUT: f=push(drawn(pv,T),drawn(c,T),ago)
            elif nx and nx['way'][:4]=='whip' and to<=TURN-1e-6: f=whip(drawn(c,T),drawn(nx,T),nx['way'],-to)
            elif pv and c['way'][:4]=='whip' and ago<TURN: f=whip(drawn(pv,T),drawn(c,T),c['way'],ago)
            else: f=view(*drawn(c,T))
        ff.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print(out,a,b)
if __name__=='__main__': main()
