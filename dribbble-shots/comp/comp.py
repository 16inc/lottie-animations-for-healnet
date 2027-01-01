"""python3 comp.py <misty|waddle> still <t,t,...> <outdir>      |      python3 comp.py <site> film <from> <to> <out.mkv>"""
import sys, os, math, subprocess, numpy as np, cv2; cv2.setNumThreads(1)
P = '/tmp/claude-0/s/795634908458/scratchpad/db/'; R = os.environ.get('SETDIR', P + 'r/set/'); W, H = int(os.environ.get('PW', 1600)), int(os.environ.get('PW', 1600)) * 3 // 4; SITE = sys.argv[1]; sys.path.insert(0, P + 'comp'); E = __import__('edit_' + SITE)
LUT = ((np.arange(256) / 255.) ** 2.2).astype(np.float32); lin = lambda im: LUT[im]; hexl = lambda h: (np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255) ** 2.2
io = lambda x, p: (lambda x: x ** p / (x ** p + (1 - x) ** p))(min(1., max(0., x))); sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a))))
class Set:
    def __init__(s, n):
        d = np.load(R + n + '.npz'); f = lambda k: d[k].astype(np.float32); s.n = n; s.q = f('quad'); mix = E.LIGHT[n]; s.h, s.w = d['alpha'].shape; b = sum(f(g) * np.array(v, np.float32) for g, v in mix.items() if g in d.files); s.a = f('alpha'); s.ms = f('ms'); s.mf = f('mf') if 'mf' in d.files else None
        s.Z = np.stack([f(f'z{i:02d}') for i in range(12)]); k = W / s.w; sz = (W, H); s.L = [(1., b, s.a, s.ms, s.mf), (k, *[None if x is None else cv2.resize(x, sz, interpolation=cv2.INTER_AREA) for x in (b, s.a, s.ms, s.mf)])]
        s.v = None
        if 'v_torch' in d.files: s.v = cv2.GaussianBlur(cv2.resize(f('v_torch') * np.array(E.AIR[0], np.float32) + f('v_moon') * np.array(E.AIR[1], np.float32), (800, 600), interpolation=cv2.INTER_CUBIC), (0, 0), 3)
SETS = {}
def theset(n):
    if n not in SETS: SETS[n] = Set(n)
    return SETS[n]
ch = lin(cv2.imread(P + f'chrome/{SITE}.png')[..., ::-1]); hole = cv2.GaussianBlur((cv2.imread(P + f'chrome/{SITE}.png').max(-1) < 3).astype(np.float32), (0, 0), .6); hole[:100] = 0; hole[:, :100] = 0; hole = hole[100:1135, 104:1944, None]
PL = (LUT ** E.PUNCH * E.PGAIN).astype(np.float32)
def page(f): return PL[cv2.resize(cv2.imread(P + (f'r/{SITE}/{f:04d}.jpg' if f < 10000 else f'r/{SITE}_b/{f - 10000:04d}.jpg')), (1840, 1035), interpolation=cv2.INTER_AREA)[..., ::-1]]
_y, _x = np.mgrid[0:1035, 0:1840].astype(np.float32); BREATH = (1.15 - .55 * np.sqrt(((_x - 920) / 1000) ** 2 + ((_y - 560) / 640) ** 2)); _n = cv2.GaussianBlur(cv2.resize(np.random.default_rng(5).normal(0, 1, (26, 46)).astype(np.float32), (1840, 1035), interpolation=cv2.INTER_CUBIC), (0, 0), 20); BREATH = BREATH + .10 * _n / _n.std(); MIST = hexl('#DCEBF8')
_R = np.sqrt((_x - 925) ** 2 + ((_y - 470) * 1.1) ** 2) / 1040
def desk(u):
    im = None
    for f, k in E.pages(u):
        if k > 0: g = page(f); im = g * k if im is None else im + g * k
    q = E.burst(u % E.LEN) if hasattr(E, 'burst') else None
    if q:
        A, B = page(q[0]), page(q[1]); R = q[2] * 1.80; rr = _R * (1 + .16 * _n / _n.std()) ; m = np.clip((R - rr) / .16, 0, 1); m = (m * m * (3 - 2 * m))[..., None]; h = np.clip((R + .10 - rr) / .30, 0, 1)[..., None] ** 2 * .75 * (1 - q[2] ** 4)
        im = A * (1 - m) + B * m; im = im * (1 - h) + np.float32([.97, .985, 1.]) * h
    a = E.fog(u) if hasattr(E, 'fog') else 0
    if a > .002: a_ = BREATH * a * 1.6; a_ = np.clip(a_, 0, 1)[..., None]; lo = cv2.resize(im, (460, 259), interpolation=cv2.INTER_AREA); lo = cv2.GaussianBlur(lo, (0, 0), 9); im = im * (1 - a_) + (cv2.resize(lo, (1840, 1035), interpolation=cv2.INTER_LINEAR) * .30 + MIST * .70) * a_
    d = ch.copy(); d[100:1135, 104:1944] = d[100:1135, 104:1944] * (1 - hole) + im * hole; return d
