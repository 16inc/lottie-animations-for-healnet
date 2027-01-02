import sys,json; sys.path.insert(0,'..'); sys.path.insert(0,'../py')
import shape,re,pathops
def clean(d):
    """one clean outline: joins overlapping strokes"""
    p=pathops.Path(); pen=p.getPen(); n=[float(x) for x in re.findall(r'-?\d+\.?\d*',d)]; i=0; cur=None; open_=False
    for c in re.findall(r'[MLQCZ]',d):
        if c=='M': pen.moveTo((n[i],n[i+1])); i+=2; open_=True
        elif c=='L': pen.lineTo((n[i],n[i+1])); i+=2
        elif c=='Q': pen.qCurveTo((n[i],n[i+1]),(n[i+2],n[i+3])); i+=4
        elif c=='C': pen.curveTo((n[i],n[i+1]),(n[i+2],n[i+3]),(n[i+4],n[i+5])); i+=6
        else: pen.closePath()
    p.simplify(fix_winding=True,keep_starting_points=False); out=[]
    from fontTools.pens.recordingPen import RecordingPen; r=RecordingPen(); p.draw(r); last=(0,0)
    for op,a in r.value:
        if op=='moveTo': out.append('M%.1f %.1f'%a[0]); last=a[0]
        elif op=='lineTo': out.append('L%.1f %.1f'%a[0]); last=a[0]
        elif op=='curveTo': out.append('C%.1f %.1f %.1f %.1f %.1f %.1f'%(a[0]+a[1]+a[2])); last=a[2]
        elif op=='qCurveTo':
            o=list(a[:-1]); e=a[-1]
            for k,q in enumerate(o):
                t=e if k==len(o)-1 else ((q[0]+o[k+1][0])/2,(q[1]+o[k+1][1])/2); out.append('Q%.1f %.1f %.1f %.1f'%(q+t)); last=t
        elif op=='closePath': out.append('Z')
    return ''.join(out)
W={}
for key,text,wght in json.load(open(sys.argv[1])):
    r=shape.shape(text,wght)
    for g in r['glyphs']: g['d']=clean(g['d']) if g['d'] else ''
    W[key]=r
json.dump(W,open(sys.argv[2],'w'),ensure_ascii=False); print({k:(v['w'],[g['g'] for g in v['glyphs']]) for k,v in W.items()})
