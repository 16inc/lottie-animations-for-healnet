from cams import make
LEN = 21.2; W0 = (.5, .5, 1.); WC = (.3925, .372, 1.80); A0 = (.5, .5, 1.25); A1 = (.452, .476, 1.425); CAN = (.40, .345, 2.2)
def site(u): f = (u + 1.25) * 60; return f if f <= 650 else 650 + (f - 650) * 3 if f < 671 else f + 42          # the fog after the can opens goes by three times as fast
def pages(u):
    u %= LEN; E = 19.95
    if u < E + .30: return [(min(1355, int(round(site(u)))), 1.)] if u < E + .22 else [(min(1355, int(round(site(u)))), 1 - (u - E - .22) / .08), (int(round((u - E) * 60)), (u - E - .22) / .08)]
    return [(int(round((u - E) * 60)), 1.)]
def fog(u):                                                             # a breath on the glass hides the change from the ice chest back to the first page
    u = u % LEN - 19.95; sm = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(min(1., max(0., x))); return sm(u / .24) * (1 - sm((u - .28) / .55))
def burst(u):                                                           # the can goes off: mist shoots out of the lid and covers the glass. (page before, page after, how far it got)
    f = (u + 1.25) * 60
    if not 633 <= f < 651: return None
    x = (f - 633) / 18; return min(638, int(round(f))), max(641, int(round(site(u)))), 1 - (1 - x) ** 1.7
camera = make([('mW', -1, 3.30, [(0, 0, W0, 3), (1.22, 1.92, WC, 3.2)]), ('mA', 3.30, 5.22, [(0, 0, A0, 3)]), ('mW', 5.22, 12.45, [(0, 0, WC, 3), (9.27, 9.53, CAN, 2.4), (10.02, 10.52, WC, 2.8), (11.22, 11.88, W0, 3.2)]), ('mA', 12.45, 14.80, [(0, 0, A1, 3)]), ('mW', 14.80, 99, [(0, 0, WC, 3), (19.02, 19.72, W0, 3.2)])])
HOME = {'mW': W0, 'mA': A0}
LIGHT = {'mW': dict(sun=(1, 1, 1), key=(1, 1, 1), fill=(1, 1, 1), env=(1, 1, 1), win=(1, 1, 1)), 'mA': dict(sun=(1, 1, 1), key=(1, 1, 1), fill=(1, 1, 1), env=(1, 1, 1), win=(1, 1, 1))}
GLOW, SCREEN, EXP, BLOOM, KNEE, SAT, VIG, GRAIN = .9, .95, 1.0, .5, .74, 1.08, .10, .004
SKY = ('#3C9BF2', '#8CC9FF', '#FFD3E8')
PAL = {'B': ('#FFFFFF', '#9CCBF8', '#FFE3F0'), 'K': ('#FFC9E1', '#EE93C0', '#FFE6F2')}
CLOUDS = {   # sprite, x, y, width, colours, blur, flip, drift, depth
 'mW_far': [(1, .16, .16, .50, 'B', 7, 0, .012, .5), (3, .86, .13, .46, 'B', 7, 0, -.010, .5), (0, .93, .40, .62, 'K', 5, 1, .012, .6), (4, .00, .44, .66, 'B', 5, 0, .010, .6), (5, .74, .50, .40, 'B', 4, 0, -.010, .65), (0, .52, .07, .55, 'K', 8, 1, .010, .45)],
 'mW_mid': [(1, .74, .665, .34, 'B', 2, 0, .006, .9), (4, .97, .62, .40, 'K', 2, 1, -.006, .9), (1, .28, .685, .34, 'K', 2, 1, .005, .9), (0, .06, .655, .42, 'B', 2, 0, .006, .9), (3, .52, .70, .30, 'B', 2, 0, -.005, .9)],
 'mW_near': [(4, .66, 1.115, .44, 'K', 9, 1, .010, 1.45), (1, .36, 1.085, .50, 'B', 9, 1, -.012, 1.5), (0, -.01, 1.045, .52, 'K', 9, 0, .014, 1.5), (4, 1.02, 1.125, .50, 'B', 9, 0, -.012, 1.5)],
 'mA_far': [(0, .86, .36, .70, 'B', 6, 1, .012, .5), (4, .02, .40, .62, 'K', 6, 0, -.010, .5), (1, .46, .10, .60, 'B', 8, 0, .010, .45), (3, .95, .10, .46, 'K', 8, 1, -.010, .45), (5, .70, .55, .40, 'K', 5, 0, .010, .6)],
 'mA_mid': [(1, .92, .66, .44, 'B', 2, 0, .006, .9), (4, .73, .60, .34, 'K', 2, 1, -.006, .9), (0, .03, .55, .38, 'B', 2, 0, .006, .9), (1, .22, .595, .30, 'K', 2, 1, -.005, .9)],
 'mA_near': [(0, 1.03, 1.06, .56, 'K', 11, 1, -.014, 1.5), (4, -.03, 1.10, .50, 'B', 11, 0, .014, 1.5)]}
PUNCH, PGAIN = 1.13, 1.06
for n_ in ('mA_far', 'mA_mid', 'mA_near'): CLOUDS[n_] = [(i, .5 + (x - .5) / 1.25, .5 + (y - .5) / 1.25, w / 1.25, *r) for i, x, y, w, *r in CLOUDS[n_]]
