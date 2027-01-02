"""Search freesound for CC0 recordings: python3 -I fs.py "query" ..."""
import sys,re,html,subprocess,urllib.parse as U,json,concurrent.futures as C
def go(q):
    u='https://freesound.org/search/?'+U.urlencode({'q':q,'f':'license:"Creative Commons 0" duration:[0 TO 12]','s':'Rating (highest first)','g':'0'})
    h=subprocess.run(['curl','-s','-m','25',u],capture_output=True,text=True).stdout
    out=[]
    for m in re.finditer(r'<div[^>]*class="bw-player"[^>]*>|<div[^>]*data-sound-id="\d+"[^>]*>',h):
        t=m.group(0); d=dict(re.findall(r'data-([a-z0-9-]+)="([^"]*)"',t))
        if 'mp3' in d and d.get('sound-id') not in [o[0] for o in out]: out.append((d['sound-id'],html.unescape(d.get('title','')),round(float(d.get('duration',0)),1),d['mp3'],d.get('num-downloads','')))
    return q,out
with C.ThreadPoolExecutor(5) as e:
    for q,o in e.map(go,sys.argv[1:]):
        print('##',q)
        for x in o[:9]: print('  ',*x[:3],x[3])
