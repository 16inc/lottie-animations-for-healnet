"""python3 comp_misty.py <cans.exr> <out.png> <width>      sky, flat wordmark, candy floss clouds and the cans"""
import sys, cv2, numpy as np, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from exr import read
src, out, W = sys.argv[1], sys.argv[2], int(sys.argv[3]); H = W * 3 // 4; K = W / 1600
hexl = lambda h: np.float32([((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))])
rs = lambda a, w, h: cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA if w < a.shape[1] else cv2.INTER_CUBIC)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); yy /= H; xx /= W
stops = [(0, '#0E6FEA'), (.38, '#2F95F7'), (.72, '#8CCBFF'), (1, '#FFD0E6')]; X = np.zeros((H, W, 3), np.float32)
for (a, ca), (b, cb) in zip(stops, stops[1:]): m = (yy >= a) & (yy <= b); t = ((yy - a) / (b - a))[..., None]; X = np.where(m[..., None], hexl(ca) * (1 - t) + hexl(cb) * t, X)
PAL = {'B': ('#FFFFFF', '#A9D4FB', '#FFE6F2'), 'K': ('#FFC2DD', '#F08DBE', '#FFE9F4'), 'P': ('#FFB0D3', '#E87FB6', '#FFD9EA')}
at = cv2.imread(HERE + '/../sites/misty/src/assets/3d/clouds.webp', -1)[..., [2, 1, 0, 3]].astype(np.float32) / 255; cell = [at[r * 576:(r + 1) * 576, c * 768:(c + 1) * 768] for r in range(2) for c in range(3)]
for i in range(6):
    p = f'{HERE}/clouds/r{i}.png'                      # sharper takes of the same clouds
    if os.path.exists(p):
        q = cv2.imread(p, -1)[..., [2, 1, 0, 3]].astype(np.float32) / 255; rgb, al = q[..., :3], q[..., 3:]; rgb = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4); pre = cv2.GaussianBlur(rgb * al, (0, 0), 5) / np.maximum(cv2.GaussianBlur(al, (0, 0), 5), 1e-3)[..., None]; t = np.clip((al - .25) / .5, 0, 1); cell[i] = np.concatenate([np.sqrt((pre * (1 - t) + rgb * t).clip(0, 1.25) / 1.25), al], -1)
def cloud(X, i, x, y, w, pal, blur=0, flip=0, rot=0, shade=0.):
    c = cell[i][:, ::-1] if flip else cell[i]; k, f, r = map(hexl, PAL[pal]); col = c[..., :1] * k * .98 + c[..., 1:2] * f * .60 + c[..., 2:3] * r * .55; a = c[..., 3:]; o = np.concatenate([col * a, a], -1)
    o = cv2.copyMakeBorder(o, 60, 60, 60, 60, cv2.BORDER_CONSTANT); s = w * W / c.shape[1]; h_, w_ = o.shape[:2]
    if s < .6: o = cv2.resize(o, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h_, w_ = o.shape[:2]; s = 1
    M = cv2.getRotationMatrix2D((w_ / 2, h_ / 2), rot, s); M[0, 2] += x * W - w_ / 2; M[1, 2] += y * H - h_ / 2; o = cv2.warpAffine(o, M, (W, H), flags=cv2.INTER_CUBIC).clip(0, 4)
    if blur: o = cv2.GaussianBlur(o, (0, 0), blur * K)
    if shade: sh = cv2.GaussianBlur(np.pad(o[int(26 * K):, :, 3], ((0, int(26 * K)), (0, 0)), 'edge'), (0, 0), 22 * K)[..., None]; X = X * (1 - shade * sh * np.float32([1, .72, .45]))
    return X * (1 - o[..., 3:]) + o[..., :3]
sun = np.exp(-(((xx - .10) / .5) ** 2 + ((yy + .05) / .45) ** 2))[..., None]; X = X + sun * hexl('#BFE2FF') * .35
# far away
for a in ((3, .97, .50, .34, 'B', 7, 0), (1, .01, .46, .30, 'B', 7, 1), (3, .5, .64, .46, 'K', 8, 1)): X = cloud(X, *a)
# the wordmark, flat and white, straight from their file
wm = cv2.imread(HERE + '/wordmark.png', -1)[..., 3].astype(np.float32) / 255; w = int(1470 * K); h = int(w * wm.shape[0] / wm.shape[1]); m = np.zeros((H, W), np.float32); x0, y0 = (W - w) // 2, int(44 * K); m[y0:y0 + h, x0:x0 + w] = rs(wm, w, h).clip(0, 1); m = m[..., None]
X = X * (1 - m) + m * np.float32([1, 1, 1]) * 1.02
# behind the cans
for a in ((0, .11, .70, .66, 'K', 2.5, 0, 0, .10), (4, .91, .70, .62, 'K', 2.5, 1, 0, .10), (5, .50, .735, .66, 'K', 2.5, 0, 0, .10), (2, .30, .72, .46, 'B', 2, 1, 0, .12), (5, .715, .80, .46, 'B', 2, 1, 0, .12)): X = cloud(X, *a)
C = read(src); C = rs(C, W, H) if C.shape[1] != W else C; a = C[..., 3:].clip(0, 1)
sh = np.zeros((H, W), np.float32); sh[int(20 * K):, int(16 * K):] = a[:H - int(20 * K), :W - int(16 * K), 0]; sh = cv2.GaussianBlur(sh, (0, 0), 26 * K)[..., None]; X = X * (1 - .34 * sh * np.float32([1, .80, .55])); X = X * (1 - a) + C[..., :3]
# in front
for a_ in ((1, .07, .985, .52, 'B', 1.0, 0, 0, .30), (0, .335, 1.02, .50, 'K', .6, 1, 0, .34), (4, .665, 1.075, .46, 'B', .6, 0, 0, .34), (0, .945, 1.02, .46, 'K', .8, 0, 0, .30), (0, .505, 1.115, .50, 'B', 1.2, 0, 0, .28), (0, -.03, 1.15, .55, 'K', 6, 0, 0, .2), (4, 1.03, 1.16, .55, 'B', 6, 1, 0, .2)): X = cloud(X, *a_)
# finish: soft bloom, a shoulder so whites stay soft, a touch more colour
q = cv2.resize(np.maximum(X - .85, 0), (W // 4, H // 4), interpolation=cv2.INTER_AREA); X = X + .28 * cv2.resize(cv2.GaussianBlur(q, (0, 0), 7 * K) + cv2.GaussianBlur(q, (0, 0), 24 * K), (W, H))
T = .78; X = np.where(X > T, T + (1 - T) * (1 - np.exp(-(X - T) / (1 - T))), X); lum = (X @ np.float32([.2126, .7152, .0722]))[..., None]; X = (lum + (X - lum) * 1.10).clip(0, 1)
Y = np.where(X <= .0031308, X * 12.92, 1.055 * X.clip(1e-6) ** (1 / 2.4) - .055); Y = Y + np.random.default_rng(3).normal(0, .0035, (H, W, 1)); cv2.imwrite(out, (Y.clip(0, 1) * 255 + .5).astype(np.uint8)[..., ::-1], [1, 93])
