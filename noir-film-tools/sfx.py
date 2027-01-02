"""The sound design. Every move and hit gets its own sound, from the Kenyset and Rensei packs and real public-domain recordings (foley/). Times are inside each shot; the cut decides where they land."""
import subprocess,json,glob,numpy as np; from scipy.signal import butter,sosfilt
SR=48000; SD='/home/user/lottie-animations-for-healnet/cubbly-film/sounds/'; FO='/tmp/claude-0/s/795634908458/scratchpad/tr/foley/'; GM='/tmp/claude-0/s/795634908458/scratchpad/tr/foot/a/'
K,W,F='ken/','rensei/','foley/'; X,Y,GR=W+'wyx_sfxpack0.3.mp3',W+'SaaS Sfx Audio all  01 mp3.mp3',W+'Granular'; RAW={}; USED=[]
def raw(f):
    if f not in RAW: x=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',(FO+f[6:]+'.mp3') if f.startswith(F) else glob.glob(GM+f[5:]+'*.wav')[0] if f.startswith('game/') else SD+f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2); assert len(x),f; RAW[f]=x
    return RAW[f]
def loud(x): y=sosfilt(butter(2,55,'hp',fs=SR,output='sos'),x,0); y=y+.6*sosfilt(butter(1,1500,'hp',fs=SR,output='sos'),y,0); w=int(.3*SR); c=np.cumsum(np.pad((y**2).mean(1),(w,w))); return float(np.sqrt(np.max(c[w:]-c[:-w])/w)+1e-9)
class Track:
    def __init__(s,cut,length): s.cut=cut; s.N=int(length*SR); s.MIX=np.zeros((s.N,2),np.float32); s.log=[]
    def when(s,shot,t):
        T=0.
        for n,a,b in s.cut:
            if n==shot and a-1e-6<=t<b-1e-6: return T+t-a
            T+=b-a
        return None
    def play(s,shot,t,f,lv=-30,at=0.,a=0.,z=None,rate=1.,pan=0.,to=None,fi=.004,fo=.08,lo=None,hi=None,rev=False):
        """lv: loudness of the loudest 0.3 s in dB. at: the moment inside the recording that lands on t. to: pan at the end."""
        T=s.when(shot,t) if shot else t
        if T is None: return
        x=raw(f); z=len(x)/SR if z is None else min(z,len(x)/SR); x=x[int(a*SR):int(z*SR)].copy(); at-=a
        if rev: at=len(x)/SR-at; x=x[::-1].copy()
        if rate!=1: n=int(len(x)/rate); i=np.arange(n)*rate; x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in (0,1)],1).astype(np.float32); at/=rate
        if lo: x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x,0).astype(np.float32)
        if hi: x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x,0).astype(np.float32)
        k,j=min(len(x),int(fi*SR)),min(len(x),int(fo*SR)); x[:k]*=np.linspace(0,1,k)[:,None]; x[-j:]*=(np.cos(np.linspace(0,np.pi,j))*.5+.5)[:,None]
        x*=10**(lv/20)/loud(x); p=np.linspace(pan,pan if to is None else to,len(x)); m=x.mean(1); w=.45; L=(x[:,0]*w+m*(1-w))*np.cos((p+1)*np.pi/4)*1.414; R=(x[:,1]*w+m*(1-w))*np.sin((p+1)*np.pi/4)*1.414; x=np.stack([L,R],1).astype(np.float32)
        i=int(round((T-at)*SR)); 
        if i<0: x=x[-i:]; i=0
        e=min(s.N,i+len(x)); s.MIX[i:e]+=x[:e-i]; s.log.append((round(T,3),f.split('/')[-1][:40],lv))
    def move(s,shot,t,f,a,z,at,lv=-27,**k):
        """a camera move: every one has its own recording"""
        assert (f,a) not in USED,(f,a); USED.append((f,a)); s.play(shot,t,f,lv,at,a,z,**{**dict(fi=.03,fo=.3),**k})