SQ = np.float32([[0, 0], [2048, 0], [2048, 1152], [0, 1152]])
def view(s, v):                                     # v = (centre x, centre y, zoom) in the set's own 0..1 picture
    k = v[2] * W / s.w; return np.float32([[k, 0, W / 2 - v[0] * s.w * k], [0, k, H / 2 - v[1] * s.h * k], [0, 0, 1]])
def warp(im, M, k0=1., inter=cv2.INTER_LINEAR): A = (M @ np.diag([1 / k0, 1 / k0, 1]))[:2]; return cv2.warpAffine(im, A, (W, H), flags=inter, borderMode=cv2.BORDER_REFLECT_101)
if E.CLOUDS:
    at = cv2.imread(P + 'sites/misty/src/assets/3d/clouds.webp', -1).astype(np.float32)[..., [2, 1, 0, 3]] / 255; cell = [at[r * 576:(r + 1) * 576, c * 768:(c + 1) * 768] for r in range(2) for c in range(3)]
    def relit(i, key, fill, rim, blur, flip):
        c = cell[i][:, ::-1] if flip else cell[i]; col = c[..., :1] * hexl(key) * .95 + c[..., 1:2] * hexl(fill) * .62 + c[..., 2:3] * hexl(rim) * .55; a = c[..., 3:]; o = np.concatenate([col * a, a], -1); return cv2.GaussianBlur(cv2.copyMakeBorder(o, 90, 90, 90, 90, cv2.BORDER_CONSTANT), (0, 0), blur) if blur else cv2.copyMakeBorder(o, 90, 90, 90, 90, cv2.BORDER_CONSTANT)
    SPR = {n: [(relit(i, *E.PAL[p], bl, fl), x, y, w, dx, par) for i, x, y, w, p, bl, fl, dx, par in L] for n, L in E.CLOUDS.items()}
    def clouds(n, v, v0, u):
        acc = np.zeros((H, W, 4), np.float32)
        for sp, x, y, w, dx, par in SPR[n]:
            per = E.LEN; x = x + dx * math.sin(2 * math.pi * u / per + x * 9); y = y + .004 * math.sin(4 * math.pi * u / per + x * 23); z = (v[2] / v0[2]) ** par * v0[2]; k = w * W * z / 768; cx, cy = W / 2 + (x - v[0]) * W * z, H / 2 + (y - v[1]) * H * z; h_, w_ = sp.shape[:2]
            if abs(cx - W / 2) > W / 2 + k * w_ / 2 or abs(cy - H / 2) > H / 2 + k * h_ / 2: continue
            o = cv2.warpAffine(sp, np.float32([[k, 0, cx - k * w_ / 2], [0, k, cy - k * h_ / 2]]), (W, H), flags=cv2.INTER_LINEAR); acc = acc * (1 - o[..., 3:]) + o
        return acc
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; SKY = [hexl(c) for c in E.SKY]; sky = np.where(yy < .5, SKY[0] + (SKY[1] - SKY[0]) * (yy / .5), SKY[1] + (SKY[2] - SKY[1]) * ((yy - .5) / .5)) * np.ones((H, W, 1), np.float32)
def one(cam, v, D, u):
    s = theset(cam); M = view(s, v); lo = v[2] * W / s.w < .8; k0, b, a, ms, mf = s.L[1 if lo else 0]; X = warp(b, M, k0); al = warp(a, M, k0)[..., None]; cz = np.stack([D[j * 384:(j + 1) * 384, i * 512:(i + 1) * 512].mean((0, 1)) for j in range(3) for i in range(4)]) * E.GLOW
    X = X + warp(np.einsum('zhwc,zc->hwc', s.Z, cz.astype(np.float32), optimize=True), M, .5) * (1 - .98 * warp(ms, M, k0)[..., None]); avg = cz.mean(0)
    HM = M @ cv2.getPerspectiveTransform(SQ, s.q); wd = np.linalg.norm(cv2.perspectiveTransform(SQ[None, :2], HM)[0, 1] - cv2.perspectiveTransform(SQ[None, :2], HM)[0, 0]); src = D
    if wd < 1150: src = cv2.resize(D, (1024, 576), interpolation=cv2.INTER_AREA); HM = HM @ np.diag([2., 2., 1.])
    scr = cv2.warpPerspective(src, HM.astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = warp(ms, M, k0)[..., None]; X = X + scr * m * E.SCREEN
    if E.CLOUDS:
        v0 = E.HOME[cam]; far = clouds(cam + '_far', v, v0, u); B = sky * (1 - far[..., 3:]) + far[..., :3]; X = X + B * (1 - al); mid = clouds(cam + '_mid', v, v0, u); f = warp(mf, M, k0)[..., None]; ma = mid[..., 3:]
        sh = cv2.GaussianBlur(cv2.resize(ma, (400, 300)), (0, 0), 9); sh = np.roll(sh, 7, 0); sh[:7] = 0; X = X * (1 - .30 * cv2.resize(sh, (W, H))[..., None] * (1 - f) * al); k = 1 - f; X = X * (1 - ma * k) + (mid[..., :3] * (1 + avg * .25)) * k
        fg = clouds(cam + '_near', v, v0, u); X = X * (1 - fg[..., 3:]) + fg[..., :3] * (1 + avg * .25)
    if s.v is not None: X = X + warp(s.v, M, 800 / s.w)
    return X
yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32); VIG = 1 - E.VIG * np.clip(((xx_ / W - .5) ** 2 + ((yy_ / H - .5) * .9) ** 2) * 2.2, 0, 1)[..., None] ** 1.3; GR = np.random.default_rng(1).normal(0, 1, (8, H, W)).astype(np.float32)
def grade(x, n):
    x = np.maximum(x * E.EXP, 0); b = np.maximum(x - .80, 0); s = cv2.resize(b, (400, 300), interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(s, (0, 0), 5) * .6 + cv2.GaussianBlur(s, (0, 0), 20) * .4; x = (x + E.BLOOM * cv2.resize(s, (W, H))) * VIG; k = E.KNEE; y = np.where(x < k, x, k + (1 - k) * (1 - np.exp(-(x - k) / (1 - k)))); L = (y @ np.array([.2126, .7152, .0722], np.float32))[..., None]; y = np.clip(L + (y - L) * E.SAT, 0, 1) ** (1 / 2.2); y = y + (GR[n % 8][..., None] * E.GRAIN); return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)
