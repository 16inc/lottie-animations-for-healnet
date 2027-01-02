import subprocess,re,html,concurrent.futures as C
ids='410359 708667 706439 457207 581404 454015 269615 272496 416416 164421 560352 484920 751976 551680 426632 653869 444426 486377 659932 659931 145385 332674 332684 332686 332685 332673 332672 332675 740294 369638 148796 489752 489757 489729 489755 590157 590154 590155 511639 484961 484933 842183 638380 676350 676351 882279 49961 49962 484892'.split()
def g(i):
    h=subprocess.run(['curl','-sL','-m','25',f'https://freesound.org/s/{i}/'],capture_output=True,text=True).stdout
    t=re.search(r'<title>(.*?)</title>',h,re.S); a=re.search(r'/people/([^/]+)/sounds/'+i,h); l=re.search(r'creativecommons\.org/([a-z]+/[a-z0-9-]+)',h); return i,html.unescape(t.group(1).strip()) if t else '?',a.group(1) if a else '?',l.group(1) if l else '?'
with C.ThreadPoolExecutor(4) as e: R=list(e.map(g,ids))
open('foley_credits.txt','w').write('\n'.join(' | '.join(r) for r in R))
for r in R: print(*r,sep=' | ')