POPS=[(K+'creatorshome-sharp-pop-328170.mp3',.02,0,.2),(K+'ui-pop-up-2-197887.mp3',.02,0,.3),(K+'pop-2-269283.mp3',.02,0,.25),(K+'soft-subtle-ui-pop-sfx-348820.mp3',.08,0,.3),(K+'pop-331049.mp3',.25,.18,.45),(K+'pop-402324.mp3',.19,.12,.4),(K+'soft-pop-sfx-433612.mp3',.04,0,.19),(K+'creatorshome-plop-333525.mp3',.07,0,.34),(K+'pop-sound-423716.mp3',.11,.04,.35),(K+'ui-pop-sound-316482.mp3',.05,0,.3),(K+'multi-pop-2-188167.mp3',.02,0,.22),(K+'bubble_pop_1-476367.mp3',.05,0,.1),(W+'Granular, Button, Select (13).wav',.03,0,.27),(W+'Granular, Button, Select (25).wav',.02,0,.4),(W+'Granular, Button, Select (34).wav',.03,0,.27),(W+'Granular, Button, Select (17).wav',.11,0,.33),(K+'marimba-bloop-3-188151.mp3',.07,0,.6)]
def pop(s,shot,t,i,lv=-31,**k): f,at,a,z=POPS[i%len(POPS)]; s.play(shot,t,f,lv,at,a,z,**k)
def detective(s):
    P=s.play; M=s.move
    # the opening: dark, a floorboard, a click
    P('ident',.95,F+'creak3',-43,.10,0,1.0,rate=.72,pan=-.55,fo=.3,hi=3500); P('ident',1.85,F+'creak2',-46,.1,.0,.35,rate=.6,pan=-.5,fo=.15,hi=3000)
    P('ident',2.37,F+'torch3',-17,.27,.2,.6,pan=-.4); P('ident',2.53,W+'Glitch, Flicker, Text (2).wav',-38,.44,.40,.60,pan=-.35,lo=1500); P('ident',2.63,F+'torch1',-32,.03,0,.25,pan=-.4)
    M('ident',3.0,K+'simple-whoosh-02-433006.mp3',.62,1.9,1.22,-36,rate=1.25,pan=-.4,to=.35,hi=5000)
    SQ=[('squeak2',.24,.15,.45),('squeak5',.15,.08,.33),('squeak6',.18,.08,.34),('squeak7',.20,.08,.38),('squeak1',.12,.08,.36),('squeak4',.44,.38,.62)]
    for i,t in enumerate((3.6,4.2,4.8,5.4,6.0,6.6)):
        f,at,a,z=SQ[i]; p=(.3,.5)[i%2]; P('ident',t+.05,F+f,-38,at,a,z,rate=(1,1.05,.94,1.1,.98,1.16)[i],pan=p,fo=.1); P('ident',t,F+('gummi1','gummi2')[i%2],-31,.02,0,.27,rate=(.62,.70,.56,.66,.60,.76)[i],pan=p); pop(s,'ident',t,(7,8,5,9,4,1)[i],-36,pan=p,rate=(.84,.94,.89,1,1.06,1.19)[i])
    for t,a,p in ((4.17,.45,-.5),(5.05,1.42,-.42),(6.2,2.09,-.35)): P('ident',t,F+'feet2',-38,a+.02,a-.04,a+.24,pan=p,fo=.1)
    M('ident',8.9,X,43.02,44.50,43.43,-33,rate=.9,pan=.5,to=0); P('ident',9.4,W+'Impact, Sub, Drop.wav',-33,.02,0,1.6,fo=1.,hi=260)
    M('ident',12-1e-3,W+'Glass Riser.wav',0,1.14,1.10,-29,rate=.75,fo=.02,hi=9000)
    # the office: small feet on old boards
    for i,(t,a) in enumerate(((1.6,.45),(2.12,.76),(2.55,1.42),(2.95,2.09),(3.35,2.77),(3.75,3.15),(4.18,3.84),(4.68,4.18),(5.43,4.90),(5.97,5.62))): P('enter',t,F+'feet2',-37+(i%2),a+.02,a-.04,a+.25,rate=(1,1.07,.95,1.03)[i%4],pan=.5-i*.11,fo=.1)
    P('enter',.02,W+'Impact, Sub, Drop.wav',-31,.02,0,2.0,fo=1.4,hi=420); M('enter',.9,K+'swoosh-2-359826.mp3',.1,1.0,.48,-38,pan=.4,to=-.3); M('enter',4.5,K+'swoosh-015-383769.mp3',.1,1.0,.46,-39,rate=.7,pan=-.2,to=-.6); P('enter',5.45,F+'creak1',-41,.42,.30,1.0,rate=.7,pan=-.3,hi=3500,fo=.3)
    # the blinds
    P('peek',.35,F+'creak3',-37,.79,.7,1.1,rate=.6,pan=-.2,hi=3000); P('peek',2.14,F+'blinds_peek1',-25,.16,.10,1.5,pan=-.25,fo=.3); P('peek',2.34,W+'Granular, Transform, Move, Splash (2).wav',-34,.28,.05,1.4,rate=.8,pan=-.2,fo=.6); P('peek',2.72,K+'creatorshome-plop-333525.mp3',-37,.07,0,.34,rate=.72)
    # through the gap
    M('street',2.02,K+'swoosh-06-351021.mp3',.05,1.05,.38,-26,rate=.8); P('street',2.38,W+'Impact, Sub, Drop.wav',-33,.02,0,1.4,fo=1,hi=300)
    for i,t in enumerate((2.5,3.0,3.5,4.0,4.45)): pop(s,'street',t,(6,3,11,6,3)[i],-42,rate=(.8,.9,1.,.85,1.05)[i],pan=(-.1,.15,0,.2,-.05)[i],hi=4500)
    # drawer 008
    M('drawer',.75,K+'swoosh-010-352856.mp3',.15,1.1,.46,-38,rate=.85,pan=-.4,to=.2); P('drawer',2.30,F+'torch4',-36,.5,.42,.7); P('drawer',2.42,F+'cabinet2',-25,.25,.18,1.45,rate=1.55,fo=.12); P('drawer',2.84,F+'cabinet2',-23,1.75,1.70,2.35,fo=.3); P('drawer',2.84,W+'Impact, Sub, Drop.wav',-34,.02,0,1.2,fo=.9,hi=320); M('drawer',2.75,GR+', Transform, Move, Splash 2 — wyx.motion.mp3',0,1.2,.43,-35,fo=.5)
    # case 008
    P('file',.60,F+'paper_stack',-21,.03,0,.49); P('file',.60,F+'notebook',-27,1.40,1.33,1.85,rate=.9); P('file',.60,W+'Impact, Sub, Drop.wav',-28,.02,0,1.5,fo=1.1,hi=420)
    P('file',1.85,F+'folder',-29,.22,.16,.95,rate=.75,pan=.1,fo=.3); P('file',2.62,F+'turn13',-31,.62,.3,1.0)
    SL=F+'page_slides'
    M('file',3.05,SL,.9,1.58,1.30,-31,pan=.2); M('file',3.05,K+'simple-whoosh-382724.mp3',.0,.5,.16,-34,rate=.7)
    M('file',5.10,SL,2.2,2.75,2.44,-34,pan=.1); M('file',5.12,W+'Gradient Wipe SFX — wyx.motion.mp3',.25,1.35,.90,-34,rate=1.3)
    P('file',5.35,F+'glass2',-36,1.28,.85,1.75,rate=1.15,pan=.35,to=.05,fo=.2); P('file',5.62,F+'glass4',-32,.38,.34,.9,pan=.05,fo=.3)
    P('file',6.15,F+'glass3',-41,.64,.45,1.3,rate=.8,pan=0,to=.25,fo=.3)
    # a small reaction
    P('think1',.58,K+'bubble-254777.mp3',-37,.14,.05,.28,rate=.9); P('think1',.66,F+'squeak3',-44,.43,.36,.56,rate=1.3,fo=.06); P('think1',1.48,K+'soft-ui-pop-light-minimal-click-451232.mp3',-38,.08,0,.3,rate=.7); P('think1',.75,F+'thickpaper',-42,.9,.5,1.5,hi=3500,fo=.3)
    # the room at four past three
    M('file',7.50,SL,2.95,3.25,3.08,-33,pan=-.1); P('file',7.80,F+'paper_slap',-27,.95,.90,1.5,pan=-.15,fo=.2); P('file',7.80,F+'quiet_turn',-31,.36,.1,.56,pan=-.15)
    M('file',9.32,SL,3.5,4.12,3.88,-33,pan=-.2); M('file',9.32,K+'woosh-230554.mp3',.2,.9,.44,-34,rate=.8); P('file',9.62,F+'glass1',-35,1.34,.95,1.8,pan=-.3,to=0,fo=.25); P('file',9.92,F+'glass4',-34,.54,.46,1.0,rate=1.08,pan=-.05)
    P('file',11.6,F+'glass2',-37,1.5,1.2,2.2,rate=1.25,rev=True,pan=0,to=.4,fo=.2); M('file',11.72,GR+' Combo (46).wav',.55,1.45,1.06,-36,rate=1.1)
    for i,(t,f,a,z,at,p) in enumerate(((12.0,'receipt2',1.8,2.30,1.97,-.35),(12.6,'paper_sheets',.88,1.3,1.0,-.05),(13.2,'receipt2',2.35,2.75,2.41,.28))): P('file',t,F+f,-29,at,a,z,pan=p,fo=.12); P('file',t,F+('gummi1','closebook','gummi2')[i],-36,(.02,.42,.02)[i],(0,.38,0)[i],(.27,.6,.3)[i],rate=(.7,1,.6)[i],pan=p)
    # he looks at the window
    P('think2',.70,F+'thickpaper',-39,1.5,1.1,2.1,hi=3500,pan=0,to=-.3,fo=.3); P('think2',.78,F+'squeak3',-45,.74,.68,.82,rate=1.45,fo=.06,pan=-.2); P('think2',1.0,F+'creak1',-45,1.41,1.35,1.8,rate=.7,hi=2800)
    # witnesses
    M('file',14.75,F+'paper_move',.15,.95,.57,-33,pan=-.1,to=-.3); P('file',15.0,F+'paper_slap',-26,.95,.90,1.4,rate=.92,pan=-.3); P('file',15.0,F+'page_turn',-33,.18,.05,.5,pan=-.3)
    M('file',16.10,F+'paper_move',3.6,4.5,4.2,-32,pan=-.3,to=.3); M('file',16.12,K+'swoosh-sound-effect-for-fight-scenes-or-transitions-2-149890.mp3',0,.36,.08,-35,rate=.6); P('file',16.2,F+'paper_slap',-26,.95,.90,1.4,rate=1.06,pan=.3); P('file',16.2,F+'softbook',-33,.38,.3,.7,pan=.3)
    M('file',17.32,SL,4.2,4.85,4.38,-32,pan=.3,to=0); M('file',17.32,Y,6.28,6.72,6.35,-37,hi=9000); P('file',17.4,F+'paper_slap',-26,.95,.90,1.4,rate=.84,pan=0); P('file',17.4,F+'turn_free',-33,.32,.14,.5)
    M('file',18.6,SL,5.9,6.7,6.3,-33); P('file',18.9,F+'paper_stack',-27,.03,0,.45,rate=1.15); P('file',18.9,F+'quiet_turn',-32,.10,0,.3)
    M('file',21.0,K+'quick-double-swish-sfx-230502.mp3',.45,1.1,.60,-34,rate=.7,pan=.1,to=.3); P('file',22.45,F+'glass2',-37,1.28,.6,1.9,rate=1.0,pan=.5,to=.15,fo=.3); P('file',22.82,F+'glass4',-34,.38,.34,.9,rate=.94,pan=.15)
    # the whole case
    P('board',.03,F+'twang',-36,.02,0,.5,rate=.55,fo=.3); M('board',1.75,GR+' Combo (35).wav',.55,1.95,1.23,-29,rate=.9); P('board',1.5,F+'twang',-38,.02,0,.45,rate=.8,pan=-.3); P('board',1.72,F+'twang',-40,.02,0,.45,rate=.95,pan=.35); P('board',2.05,F+'twang',-42,.02,0,.45,rate=1.2,pan=0); P('board',2.5,W+'Impact, Sub, Drop.wav',-33,.02,0,1.6,fo=1.2,hi=320)
    M('board',2.8,K+'swoosh-014-383768.mp3',.05,.9,.30,-40,rate=.6,pan=.3,to=-.4); M('board',4.3,X,22.10,22.95,22.57,-40,rate=.8,pan=-.4,to=.5)
    # into his eye
    P('dive',.9,F+'creak2',-45,.4,.3,.7,rate=.5,hi=2400); M('dive',3.3,W+'Riser granular — wyx.motion.mp3',.3,2.26,2.10,-33,rate=1.0,fo=.25); M('dive',3.9,GR+' Combo (37).wav',.5,3.0,1.85,-27,rate=.95,fo=.8); P('dive',4.42,W+'Impact, Wobbler, Sub, Drop.wav',-31,.1,0,1.6,fo=1.1,hi=900); P('dive',4.45,K+'freesound_community-appearance-effect-6733.mp3',-36,.78,.1,2.6,fo=1.2)
