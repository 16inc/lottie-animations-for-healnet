# clean 4x enlargement of a picture, in overlapping tiles
import sys,cv2,numpy as np,torch,torch.nn as nn,torch.nn.functional as F
torch.set_num_threads(int(sys.argv[4]) if len(sys.argv)>4 else 4)
class D(nn.Module):
    def __init__(s,f=64,g=32):
        super().__init__(); s.conv1=nn.Conv2d(f,g,3,1,1); s.conv2=nn.Conv2d(f+g,g,3,1,1); s.conv3=nn.Conv2d(f+2*g,g,3,1,1); s.conv4=nn.Conv2d(f+3*g,g,3,1,1); s.conv5=nn.Conv2d(f+4*g,f,3,1,1)
    def forward(s,x):
        l=lambda t:F.leaky_relu(t,.2,True); a=l(s.conv1(x)); b=l(s.conv2(torch.cat((x,a),1))); c=l(s.conv3(torch.cat((x,a,b),1))); d=l(s.conv4(torch.cat((x,a,b,c),1))); return s.conv5(torch.cat((x,a,b,c,d),1))*.2+x
class R(nn.Module):
    def __init__(s): super().__init__(); s.rdb1=D(); s.rdb2=D(); s.rdb3=D()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class N(nn.Module):
    def __init__(s,n):
        super().__init__(); c=lambda a,b:nn.Conv2d(a,b,3,1,1); s.conv_first=c(3,64); s.body=nn.Sequential(*[R() for _ in range(n)]); s.conv_body=c(64,64); s.conv_up1=c(64,64); s.conv_up2=c(64,64); s.conv_hr=c(64,64); s.conv_last=c(64,3)
    def forward(s,x):
        l=lambda t:F.leaky_relu(t,.2,True); f=s.conv_first(x); f=f+s.conv_body(s.body(f)); f=l(s.conv_up1(F.interpolate(f,scale_factor=2))); f=l(s.conv_up2(F.interpolate(f,scale_factor=2))); return s.conv_last(l(s.conv_hr(f)))
i,n=int(sys.argv[1]),int(sys.argv[2]); torch.set_num_threads(1); k=torch.load('models/RealESRGAN_x4plus.pth',map_location='cpu',weights_only=True); net=N(23); net.load_state_dict(k.get('params_ema',k)); net.eval()
fg=cv2.imread('m_fg.png',0); T,P=160,10; J=[]
for nm in ('p1','sky1'):
    H,W=fg.shape
    for y in range(0,H,T):
        for x in range(0,W,T):
            if (nm=='p1' and (fg[y:y+T,x:x+T]>0).mean()>.004) or (nm=='sky1' and y<760): J.append((nm,y,x))
import os; os.makedirs('up',exist_ok=True); I={}
for nm,y,x in J[i::n]:
    if nm not in I: I[nm]=cv2.imread(nm+'.png').astype(np.float32)[...,::-1]/255
    im=I[nm]; y0,x0,y1,x1=max(0,y-P),max(0,x-P),min(H,y+T+P),min(W,x+T+P)
    with torch.inference_mode(): o=net(torch.from_numpy(im[y0:y1,x0:x1].copy()).permute(2,0,1)[None])[0].permute(1,2,0).numpy()
    ye,xe=min(H,y+T),min(W,x+T); cv2.imwrite(f'up/{nm}_{y}_{x}.png',(o[(y-y0)*4:(ye-y0)*4,(x-x0)*4:(xe-x0)*4].clip(0,1)*255+.5).astype(np.uint8)[...,::-1])
print('done',i,len(J))
