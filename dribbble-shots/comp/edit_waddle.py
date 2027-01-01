from cams import make
LEN = 17.8; W0 = (.5, .5, 1.); WC = (.628, .372, 1.84); B0 = (.512, .5, 1.13)
B = 10000                                               # 10000 + n = frame n of the second take, which runs straight through the loop point
def pages(u):
    f = int(round(((u % LEN) + .4) * 60)) % 1068; sm = lambda x: x * x * (3 - 2 * x)
    if 920 <= f < 926: k = sm((f - 920 + 1) / 7); return [(f, 1 - k), (B + f, k)]
    if f >= 926 or f < 164: return [(B + f, 1.)]
    if f < 178: k = sm((f - 164 + 1) / 15); return [(B + f, 1 - k), (f, k)]
    return [(f, 1.)]
camera = make([('wW', -1, 5.25, [(0, 0, W0, 3), (1.25, 1.95, WC, 3.2)]), ('wB', 5.25, 7.0, [(0, 0, B0, 3)]), ('wW', 7.0, 8.55, [(0, 0, WC, 3)]), ('wB', 8.55, 10.45, [(0, 0, B0, 3)]), ('wW', 10.45, 99, [(0, 0, WC, 3), (15.30, 16.02, W0, 3.2)])], floor=.88)
HOME = {'wW': W0, 'wB': B0}; CLOUDS = None
one = (1, 1, 1); LIGHT = {n: dict(moon=(1.15, 1.15, 1.15), torch=(1.25, 1.32, 1.55), env=one, rim=one) for n in ('wW', 'wB')}; AIR = ((5, 5, 5), (.30, .30, .30))
GLOW, SCREEN, EXP, BLOOM, KNEE, SAT, VIG, GRAIN = 3.2, 1.0, 1.0, .9, .74, 1.05, .30, .008
PUNCH, PGAIN = .84, 1.22
