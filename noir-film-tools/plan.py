"""The order of the real game, in beats of 0.6 s. name, beats, where in the clip it starts, how it arrives, extras"""
import json,os; B=.6; H=os.path.dirname(os.path.abspath(__file__)); curve=json.load(open(H+'/curve01.json')); walk=[1.7,.508,.49]
L=[('01',8,0,'cut',dict(curve=curve,lift=[1.3,.8,3.4])),
 ('04',4,1.3,'a',dict(z=[1,1.2],at=[-.35,.3])),
 ('05a',3,2.2,'push',dict(crop=walk)),('05b',2,4.0,'iris',dict(crop=walk)),('05c',3,5.2,'iris',dict(crop=walk)),
 ('08a',2,1.1,'whipl',dict(crop=[1.35,.58,.42])),('08b',2,1.6,'whipl',dict(crop=[1.35,.56,.5])),('08c',4,3.2,'push',dict(crop=[1.42,.53,.47])),
 ('07b',2,2.1,'whipu',{}),('07a',3,2.3,'iris',dict(mid=[.5,.5])),('07c',2,3.8,'iris',dict(mid=[.5,.5])),
 ('09a',3,1.7,'whipr',{}),('10',3,9.5,'push',{}),('14',3,2.2,'whipd',dict(crop=[1.35,.5,.63])),
 ('04',4,6.0,'b',dict(z=[1.04,1.0])),
 ('06a',3,3.0,'push',dict(crop=[1.6,.508,.47])),('06b',3,3.2,'whipl',dict(crop=[1.6,.5,.47])),('06c',3,6.0,'whipr',dict(crop=[1.25,.45,.5])),
 ('11',4,5.0,'push',dict(crop=[1.3,.5,.45])),('13a',3,4.0,'whipu',{}),('13b',3,5.0,'push',dict(crop=[1.3,.5,.5])),
 ('12b',3,4.5,'whipl',dict(crop=[1.15,.5,.45])),('12a',3.5,1.25,'push',{}),
 ('01',2.5,7.6-1.5,'film',dict(z=[1.055,1.055],lift=[1.3,-9,-8])),('02',3,7.6,'c',dict(z=[1.055,1.055])),('15',5,1.7,'push',{})]
t=0; C=[]
for n,b,i,w,x in L: C.append({'f':n,'in':i,'len':round(b*B,4),'way':w,'t':round(t*B,4),**x}); t+=b
json.dump({'clips':C},open(H+'/plan.json','w'))
if __name__=='__main__': print(t,'beats',round(t*B,2),'s'); print(' '.join(f"{c['f']}@{c['t']:.1f}" for c in C))
