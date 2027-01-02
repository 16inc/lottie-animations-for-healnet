"""contact sheet of a span of a video: scrub.py in.mp4 out.jpg from to fps cols w"""
import sys,subprocess,math,numpy as np
from PIL import Image,ImageDraw
i,o=sys.argv[1:3]; a,b,f=map(float,sys.argv[3:6]); c,w=map(int,sys.argv[6:8]); h=round(w*9/16/2)*2; w=w//2*2
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',i,'-vf',f'fps={f},scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout,np.uint8).reshape(-1,h,w,3)
n=len(x); r=math.ceil(n/c); S=Image.new('RGB',(c*(w+2),r*(h+2)),(70,0,70)); d=ImageDraw.Draw(S)
for k in range(n): p=(k%c*(w+2),k//c*(h+2)); S.paste(Image.fromarray(x[k]),p); d.rectangle((p[0],p[1],p[0]+34,p[1]+11),fill=(0,0,0)); d.text((p[0]+2,p[1]),f'{a+k/f:.2f}',fill=(255,255,0))
S.save(o,quality=88); print(n,S.size)
