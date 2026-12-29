"""The film's camera moves, one matrix per frame at 60 fps -> shots.json"""
import json, math, os, numpy as np
def look(eye, tgt, roll=0.0):
    e, t = np.array(eye, float), np.array(tgt, float); f = t - e; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll)); r, u = c * r + s * u, -s * r + c * u
    return [[r[0], u[0], -f[0], e[0]], [r[1], u[1], -f[1], e[1]], [r[2], u[2], -f[2], e[2]], [0, 0, 0, 1]]
sm = lambda x: max(0, min(1, x)); io = lambda x, p=3: (sm(x) ** p) / (sm(x) ** p + (1 - sm(x)) ** p); mix = lambda a, b, k: [x + (y - x) * k for x, y in zip(a, b)]; out = lambda x, p=4: 1 - (1 - sm(x)) ** p
SHOTS = {}
SUN = [0.52, 0.80, -0.32]
def shot(name, n, fn, lens=50, sun=SUN, fstop=0):
    cam = []
    for i in range(n):
        eye, tgt, extra = (*fn(i / 60), {})[:3]; cam.append({'m': look(eye, tgt, extra.get('roll', 0)), 'focus': extra.get('focus', float(np.linalg.norm(np.array(eye) - np.array(tgt)))), **({'lens': extra['lens']} if 'lens' in extra else {})})
    SHOTS[name] = {'lens': lens, 'sun': sun, 'fstop': fstop, 'cam': cam}
REF_E, REF_T = [0.0, -3.02, 0.335], [0.0, 0.0, 0.205]                       # the reference's own framing
FULL = 0.5988 * 50 / 36                                                     # how far back the display's picture exactly fills the frame
SC = [0.0, -0.20, 0.122 + 0.181]; _t = math.radians(-2); _n = [0, -math.cos(_t), -math.sin(_t)]          # the display's middle and which way it faces
FILL_E = [SC[0], SC[1] + _n[1] * (FULL + 0.00135), SC[2] + _n[2] * (FULL + 0.00135)]
def seg(t, keys):
    """holds joined by strongly eased snaps: keys = [(arrive, eye, target, seconds of travel, power)]"""
    e, g = keys[0][1], keys[0][2]
    for (t1, e1, g1, d, p) in keys[1:]:
        if t < t1 - d: break
        k = io((t - (t1 - d)) / d, p); e, g = mix(e, e1, k), mix(g, g1, k)
    return e, g
# A: two lines on the wall, crash back to the desk, then into the display until it is the whole picture
W1, W2 = [-0.72, -1.02, 0.86], [0.50, -1.02, 0.86]
A = [(0, W1, [W1[0], 0, W1[2]], 0, 3), (2.05, W2, [W2[0], 0, W2[2]], 0.75, 3.2), (4.25, REF_E, REF_T, 1.0, 3.2), (6.9, FILL_E, SC, 1.05, 3.0)]
shot('A', 415, lambda t: seg(t, A))
# E: the end, from the display back out to the same frame
EE = [(0, FILL_E, SC, 0, 3), (1.15, REF_E, REF_T, 1.1, 3.0)]
shot('E', 234, lambda t: seg(t, EE))
# B: low across the desk, then in over the keys, then round the display's right side
B1, B2, B3 = ([-0.86, -0.98, 0.115], [0.10, -0.12, 0.185]), ([0.74, -0.86, 0.40], [0.06, -0.16, 0.235]), ([-0.02, -1.45, 0.52], [0.0, -0.1, 0.27])
B = [(0, *B1, 0, 3), (3.0, *B2, 0.9, 3.2), (6.0, *B3, 0.9, 3.2)]
def bfn(t):
    e, g = seg(t, B); d = 0.10 * out(t / 3.0, 2) if t < 2.1 else 0.10; return [e[0] + d - 0.05, e[1], e[2]], g
shot('B', 420, bfn, 38)
# P: print to print, a small turn into each, then back until all nine are there, then into the middle one
import importlib.util
PX, PZ, D = 0.98, 0.70, 1.62; pos = lambda i: (((i % 3) - 1) * PX, (1 - i // 3) * PZ + 1.6); ORDER = [0, 1, 2, 5, 8, 7, 6, 3]; STEP = 0.72; P = []
for n, i in enumerate(ORDER):
    x, z = pos(i); s_ = -1 if n % 2 else 1; P.append((0.30 + n * STEP if n else 0, [x + 0.20 * s_, -D, z - 0.13], [x, 0, z - 0.072], 0.46 if n else 0, 3.0))
T0 = 0.30 + 8 * STEP; P += [(T0 + 0.50, [0.0, -5.35, 1.52], [0, 0, 1.58], 0.95, 3.0), (T0 + 2.55, [0, -0.64 * 50 / 36 - 0.0128, 1.6], [0, 0, 1.6], 0.80, 3.4)]
shot('P', int((T0 + 2.75) * 60), lambda t: seg(t, P)); SHOTS['P']['set'] = 'posters'
# H: words on the wall, down to both hands, in on one phone, across to the other, and back out
H1, H2, H3, H4 = ([0.0, -0.34, 0.45], [0.0, 0.21, 0.47]), ([0.0, -0.545, -0.040], [0.0, 0.0, -0.004]), ([-0.118, -0.300, 0.018], [-0.062, 0.0, 0.026]), ([0.118, -0.300, 0.018], [0.062, 0.0, 0.024])
HH = [(0, *H1, 0, 3), (1.95, *H2, 0.85, 3.2), (3.65, *H3, 0.70, 3.2), (5.25, *H4, 0.80, 3.2), (6.75, *H2, 0.70, 3.2)]
shot('H', 450, lambda t: seg(t, HH), 50)
shot('ref', 1, lambda t: (REF_E, REF_T)); shot('low', 1, lambda t: B1, 38); shot('wall9', 1, lambda t: ([0.0, -4.15, 1.56], [0, 0, 1.6])); SHOTS['wall9']['set'] = 'posters'
KEYS = {'H': [0, 88, 96, 118, 200, 222, 290, 318, 405], 'A': [0, 100, 123, 214, 224, 232, 255, 376, 386, 396, 414], 'B': [0, 70, 150, 160, 180, 330, 341, 360], 'P': [0, 61, 104, 147, 191, 234, 277, 320, 362, 395, 484, 500, 512]}
SHOTS = {k: v for k, v in SHOTS.items()}
if __name__ == '__main__': json.dump(SHOTS, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.json'), 'w')); json.dump(KEYS, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'keys.json'), 'w')); print({k: len(v['cam']) for k, v in SHOTS.items()})
