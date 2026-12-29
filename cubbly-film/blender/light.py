"""Sun, shade and leaf shadows put together. The leaves are drawn as the sun sees them (a flat map, every frame, so they can sway) and
looked up at each pixel's own point in the room, so the shadows bend over the desk, the display and the keyboard as they should."""
import numpy as np, cv2, math, OpenEXR
def exr(p):
    with OpenEXR.File(p) as f:
        ch = f.channels(); k = next((c for c in ('RGB', 'RGBA') if c in ch), None)
        im = ch[k].pixels[..., :3] if k else np.stack([ch[c].pixels for c in 'RGB'], -1)
        return np.ascontiguousarray(im, np.float32)
def basis(s):
    s = np.array(s, np.float32); s /= np.linalg.norm(s); a = np.cross(s, [0, 0, 1]); a /= np.linalg.norm(a); return s, a.astype(np.float32), np.cross(a, s).astype(np.float32)
def leaf(L, W, bend, n=9):
    t = np.linspace(0, 1, n); w = W * np.sin(np.pi * t ** 0.82) ** 0.85; x = np.concatenate([w, -w[::-1]]); y = L * np.concatenate([t, t[::-1]]); x = x + bend * L * (y / L) ** 2; return np.stack([x, y], 1)
class Leaves:
    """branches of long leaves in three depths: the nearer the wall, the crisper"""
    def __init__(s, seed=5, spread=((-1.9, 2.6), (-0.6, 2.4)), size=1.0, counts=(7, 8, 6), soft=(0.006, 0.017, 0.042), op=(0.95, 0.9, 0.72), keep=None):
        r = np.random.default_rng(seed); s.soft, s.op = soft, op; s.layers = []
        for li, c in enumerate(counts):
            L = []
            for _ in range(c):
                root = np.array([r.uniform(*spread[0]), r.uniform(*spread[1])])
                if keep and not keep(root): continue
                ang = r.uniform(-2.6, -0.5); n = r.integers(11, 18); ln = r.uniform(0.55, 0.95) * size; lv = []
                for i in range(n):
                    t = (i + 1) / n; side = 1 if i % 2 else -1; lv.append((t * ln, side * r.uniform(0.45, 1.05) * (1 - 0.35 * t), leaf(r.uniform(.13, .20) * size, r.uniform(.022, .034) * size, r.uniform(-.25, .25)), r.uniform(0, 6.28)))
                L.append((root, ang, ln, lv, r.uniform(0, 6.28), r.uniform(-.3, .3)))
            s.layers.append(L)
    def maps(s, t, u0, v0, u1, v1, px, wind=1.0, off=(0, 0), extra=1.0):
        w, h = int((u1 - u0) * px), int((v1 - v0) * px); vis = np.ones((h, w), np.float32)
        for L, soft, op in zip(s.layers, s.soft, s.op):
            m = np.zeros((h, w), np.uint8)
            for root, ang, ln, lv, ph, cv in L:
                a = ang + wind * (0.055 * math.sin(0.9 * t + ph) + 0.02 * math.sin(2.3 * t + 2 * ph)); R = root + off + wind * 0.012 * np.array([math.sin(.7 * t + ph), math.cos(.6 * t + ph)]); pts = []
                for q in np.linspace(0, 1, 12): b = a + cv * q; pts.append(R + q * ln * np.array([math.cos(b), math.sin(b)]))
                P = ((np.array(pts) - [u0, v0]) * px * 16).astype(np.int32); cv2.polylines(m, [P], False, 255, max(1, int(0.006 * px)), cv2.LINE_AA, 4)
                for d, da, sh, p2 in lv:
                    q = d / ln; b = a + cv * q; o = R + d * np.array([math.cos(b), math.sin(b)]); th = b + da + wind * 0.10 * math.sin(1.7 * t + p2) - math.pi / 2; c, sn = math.cos(th), math.sin(th); X = sh @ np.array([[c, sn], [-sn, c]]) + o
                    cv2.fillPoly(m, [((X - [u0, v0]) * px * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
            vis *= 1 - op * cv2.GaussianBlur(m, (0, 0), soft * px * extra).astype(np.float32) / 255
        return vis
class Canopy(Leaves):
    """a whole tree outside: clusters of leaves hanging off drooping boughs, thick at the upper left, open sky to the right"""
    def __init__(s, seed=3, soft=(0.010, 0.024, 0.055), op=(0.9, 0.86, 0.72), counts=(16, 24, 20), size=0.9, centre=(-1.15, 1.35), reach=(1.0, 0.9), tilt=-0.35):
        r = np.random.default_rng(seed); s.soft, s.op = soft, op; s.layers = []
        for li, c in enumerate(counts):
            L = []
            for _ in range(c):
                q = r.normal(size=2) * 0.62; root = np.array([centre[0] + q[0] * reach[0], centre[1] + q[1] * reach[1] + tilt * q[0]]); ang = r.uniform(-2.2, -0.4); n = r.integers(9, 17); ln = r.uniform(0.32, 0.62) * size; k = 0.62 + 0.25 * li; lv = []
                for i in range(n):
                    t = (i + 1) / n; side = 1 if i % 2 else -1; lv.append((t * ln, side * r.uniform(0.4, 1.1) * (1 - 0.3 * t), leaf(r.uniform(.10, .17) * size * k, r.uniform(.020, .034) * size * k, r.uniform(-.25, .25)), r.uniform(0, 6.28)))
                L.append((root, ang, ln, lv, r.uniform(0, 6.28), r.uniform(-.4, .4)))
            s.layers.append(L)
def shadow(P, sun, leaves, t, px=260, **kw):
    s, a, b = basis(sun); u, v = P @ a, P @ b; ok = np.abs(P).max(-1) < 20; u0, u1, v0, v1 = [float(x) for x in (np.percentile(u[ok], .1) - .15, np.percentile(u[ok], 99.9) + .15, np.percentile(v[ok], .1) - .15, np.percentile(v[ok], 99.9) + .15)]
    m = leaves.maps(t, u0, v0, u1, v1, px, **kw); return cv2.remap(m, ((u - u0) * px).astype(np.float32), ((v - v0) * px).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def grade(x, exp=1.0, bloom=0.10, sat=1.06):
    """linear light -> display: a soft shoulder, a little bloom off the brightest patches"""
    x = np.maximum(x * exp, 0); h, w = x.shape[:2]
    if bloom:
        b = np.maximum(x - 0.72, 0); s = cv2.resize(b, (w // 4, h // 4), interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(s, (0, 0), w / 4 * 0.012) * .6 + cv2.GaussianBlur(s, (0, 0), w / 4 * 0.05) * .4; x = x + bloom * 4 * cv2.resize(s, (w, h), interpolation=cv2.INTER_LINEAR)
    k = 0.72; y = np.where(x < k, x, k + (1 - k) * (1 - np.exp(-(x - k) / (1 - k)))); L = (y @ np.array([.2126, .7152, .0722], np.float32))[..., None]; y = np.clip(L + (y - L) * sat, 0, 1)
    return np.where(y <= 0.0031308, y * 12.92, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - 0.055)
def save(p, y, q=95):
    d = (np.random.default_rng(1).random(y.shape[:2]).astype(np.float32)[..., None] - .5) / 255; cv2.imwrite(p, cv2.cvtColor((np.clip(y + d, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111] if p.endswith('jpg') else [])
