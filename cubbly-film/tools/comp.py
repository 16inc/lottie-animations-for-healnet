"""comp.py <shot> <outdir> <from> <to> [step] : the 3D shots, frame by frame at 60 fps.
Blender lights each shot at a few key frames (sun and shade apart). Every film frame gets its own exact geometry, takes its light from the keys around it,
then the swaying leaves, the pictures on the screens and prints, the painted type, and motion blur from how far each point really moves."""
import sys, os, json, math, time, runpy, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); BL = os.path.join(HERE, '../blender'); sys.path.insert(0, BL); from light import exr, Canopy, basis, grade
T = os.environ.get('LAYERS', os.path.join(HERE, '../build')); K = os.environ.get('KEYS', os.path.join(HERE, '../build/keys')); SHOT, OUT = sys.argv[1], sys.argv[2]; FR = range(int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 1); W, H = 1920, 1080
S = json.load(open(f'{BL}/shots.json'))[SHOT]; LS = 'A' if SHOT == 'E' else SHOT; KEY = [k for k in json.load(open(f'{BL}/keys.json'))[LS] if SHOT != 'E' or k >= 255]; mats = lambda n: [np.array(c['m'], np.float32) for c in json.load(open(f'{BL}/shots.json'))[n]['cam']]; CAM = mats(SHOT); KC = mats(LS); FX = W * S['lens'] / 36; SUN = S['sun']; cv2.setNumThreads(2)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4).astype(np.float32); LIN = lin(np.arange(256, dtype=np.float32) / 255); io = lambda x, p=3.0: (lambda x: x ** p / (x ** p + (1 - x) ** p))(min(1, max(0, x)))
# ---- what is laid onto what
def plane(o, w, h, src, kind, ex=(1, 0, 0), ez=(0, 0, 1), start=0, eps=0.003, r=0.0, **kw): return dict(o=np.array(o, np.float32), w=w, h=h, src=src, kind=kind, ex=np.array(ex, np.float32), ez=np.array(ez, np.float32), start=start, eps=eps, r=r, **kw)
def display(src, **kw): t = math.radians(-2); ez = (0, -math.sin(t), math.cos(t)); n = np.array([0, math.cos(t), math.sin(t)]); return plane(np.array([0, -.20, .303]) - n * .00135, .5988, .3376, src, 'screen', ez=ez, eps=.004, r=.0022, **kw)
def wall(src, x, z, px, y=0.0, **kw): return plane((x, y, z), None, None, src, 'ink', px=px, eps=.004, **kw)
def phone(k, src, **kw): p = json.load(open(f'{BL}/phones.json'))[k]; M = np.array(p['m'], np.float32); return plane(M[:3, :3] @ [0, p['y'], 0] + M[:3, 3], p['w'], p['h'], src, 'screen', ex=M[:3, 0], ez=M[:3, 2], eps=.00075, r=p['r'], **kw)
pp = lambda i: (((i % 3) - 1) * .98, (1 - i // 3) * .70 + 1.6); ORDER = [0, 1, 2, 5, 8, 7, 6, 3]; SLUG = ['warden', 'posy', 'pip', 'hum', 'ace', 'livewire', 'almanac', 'lovebug']; COV = os.path.join(HERE, '../assets/demo/covers')
CFG = dict(
    A=lambda: dict(can=dict(seed=3, centre=(-.75, .95), reach=(.85, .6)), off=lambda t: (-.57 * (1 - io((t - 3.25) / 1.0)), 0), two=lambda t: ((.45, 0), 1 - io((t - 3.35) / .8)), layers=[wall('A_w1', -.72, .86, 2600), wall('A_w2', .50, .86, 2600), wall('A_w3', 0, .655, 1200), display('A_d', flat=(6.35, 6.88))]),
    E=lambda: dict(can=dict(seed=3, centre=(-.75, .95), reach=(.85, .6)), layers=[wall('E_w', 0, .655, 1200), display('E_d', flat=(.45, .02))]),
    B=lambda: dict(can=dict(seed=3, centre=(-.75, .95), reach=(.85, .6)), layers=[wall('B_w1', 1.30, .42, 1500), wall('B_w2', 0, .54, 1800), display('B_d')]),
    P=lambda: dict(can=dict(seed=3, centre=(-1.2, 2.3), reach=(1.5, 1.0), counts=(30, 40, 30), size=1.3), layers=[plane((*[pp(i)[0], -.0128], pp(i)[1]), .64, .36, f'{COV}/{SLUG[n]}.png', 'art', eps=.003) for n, i in enumerate(ORDER)] + [plane((0, -.0128, 1.6), .64, .36, 'G0', 'art', eps=.003, flat=(7.9, 8.55))] + [wall(f'P_l{n}', pp(i)[0], pp(i)[1] - .322, 1500, start=round((.30 + n * .72 - .16) * 60) if n else 12) for n, i in enumerate(ORDER)]),
    H=lambda: dict(can=dict(seed=5, centre=(-.24, .30), reach=(.34, .24), counts=(12, 16, 12), size=.42, soft=(.006, .012, .024)), layers=[wall('H_w1', 0, .47, 3600, y=.21), phone('iphone', 'H_i'), phone('android', 'H_a')]),
)
C = CFG[SHOT](); CAN = Canopy(**C['can']); TEX = {}
def pic(l, f):
    s = l['src']
    if s.endswith('.png'): p = s
    else:
        d = f'{T}/{s}'; I = l.setdefault('info', json.load(open(f'{d}/info.json')) if os.path.exists(f'{d}/info.json') else None)
        if I is None or f < l['start']: return None
        p = f"{d}/{min(f - l['start'], I['n'] - 1):04d}.{'png' if I['clear'] else 'jpg'}"
    if l.get('_p') != p: l['_p'] = p; l['_t'] = cv2.imread(p, cv2.IMREAD_UNCHANGED); l['_m'] = {}
    return l['_t']
# ---- geometry
os.makedirs(OUT, exist_ok=True); sys.argv = (['hands.py', 'depth', '/dev/shm/x', str(W), str(H), '1'] if SHOT == 'H' else ['desk.py', LS, 'depth', '/dev/shm/x', str(W), str(H), '1']); G = runpy.run_path(f'{BL}/{sys.argv[0]}'); import bpy; from mathutils import Matrix
sc, cam = G['sc'], G['cam']; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3; TMP = f'/dev/shm/pos_{SHOT}_{os.getpid()}.exr'
def points(M):
    cam.matrix_world = Matrix([list(map(float, r)) for r in M]); sc.render.filepath = TMP; bpy.ops.render.render(write_still=True); return exr(TMP)
def proj(P, M): q = (P - M[:3, 3]) @ M[:3, :3]; z = -q[..., 2]; z = np.maximum(z, 1e-4); return (W / 2 + q[..., 0] / z * FX - .5).astype(np.float32), (H / 2 - q[..., 1] / z * FX - .5).astype(np.float32), z
KD = {}
def key(k):
    if k in KD: KD[k] = KD.pop(k)
    else:
        while len(KD) >= 12: KD.pop(next(iter(KD)))
        P = points(KC[k]); d = np.linalg.norm(P - KC[k][:3, 3], axis=-1); j = cv2.dilate(d, np.ones((7, 7))) - cv2.erode(d, np.ones((7, 7))); KD[k] = dict(P=P, ed=np.where(j > .02 * d + .003, .02, 1).astype(np.float32), sh=exr(f'{K}/{LS}-shade/{k:04d}.exr'), su=exr(f'{K}/{LS}-sunonly/{k:04d}.exr'))
    return KD[k]
KEY = [k for k in KEY if os.path.exists(f'{K}/{LS}-shade/{k:04d}.exr') and os.path.exists(f'{K}/{LS}-sunonly/{k:04d}.exr')]
def seen(k, P, D):
    """light carried over from key k to these points: how much to trust it, shade, sun"""
    q = key(k); u, v, z = proj(P, KC[k]); ins = ((u > -1) & (u < W) & (v > -1) & (v < H) & (((P - KC[k][:3, 3]) @ KC[k][:3, 2]) < 0)).astype(np.float32); R = cv2.BORDER_REPLICATE; e = np.linalg.norm(cv2.remap(q['P'], u, v, cv2.INTER_NEAREST, borderMode=R) - P, axis=-1) / (.006 * D + .0008)
    return ins * np.exp(-e * e) * cv2.remap(q['ed'], u, v, cv2.INTER_NEAREST, borderMode=R), cv2.remap(q['sh'], u, v, cv2.INTER_CUBIC, borderMode=R), cv2.remap(q['su'], u, v, cv2.INTER_CUBIC, borderMode=R)
WALL = {'H': .21}.get(SHOT, 0.0)
def light(f, P):
    for k in KEY:
        if np.allclose(KC[k], CAM[f], atol=1e-5): q = key(k); return q['sh'], q['su']
    if SHOT == 'E': pos = lambda k: float(KC[k][1, 3]); x = float(CAM[f][1, 3])
    else: pos = lambda k: k; x = f
    o = sorted(KEY, key=pos); a = ([k for k in o if pos(k) <= x + 1e-6] or o[:1])[-1]; b = ([k for k in o if pos(k) >= x - 1e-6] or o[-1:])[0]; m = (x - pos(a)) / max(1e-6, pos(b) - pos(a)); D = np.linalg.norm(P - CAM[f][:3, 3], axis=-1).astype(np.float32); N = np.zeros((H, W, 6), np.float32); flat = np.abs(P[..., 1] - WALL) < .004; w = np.zeros((H, W), np.float32); best = np.zeros((H, W), np.float32)
    for k, tw in ((a, 1 - m), (b, m)):
        g, sh, su = seen(k, P, D); g[flat & (g < .12)] = 0; best = np.maximum(best, g); g = g * (tw + .003); w += g; N[..., :3] += g[..., None] * sh; N[..., 3:] += g[..., None] * su
    for k in sorted([k for k in KEY if k not in (a, b)], key=lambda k: abs(pos(k) - x)):          # what neither neighbour saw, asked of the other keys, only where needed
        yy, xx = np.nonzero((w < 2e-3) | (flat & (best < .12))); n = len(yy)
        if n < 400: break
        c = 2048; r = -(-n // c); pad = np.minimum(np.arange(r * c), n - 1); yy, xx = yy[pad], xx[pad]; g, sh, su = seen(k, P[yy, xx].reshape(r, c, 3), D[yy, xx].reshape(r, c)); g = g.ravel()[:n]; yy, xx = yy[:n], xx[:n]; g[flat[yy, xx] & (g < .12)] = 0; best[yy, xx] = np.maximum(best[yy, xx], g); g = g * .003; w[yy, xx] += g; N[yy, xx, :3] += g[:, None] * sh.reshape(-1, 3)[:n]; N[yy, xx, 3:] += g[:, None] * su.reshape(-1, 3)[:n]
    ok = np.where(flat, best > .12, w > 4e-5); N /= np.maximum(w, 1e-12)[..., None]
    for zone in (flat, ~flat):                                                                      # nobody saw it: borrowed from its own surface, never from the thing in front
        hole = zone & ~ok
        if not hole.any(): continue
        src = (zone & ok).astype(np.float32)
        for sg in (3, 10, 30, 90):
            s_ = 1 if sg < 10 else 4; a0 = cv2.resize(src, (W // s_, H // s_), interpolation=cv2.INTER_AREA); n0 = cv2.resize(N * src[..., None], (W // s_, H // s_), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(a0, (0, 0), sg / s_); bl = cv2.GaussianBlur(n0, (0, 0), sg / s_); g, bl = (cv2.resize(q, (W, H)) for q in (g, bl)); put = hole & (g > .03); N[put] = bl[put] / g[put][:, None]; hole &= ~put
            if not hole.any(): break
    return np.maximum(N[..., :3], 0), np.maximum(N[..., 3:], 0)
s_, a_, b_ = basis(SUN); T0 = {'A': 0, 'P': 23, 'H': 58, 'B': 66, 'E': 82}.get(SHOT, 0)
def leaves(P, t):
    u, v = P @ a_, P @ b_; sm = slice(None, None, 8); U, V = u[sm, sm], v[sm, sm]; ok = np.abs(P[sm, sm]).max(-1) < 20; u0, u1, v0, v1 = U[ok].min() - .06, U[ok].max() + .06, V[ok].min() - .06, V[ok].max() + .06; px = min(1400, 1500 / max(u1 - u0, v1 - v0)); off = C['off'](t) if 'off' in C else (0, 0)
    m = CAN.maps(T0 + t, u0, v0, u1, v1, px, off=np.array(off))
    if 'two' in C and C['two'](t)[1] > 0: o2, k = C['two'](t); m2 = 1 - k * (1 - CAN.maps(T0 + t, u0, v0, u1, v1, px, off=np.array(o2))); g = np.clip((P[..., 0] + .02) / .26, 0, 1); g = g * g * (3 - 2 * g); q = cv2.remap(m2, ((u - u0) * px).astype(np.float32), ((v - v0) * px).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return (1 - g * (1 - q)) * cv2.remap(m, ((u - u0) * px).astype(np.float32), ((v - v0) * px).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.remap(m, ((u - u0) * px).astype(np.float32), ((v - v0) * px).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def lay(l, f, P, D):
    """where a flat picture lands in this frame: its box on screen, how much of each pixel it covers, and the picture itself"""
    im = pic(l, f)
    if im is None: return None
    w, h = (l['w'], l['h']) if l['w'] else (im.shape[1] / l['px'], im.shape[0] / l['px']); c = np.array([l['o'] + l['ex'] * w * x + l['ez'] * h * z for x in (-.5, .5) for z in (-.5, .5)], np.float32); q = (c - CAM[f][:3, 3]) @ CAM[f][:3, :3]
    if (q[:, 2] > -.004).any(): x0, y0, x1, y1 = 0, 0, W, H
    else: X, Y, _ = proj(c, CAM[f]); x0, x1, y0, y1 = max(0, int(X.min()) - 2), min(W, int(X.max()) + 4), max(0, int(Y.min()) - 2), min(H, int(Y.max()) + 4)
    if x1 <= x0 or y1 <= y0: return None
    sl = np.s_[y0:y1, x0:x1]; q = P[sl] - l['o']; x, z, n = q @ l['ex'], q @ l['ez'], np.abs(q @ np.cross(l['ez'], l['ex'])); den = FX / D[sl]; r = l['r']; dx, dz = np.abs(x) - w / 2 + r, np.abs(z) - h / 2 + r; sd = np.hypot(np.maximum(dx, 0), np.maximum(dz, 0)) + np.minimum(np.maximum(dx, dz), 0) - r; cov = np.clip(.5 - sd * den, 0, 1) * (n < l['eps'])
    if not cov.any(): return None
    q = (im.shape[1] / w) / float(np.median(den[cov > 0])); lv = 1.0 if q < 1.2 else round(q * 8) / 8
    if lv not in l['_m']: l['_m'][lv] = im if lv == 1 else cv2.resize(im, (max(2, round(im.shape[1] / lv)), max(2, round(im.shape[0] / lv))), interpolation=cv2.INTER_AREA)
    im = l['_m'][lv]; tx = cv2.remap(im, ((x / w + .5) * im.shape[1] - .5).astype(np.float32), ((.5 - z / h) * im.shape[0] - .5).astype(np.float32), cv2.INTER_CUBIC if q < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if l['kind'] != 'ink' else cv2.BORDER_CONSTANT); return sl, cov.astype(np.float32)[..., None], tx
last = None
for f in FR:
    fn = f'{OUT}/{f:04d}.jpg'
    if os.path.exists(fn): continue
    t0 = time.time(); t = f / 60; tm = []
    if last is None or not np.array_equal(CAM[last], CAM[f]): P = points(CAM[f]); tm.append(time.time() - t0); D = np.linalg.norm(P - CAM[f][:3, 3], axis=-1); sh, su = light(f, P); tm.append(time.time() - t0)
    last = f; x = sh + su * leaves(P, t)[..., None]; fl = lambda l: 0 if 'flat' not in l else io((t - l['flat'][0]) / (l['flat'][1] - l['flat'][0]), 2); laid = [(l, fl(l), g) for l in C['layers'] if (g := lay(l, f, P, D)) is not None]
    for l, k, (sl, cov, tx) in laid:
        if l['kind'] == 'ink': a = tx[..., 3:].astype(np.float32) / 255 * cov; x[sl] *= 1 - a + a * (.055 + LIN[tx[..., 2::-1]] / np.array([.74, .58, .40], np.float32))
        if l['kind'] == 'art': x[sl] = x[sl] * (1 - cov) + cov * x[sl] * (.012 + 1.06 * LIN[tx[..., 2::-1]])
    y = grade(x, .46).astype(np.float32)
    for l, k, (sl, cov, tx) in laid:
        if l['kind'] == 'screen': c = tx[..., 2::-1].astype(np.float32) / 255; g = 1 - (1 - c) * (1 - .55 * (1 - k) * np.minimum(y[sl], .13 + .10 * y[sl])); y[sl] = y[sl] * (1 - cov) + cov * g
        if l['kind'] == 'art' and k > 0: y[sl] = y[sl] * (1 - cov * k) + cov * k * tx[..., 2::-1].astype(np.float32) / 255
    A_, B_ = CAM[max(0, f - 1)], CAM[min(len(CAM) - 1, f + 1)]
    if not np.array_equal(A_, B_):
        ua, va, _ = proj(P, A_); ub, vb, _ = proj(P, B_); du, dv = np.clip((ub - ua) * .25, -160, 160), np.clip((vb - va) * .25, -160, 160); sp = float(np.percentile(np.hypot(du, dv), 98)); n = int(min(56, max(1, math.ceil(sp / 2.2))))
        if n > 1:
            gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); L = lin(y); acc = np.zeros_like(L)
            for i in range(n): k = (i + .5) / n - .5; acc += cv2.remap(L, gx + du * k, gy + dv * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            y = acc / n; y = np.where(y <= .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - .055)
    d = (np.random.default_rng(f).random((H, W, 1), np.float32) - .5) / 255; cv2.imwrite(fn, (np.clip(y + d, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111]); print(SHOT, f, round(time.time() - t0, 2), *[round(q, 1) for q in tm], flush=True)
