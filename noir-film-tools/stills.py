"""a clip along its curve as numbered jpgs for the picture on her monitor: stills.py folder clip curve.json|start from to"""
import sys,json,cv2; sys.path.insert(0,'/tmp/claude-0/s/795634908458/scratchpad/tr'); import game,os
out,clip,cur,a,b=sys.argv[1:]; a,b=float(a),float(b); c={'pre':0,'curve':json.load(open(cur))} if cur.endswith('json') else {'pre':0,'in':float(cur)}; os.makedirs(out,exist_ok=True)
C=game.Clip(game.find(clip),c); n=0; i0=round(a*60)
for i in range(i0,round(b*60)):
    n+=1; cv2.imwrite(f'{out}/{n:04d}.jpg',game.view(C.at(i)),[1,96])
C.close(); print(n,'frames')
