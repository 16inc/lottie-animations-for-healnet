"""B only: in a few mid-snap frames the lower left corner looks past everything the light passes saw. It is bare wall there: paint it as wall.   patch_b.py <folder of B>"""
import sys, cv2, numpy as np
D = sys.argv[1]; wall = cv2.imread(f'{D}/0326.jpg')[1040:1076, 4:40].reshape(-1, 3).mean(0)
for f in (161, 162, 163, 327, 328, 329, 330):
    p = f'{D}/{f:04d}.jpg'; im = cv2.imread(p); y0, x1 = 980, 320; r = im[y0:, :x1].astype(np.float32); m = (r.max(2) < 58).astype(np.uint8)
    if m.sum() < 12: continue
    g = cv2.dilate(m, np.ones((9, 9), np.uint8)); a = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 2.2)[..., None]; a = np.maximum(a, m[..., None]); im[y0:, :x1] = np.clip(r * (1 - a) + wall * a, 0, 255); cv2.imwrite(p, im, [cv2.IMWRITE_JPEG_QUALITY, 96]); print(f, int(m.sum()))
    im = cv2.imread(p); r = np.pad(im[y0:, :x1].astype(np.float32), ((0, 60), (60, 0), (0, 0)), mode='edge'); w = (r[..., 0] > 118).astype(np.uint8); c = cv2.morphologyEx(w, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))); a = cv2.GaussianBlur(cv2.dilate(c, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.6)[..., None]
    im[y0:, :x1] = np.clip(r * (1 - a) + wall * a, 0, 255)[:-60, 60:]; cv2.imwrite(p, im, [cv2.IMWRITE_JPEG_QUALITY, 96])   # one plain corner, no seam left inside it
