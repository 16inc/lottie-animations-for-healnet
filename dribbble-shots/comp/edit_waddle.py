from cams import make
LEN = 17.4; W0 = (.5, .5, 1.); WC = (.628, .372, 1.84); B0 = (.5, .5, 1.)
def pages(u):
    u %= LEN; f = int(round((u + .4) * 60)); E = 17.0
    if u < E: return [(f, 1.)]
    k = (u - E) / .4; k = k * k * (3 - 2 * k); return [(min(1067, f), 1 - k), (int(round((u - E) * 60)), k)]
camera = make([('wW', -1, 5.25, [(0, 0, W0, 3), (1.25, 1.95, WC, 3.2)]), ('wB', 5.25, 7.0, [(0, 0, B0, 3)]), ('wW', 7.0, 8.55, [(0, 0, WC, 3)]), ('wB', 8.55, 10.45, [(0, 0, B0, 3)]), ('wW', 10.45, 99, [(0, 0, WC, 3), (15.30, 16.02, W0, 3.2)])])
HOME = {'wW': W0, 'wB': B0}; CLOUDS = None
one = (1, 1, 1); LIGHT = {n: dict(moon=one, torch=one, env=one, rim=one) for n in ('wW', 'wB')}; AIR = ((1, 1, 1), (1, 1, 1))
GLOW, SCREEN, EXP, BLOOM, KNEE, SAT, VIG, GRAIN = 2.2, 1.0, 1.0, .9, .74, 1.05, .30, .008
PUNCH, PGAIN = 1.0, 1.12
