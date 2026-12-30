import cv2,numpy as np; from lama import lama
src=cv2.imread('src.png'); H,W=src.shape[:2]; m=cv2.imread('m_her.png',0); half=cv2.resize(cv2.imread('p_half.png'),(W,H),interpolation=cv2.INTER_CUBIC); full=cv2.imread('p_full.png')
f=cv2.GaussianBlur((cv2.erode(m,np.ones((7,7),np.uint8))>0).astype(np.float32),(0,0),2)[...,None]; P=np.where(m[...,None]>0,half,src).astype(np.float32); P=P.clip(0,255).astype(np.uint8); cv2.imwrite('p0.png',P)
lum=cv2.cvtColor(P,cv2.COLOR_BGR2GRAY).astype(np.float32)
reg=np.zeros((H,W),np.uint8)
def poly(p): cv2.fillPoly(reg,[np.array(p)],255)
poly([(0,0),(836,0),(840,60),(800,104),(730,70),(640,40),(560,60),(548,110),(400,120),(395,210),(305,280),(275,360),(150,400),(100,430),(0,360)])   # the branch
poly([(0,475),(170,500),(310,525),(312,480),(400,480),(470,590),(470,650),(560,645),(585,600),(620,575),(660,575),(730,660),(745,712),(860,700),(870,660),(960,655),(1000,690),(1090,660),(1290,600),(1340,540),(1340,350),(1480,330),(1480,250),(1540,180),(1672,180),(1672,941),(0,941)])
floor=np.zeros((H,W),np.uint8); cv2.fillPoly(floor,[np.array([(0,520),(300,560),(350,650),(420,680),(600,740),(740,745),(1000,740),(1300,720),(1390,690),(1672,640),(1672,941),(0,941)])],255)
loc=cv2.dilate(cv2.GaussianBlur(lum,(0,0),3),np.ones((61,61),np.uint8)); dark=((lum<.62*loc)&(reg>0))|(floor>0)
g=cv2.morphologyEx(dark.astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); g=cv2.dilate(g,np.ones((9,9),np.uint8)); g=cv2.bitwise_and(g,cv2.dilate(reg,np.ones((9,9),np.uint8)))
# lamp and pole
cv2.fillPoly(g,[np.array([(1342,350),(1430,358),(1432,336),(1456,336),(1475,500),(1500,700),(1440,700),(1436,392),(1400,392),(1380,404),(1342,392)])],255)
bl=cv2.GaussianBlur(lum,(0,0),4); st=((lum-bl>5)&(reg==0)&(np.arange(H)[:,None]<330)&~((np.arange(H)[:,None]>170)&(np.arange(W)[None]<960))).astype(np.uint8)*255; st=cv2.dilate(st,np.ones((7,7),np.uint8)); cv2.imwrite('m_star.png',st)
cv2.line(g,(655,160),(850,72),255,13); cv2.circle(g,(1457,88),66,255,-1); allm=cv2.bitwise_or(g,st); cv2.imwrite('m_fg.png',g)
s=cv2.resize(P,(W//2,H//2),interpolation=cv2.INTER_AREA); ms=(cv2.resize(allm,(W//2,H//2),interpolation=cv2.INTER_AREA)>8).astype(np.uint8)*255; a=lama(s,ms); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); K=np.where(allm[...,None]>0,a,P); cv2.imwrite('sky0.png',K)
v=P.copy(); v[allm>0]=(v[allm>0]*.5+np.array([60,220,60])*.5).astype(np.uint8); cv2.imwrite('t_sky.jpg',np.concatenate([v,K],0))