def frame(n):
    u = n / 60; D = desk(u); shots = E.camera(u); d0 = E.camera(u - .25 / 60); d1 = E.camera(u + .25 / 60); move = max(abs(math.log(a[1][2] / b[1][2])) + math.hypot(a[1][0] - b[1][0], a[1][1] - b[1][1]) for a, b in zip(d0[:1], d1[:1])) * W if d0[0][0] == d1[0][0] else 60; N = int(min(14, max(1, move / 3.2))); acc = 0
    for i in range(N):
        uu = u + ((i + .5) / N - .5) * .55 / 60 if N > 1 else u; tot = 0
        for cam, v, k in E.camera(uu):
            if k > 0: tot = tot + one(cam, v, D, u) * k
        acc = acc + tot
    return grade(acc / N, n)
if __name__ == '__main__':
    if sys.argv[2] == 'still':
        os.makedirs(sys.argv[4], exist_ok=True)
        for t in sys.argv[3].split(','): cv2.imwrite(f'{sys.argv[4]}/{SITE}_{float(t):05.2f}.png', frame(int(round(float(t) * 60)))[..., ::-1])
    else:
        a, b, out = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '6', '-pix_fmt', 'yuv444p', '-threads', '1', out], stdin=subprocess.PIPE)
        for n in range(a, b):
            ff.stdin.write(frame(n).tobytes())
            if n % 30 == 0: print(n, flush=True)
        ff.stdin.close(); ff.wait(); print('done', a, b)