def room(s):
    P=s.play; M=s.move
    M('home',1.3,W+'Speed Transform.wav',.1,1.6,.42,-29,rate=.62,rev=False); M('home',1.7,W+'Number Count-Down&up (3).wav',0,.62,.5,-38,rev=True,rate=.6)
    for i,t in enumerate((2.02,2.16,2.27,2.40)): pop(s,'home',t,(7,3,0,13)[i],-33,rate=(.8,.9,.75,.62)[i],pan=(-.3,.3,-.1,.1)[i])
    P('home',2.40,W+'Impact, Sub, Drop.wav',-32,.02,0,1.2,fo=.9,hi=420); M('home',5.08,K+'whoosh-arrow-start-243483.mp3',0,.5,.14,-34,rate=.7,hi=8000); M('home',5.05,K+'flipcard-91468.mp3',.3,.9,.52,-34)
    r=np.random.default_rng(8); order=[0,13,2,5,10,1,14,6,9,12,4,3,15,7,11,8]
    for i in range(29):
        t=4.8+i*.15; beat=i%4==0; pop(s,'home',t,order[i%16],(-29 if beat else -33),rate=float(2**((i%8)/24))*(.86 if i%16>7 else .8)+i*.006,pan=float(r.uniform(-.55,.55)))
        if beat: P('home',t,F+('gummi1','gummi2')[(i//4)%2],-31,.02,0,.27,rate=.5+.03*(i//4))
    # on air
    P('live',.05,F+'torch1',-31,.03,0,.25,rate=.8); P('live',.05,W+'Glitch, Flicker, Text (52).wav',-36,.10,0,.45,lo=900,fo=.2); P('live',.30,W+'Power Up (1 sec).wav',-32,.28,0,1.3,fo=.5); M('live',.25,K+'victorabdo-spin-232536.mp3',.0,.35,.08,-40)
    for t0 in (.6,2.4):
        for i in range(5): pop(s,'live',t0+(0,.16,.29,.47,.62)[i],(6,3,11,9,8)[i],-35-i*.6,rate=(1,1.12,1.25,1.06,1.34)[i],pan=(-.3,.1,.35,-.1,.25)[i])
    # the game comes up on her screen, over her shoulder and in
    M('live',3.2,W+'Granular, Button, Select (2).wav',0,.37,.08,-36,pan=.2,rate=.8); P('live',3.08,K+'immersivecontrol-button-click-sound-463065.mp3',-33,.028,0,.3,pan=.1)
    M('live',4.2,K+'simple-whoosh-382724 (1).mp3',0,.5,.16,-27,rate=.55,pan=-.5,to=.3); M('live',4.55,GR+', Transform, Move, Splash  (38).wav',.1,1.7,.36,-30,rate=.85,fo=.7); P('live',4.62,W+'Impact, Sub, Drop.wav',-30,.02,0,1.8,fo=1.3,hi=480)
def game(s):
    """the real game. its own sounds (steps, pan, whisk, sofa, fish, the 10k moment) stay exactly where they happen; every move has its own air"""
    C=json.load(open('/tmp/claude-0/s/795634908458/scratchpad/tr/plan.json'))['clips']; P=lambda t,f,lv,*a,**k: s.play('game',t,f,lv,*a,**k); M=lambda t,f,a,z,at,lv,**k: s.move('game',t,f,a,z,at,lv,**k)
    if s.when('game',0) is None: return
    def own(i,a,z,lv,**k): c=C[i]; P(c['t']+a-c['in'],'game/'+c['f'],lv,a,a,z,**{**dict(fi=.05,fo=.12),**k})
    T=[c['t'] for c in C]; name=[c['f'] for c in C]; n=lambda k,j=0: [i for i,x in enumerate(name) if x==k][j]
    # the first night: keys, and a long way back
    P(.15,'game/01',-36,.4,.4,3.6,fi=.2,fo=.6,lo=500); M(1.9,GR+', Transform, Move, Splash (30).wav',0,1.95,.3,-40,rate=.62,fi=.5,fo=.9,pan=-.3,to=.3,hi=3200)
    # three times the glass finds something
    for (i,a,slide,grow) in ((n('04'),-1,('glass2',1.28,.85,1.75,1.1),(X,39.8,41.05,40.42,-28,.95)),(n('04',1),1,('glass3',.64,.45,1.3,.9),(W+'Countdown, Spin, Numbers (3).wav',0,.66,.57,-33,.8)),(n('02'),1,('glass1',1.34,.95,1.8,1.05),(X,28.4,30.0,29.0,-29,1.))):
        t=T[i]; f,at,x,z,r=slide; P(t-1.02,F+f,-33,at,x,z,rate=r,pan=-.55*a,to=0,fo=.25); P(t-.80,F+'glass4',-33,.46,.42,.9,rate=r*.95,fo=.3); f,x,z,at,lv,r=grow; M(t-.10,f,x,z,at,lv,rate=r,fo=.25); P(t-.02,W+'Impact, Sub, Drop.wav',-30,.02,0,1.5,fo=1.,hi=460); pop(s,'game',t-.55,(6,3,9)[(i>5)+(i>20)],-38,pan=.1,rate=.9)
    # through, sideways, through: nothing twice
    AIR=dict(push=[(X,0,.7,.43,-29,.9),(X,11.0,11.89,11.33,-30,.85),(X,6.0,6.8,6.55,-29,.8),(X,3.0,3.79,3.56,-29,.9),(Y,3.48,4.2,3.69,-30,.85),(GR+', Transform, Move, Splash  (71).wav',.1,1.0,.37,-28,.9),(X,16.0,16.72,16.6,-29,.9),(GR+', Transform, Move, Splash, Warps — wyx.motion.mp3',0,1.3,.1,-29,1.)],
             whip=[(K+'quick-double-swish-sfx-230502.mp3',0,.9,None,-29,.9),(X,4.55,5.0,4.78,-29,.85),(X,35.05,35.44,35.26,-29,.8),(X,14.65,15.03,14.85,-29,.85),(K+'glitch-fx-transitions-8-311809.mp3',0,.9,.23,-31,.8),(GR+', Transform, Move, Splash (9).wav',0,.54,.02,-31,.8),(K+'swoosh-014-383768 (2).mp3',0,.9,.29,-28,1.),(Y,4.4,5.41,4.78,-29,1.),(X,36.95,37.36,37.18,-30,.8)])
    for i,c in enumerate(C):
        w=c['way'][:4]; a=AIR.get(w)
        if not a: continue
        f,x,z,at,lv,r=a.pop(0)
        if at is None: e=raw(f).mean(1)[:int(z*SR)]; q=SR//50; e=(e[:len(e)//q*q].reshape(-1,q)**2).mean(1); at=(int(np.argmax(e))+.5)/50
        d={'whipl':(.6,-.6),'whipr':(-.6,.6)}.get(c['way'],(0,0)); M(T[i]-(.02 if w=='push' else .01),f,x,z,at,lv,rate=r,pan=d[0],to=d[1],fo=.2)
        if w=='push': P(T[i],W+'Impact, Sub, Drop.wav',-34,.02,0,.9,fo=.7,hi=380)
    # the street changes under her feet, she does not miss a step
    for k,i in enumerate((n('05b'),n('05c'),n('07a'),n('07c'))): P(T[i]-.30,K+('bubble-254777.mp3','bubble_pop_1-476367.mp3','creatorshome-plop-333525.mp3','bubble-254777.mp3')[k],-33,(.14,.05,.07,.14)[k],(.05,0,0,.05)[k],(.28,.3,.34,.28)[k],rate=(.8,.9,.7,.6)[k])
    for f,x in (('05a',2.2),('05b',4.0),('05c',5.2),('06a',3.0),('06b',3.2)): c=C[n(f)]; own(n(f),x-(.3 if f in('05b','05c') else 0),x+c['len'],-36,lo=350,pan=0)
    own(n('08a'),1.1,2.3,-40,lo=300); own(n('08b'),1.6,2.8,-40,lo=300)
    # the sofa lands, she loves it
    i=n('08c'); own(i,4.33,5.2,-24); P(T[i]+1.2,F+'notebook',-32,1.40,1.33,1.85,rate=.6); [pop(s,'game',T[i]+1.8+d,j,-34-k,rate=(1,1.12,1.25)[k],pan=(-.3,.1,.3)[k]) for k,(d,j) in enumerate(((0,6),(.13,3),(.27,11)))]
    # the kitchen
    own(n('07b'),2.1,3.2,-29); own(n('07a'),2.3,4.1,-28); own(n('07c'),3.8,5.05,-28)
    own(n('09a'),2.56,3.45,-31); i=n('09a'); P(T[i]+.95,K+'soft-ui-pop-light-minimal-click-451232.mp3',-33,.08,0,.3)
    i=n('10'); own(i,10.2,11.25,-25); P(T[i]+.86,K+'creatorshome-plop-333525.mp3',-30,.07,0,.34,rate=.8)
    i=n('14'); [pop(s,'game',T[i]+.6+d,j,-34-k*.5,rate=(1,1.1,1.2,1.33)[k],pan=(-.35,.3,-.1,.2)[k]) for k,(d,j) in enumerate(((0,9),(.15,6),(.3,3),(.6,11)))]
    # the town lights up
    i=n('04',1); r=np.random.default_rng(4); [pop(s,'game',T[i]+.3+k*.15,(3,6,11,0,9,2)[k%6],-39,rate=float(.9+.05*(k%8)),pan=float(r.uniform(-.6,.6))) for k in range(13)]
    own(n('12b'),4.5,6.3,-37)
    # the film on the screen changes
    i=n('12a'); P(T[i]+.60,W+'Glitch, Flicker, Text (2).wav',-35,.44,.40,.62,lo=900); P(T[i]+.60,F+'torch4',-36,.5,.42,.7,rate=.8); M(T[i+1]-.50,K+'whoosh-arrow-start-243483.mp3',.001,.5,.14,-31,rate=.45,hi=6000,fo=.3)
    # live
    i=n('02'); P(T[i]+.05,W+'Power Up (1 sec).wav',-32,.28,0,1.3,rate=.9,fo=.5); [pop(s,'game',T[i]+.2+d,j,-35,rate=(1,1.12,1.25,1.06,1.34,1.4)[k],pan=(-.3,.1,.35,-.1,.25,0)[k]) for k,(d,j) in enumerate(((0,6),(.25,3),(.4,11),(.7,9),(.9,8),(1.15,3)))]
    own(n('15'),1.9,4.7,-22,fi=.02,fo=.3)
def out(s):
    P=s.play; M=s.move
    P('wide',.02,'game/15',-27,4.72,4.72,6.9,fi=.02,fo=1.2); M('wide',.75,GR+' combo — wyx.motion.mp3',.3,1.7,1.0,-29,rate=.8,fo=.6); P('wide',.15,F+'glass4',-38,.38,.34,.9,rate=.7)
    for i in range(5): pop(s,'wide',2.45+(0,.13,.3,.42,.6)[i],(3,6,9,11,8)[i],-36,rate=(1.1,1.2,1,1.3,1.15)[i],pan=(.3,-.2,.1,-.35,.3)[i])
    M('out',1.0,GR+' combo 2 — wyx.motion.mp3',.3,3.2,.96,-29,rate=.8,fo=1.0); P('out',2.55,K+'bubble-254777.mp3',-36,.14,.05,.28,rate=.75); P('out',3.5,F+'thickpaper',-43,1.0,.5,1.6,hi=3000,fo=.4); P('out',3.62,F+'squeak3',-45,.61,.55,.72,rate=1.2,fo=.06)
    for i,t in enumerate((1.7,2.2,3.0,3.9,4.7)): pop(s,'out',t,(6,3,11,6,3)[i],-42,rate=(1.,1.1,.95,1.2,1.05)[i],pan=(.1,-.2,.2,-.1,.25)[i])
    M('out',5.85,X,8.0,9.0,8.4,-41,rate=.9) if False else None
    P('out',5.25,F+'torch1',-34,.03,0,.25,rate=.95,pan=.2); P('out',5.9,F+'thickpaper',-43,1.6,1.2,2.1,hi=3200,fo=.3); P('out',5.55,K+'soft-ui-pop-light-minimal-click-451232.mp3',-40,.08,0,.3,rate=.7); P('out',8.36,F+'torch3',-19,.27,.2,.6,pan=.1); P('out',8.40,W+'Impact, Sub, Drop.wav',-36,.02,0,1.2,fo=1.,hi=260)
    P('end',1.17,F+'torch3',-17,.27,.2,.6,rate=1.04,pan=.35); P('end',1.33,W+'Glitch, Flicker, Text (2).wav',-39,.46,.42,.62,pan=.3,lo=1500); P('end',1.43,F+'torch1',-33,.03,0,.25,pan=.35); P('end',1.43,W+'Impact, Sub, Drop.wav',-31,.02,0,2.0,fo=1.4,hi=420); M('end',1.6,K+'ui-sound-off-270300.mp3',.1,1.6,.32,-37,rate=.8,fo=.8)
    P('end',5.0,F+'thickpaper',-42,1.0,.5,1.6,hi=3200,pan=.5,fo=.3); P('end',6.14,F+'squeak2',-42,.24,.18,.33,rate=1.5,pan=.45,fo=.05); P('end',6.48,K+'creatorshome-plop-333525.mp3',-38,.07,0,.3,rate=1.1,pan=.45); P('end',7.2,F+'thickpaper',-43,1.6,1.2,2.1,hi=3200,pan=.5,fo=.3); P('end',8.37,F+'torch3',-17,.27,.2,.6,pan=.35)
