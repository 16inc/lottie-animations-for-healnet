"""cut.py <out.mp4 | folder> [from] [to] [step] : joins the scenes. A whip is one camera swinging from one wall to the next, blurred by how far it moves while the shutter is open;
the leaf gust is the tree outside passing the window."""
import sys, os, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from edl import *; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../blender')); W, H = 1920, 1080; cv2.setNumThreads(3)
x = np.arange(256) / 255; LIN = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); sm = lambda v: v * v * (3 - 2 * v)
ease = lambda v, p=3.4: (lambda v: v ** p / (v ** p + (1 - v) ** p))(min(1, max(0, v))); IX = {c[0]: c for c in CUT}
def pic(n, f):
    p = f'{IX[n][1]}/{min(max(f, 0), IX[n][2] - 1):04d}.jpg'; im = cv2.imread(p)
    if im is None: raise SystemExit('missing ' + p)
    return im
def whip(a, b, k, o, axis):
    """a and b side by side on one long strip, joined softly; the camera runs from the first to the second"""
    A, B = LIN[a], LIN[b]; S = W if axis else H; u0 = (k + .5) / o; v = (ease(u0 + .02) - ease(u0 - .02)) / .04 / 3.4   # the two walls melt into one another only while the camera is fast: at rest each stands alone
    lap = 2 * int((210 if axis else 150) * sm(np.clip(v * 1.5, 0, 1))) + 2; D = S - lap; g = sm(np.clip(np.arange(lap) / lap, 0, 1)).astype(np.float32); g = g[None, :, None] if axis else g[:, None, None]
    st = np.concatenate([A[:, :D], A[:, D:] * (1 - g) + B[:, :lap] * g, B[:, lap:]], 1) if axis else np.concatenate([A[:D], A[D:] * (1 - g) + B[:lap] * g, B[lap:]], 0)
    p0, p1 = [ease((k + s) / o) * D for s in (-.25, .25)]; n = int(np.clip(abs(p1 - p0) / 3, 1, 90)); cs = np.concatenate([np.zeros_like(st[:, :1] if axis else st[:1]), np.cumsum(st.astype(np.float64), 1 if axis else 0)], 1 if axis else 0) if n > 1 else None
    if n == 1:
        M = np.float32([[1, 0, -p0 if axis else 0], [0, 1, 0 if axis else -p0]]); return cv2.warpAffine(st, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    w = max(1.0, p1 - p0); at = lambda q: (lambda i, r: (cs[:, i] * (1 - r) + cs[:, np.minimum(i + 1, cs.shape[1] - 1)] * r) if axis else (cs[i] * (1 - r) + cs[np.minimum(i + 1, cs.shape[0] - 1)] * r))(np.clip(np.floor(q), 0, (cs.shape[1] if axis else cs.shape[0]) - 1).astype(int), (q - np.floor(q))[None, :, None] if axis else (q - np.floor(q))[:, None, None])
    u = np.arange(S) + p0; return ((at(np.minimum(u + w, st.shape[1 if axis else 0])) - at(u)) / w).astype(np.float32)
_can = None
def gust(a, b, k, o):
    global _can
    if _can is None: from light import Canopy; _can = Canopy(seed=11, centre=(0, 0), reach=(1.5, 1.0), counts=(60, 90, 70), size=2.3, soft=(.05, .08, .12))
    u = (k + .5) / o; fr = -0.75 + 2.5 * sm(u); X, Y = np.meshgrid(np.linspace(0, 1, W // 4), np.linspace(-.5, .5, H // 4)); m = _can.maps(u * 1.2, -1.6 - 1.9 * sm(u), -.95, 1.6 - 1.9 * sm(u), .85, 480 / 3.2 * 1.0); m = cv2.resize(m.astype(np.float32), (W // 4, H // 4)); d = fr - X + .16 * Y + .16 * (m - .5)
    r = sm(np.clip((d + .16) / .32, 0, 1)); sh = np.exp(-(d / .40) ** 4) * (.55 + .45 * (1 - m)); r, sh = [cv2.resize(cv2.GaussianBlur(q.astype(np.float32), (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] for q in (r, sh)]
    c = LIN[a] * (1 - r) + LIN[b] * r; return c * (1 - np.clip(sh, 0, 1) * np.float32([.955, .93, .90]))
def frame(f):
    for i, (n, d, c, x, o) in enumerate(CUT):
        k = f - START[n]
        if k < 0 or k >= c: continue
        if o and k >= c - o:
            m = CUT[i + 1][0]; j = k - (c - o); a, b = pic(n, k), pic(m, j); y = gust(a, b, j, o) if x == 'leaves' else (lambda e: LIN[a] * (1 - e) + LIN[b] * e)(np.float32(sm((j + .5) / o))) if x == 'melt' else whip(a, b, j + .5, o, x == 'whip-right'); g = (np.random.default_rng(f).random((H, W, 1), np.float32) - .5) / 255; return (np.clip(enc(y) + g, 0, 1) * 255 + .5).astype(np.uint8)
        return pic(n, k)
if __name__ == '__main__':
    out = sys.argv[1]; a = int(sys.argv[2]) if len(sys.argv) > 2 else 0; b = min(TOTAL, int(sys.argv[3])) if len(sys.argv) > 3 else TOTAL; s = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    if out.endswith('.mp4'):
        p = subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 60 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset medium -crf 14 -profile:v high -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart {out}'.split(), stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(frame(f).tobytes())
        p.stdin.close(); p.wait()
    else:
        os.makedirs(out, exist_ok=True)
        for f in range(a, b, s): cv2.imwrite(f'{out}/{f:05d}.jpg', frame(f), [cv2.IMWRITE_JPEG_QUALITY, 92])
