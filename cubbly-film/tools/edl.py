"""The cut: which scene plays when, and how each one hands over to the next. Shared by cut.py (picture) and sound.py (sound)."""
import os, json, glob
B = os.environ.get('BUILD', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../build')); L = os.environ.get('LAYERS', B + '/lay'); K = os.environ.get('COMPS', B + '/comp')
# name, folder, frames used, how it leaves, frames of overlap with the next one
CUT = [('A', f'{K}/A', 415, None, 0), ('F', f'{L}/F', 453, None, 0), ('V', f'{L}/V', 456, None, 0), ('N', f'{L}/N', 141, 'whip-right', 26), ('P', f'{K}/P', 528, None, 0), ('G', f'{L}/G', 816, None, 0),
       ('C', f'{L}/C', 702, 'whip-down', 26), ('H', f'{K}/H', 450, 'whip-right', 26), ('B', f'{K}/B', 420, 'leaves', 40), ('R', f'{L}/R', 501, None, 0), ('E', f'{K}/E', 234, None, 0)]
START, f = {}, 0
for n, d, c, x, o in CUT: START[n] = f; f += c - o
TOTAL = f + CUT[-1][4]
if __name__ == '__main__':
    for n, d, c, x, o in CUT: print(f'{n} {START[n]:5d} {START[n]/60:6.2f}s  {c:4d} frames, {len(glob.glob(d + "/0*.jpg")):4d} ready  {x or "cut"}')
    print(TOTAL, round(TOTAL / 60, 2), 's')
