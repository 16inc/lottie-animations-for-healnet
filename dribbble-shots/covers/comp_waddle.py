"""python3 comp_waddle.py <beauty.exr> <vol.exr> <out.png> <width>"""
import sys, cv2, numpy as np, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from exr import read
a, v, out, W = read(sys.argv[1])[..., :3], read(sys.argv[2])[..., :3], sys.argv[3], int(sys.argv[4]); H = W * 3 // 4; K = W / 1600
X = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA if W < a.shape[1] else cv2.INTER_LANCZOS4).clip(0, 40); V = cv2.resize(cv2.GaussianBlur(v, (0, 0), 1.6), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 9)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); yy /= H; xx /= W
X = X * 1.42 + V * 3.6
def glow(t, s, k): q = cv2.resize(np.minimum(np.maximum(X - t, 0), 4), (W // 4, H // 4), interpolation=cv2.INTER_AREA); return k * cv2.resize(cv2.GaussianBlur(q, (0, 0), s * K), (W, H), interpolation=cv2.INTER_LINEAR)
X = X + glow(.75, 5, .22) + glow(.55, 22, .24) + glow(.35, 70, .16)
X = X * (1 - .34 * (((xx - .5) ** 2 + ((yy - .5) * .9) ** 2) * 2.1).clip(0, 1)[..., None] ** 1.2)
T = .46; X = np.where(X > T, T + (1 - T) * (1 - np.exp(-(X - T) / (1 - T) * .74)), X); lum = (X @ np.float32([.2126, .7152, .0722]))[..., None]; X = (lum + (X - lum) * 1.16).clip(0, 1)
Y = np.where(X <= .0031308, X * 12.92, 1.055 * X.clip(1e-6) ** (1 / 2.4) - .055); Y = Y + .045 * (Y - .35) * (1 - Y) * 2; Y = Y + np.random.default_rng(3).normal(0, .0075, (H, W, 1)) * (1 - .5 * Y)
I = (Y.clip(0, 1) * 255 + .5).astype(np.uint8)[..., ::-1].copy()
if len(sys.argv) > 5:                                  # patch a stray chain link with the fur beside it: x y w h dx, in 2000-wide pixels
    x, y, w, h, dx, dy = (int(float(t) * W / 2000) for t in sys.argv[5].split(',')); m = np.zeros((h, w), np.float32); m[h // 6:-h // 6, w // 6:-w // 6] = 1; m = cv2.GaussianBlur(m, (0, 0), min(w, h) / 12)[..., None]; I[y:y + h, x:x + w] = (I[y:y + h, x:x + w] * (1 - m) + I[y + dy:y + dy + h, x + dx:x + dx + w] * m).astype(np.uint8)
cv2.imwrite(out, I)
