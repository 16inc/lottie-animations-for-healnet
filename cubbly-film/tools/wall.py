"""The sunlit plaster behind the flat scenes: the same sun, tree and grade as the 3D rooms.  python3 wall.py <outdir> <from> <to>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
from light import *
O, A, B = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(O, exist_ok=True); cv2.setNumThreads(1)
W, H = 2304, 1296; r = np.random.default_rng(4); C = Canopy(seed=3, centre=(-.98, .98), reach=(.72, .5))
g = cv2.GaussianBlur(r.normal(size=(H, W)).astype(np.float32), (0, 0), 1.4); g /= g.std(); b = cv2.resize(r.normal(size=(9, 16)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); tex = (1 + .006 * g + .010 * b)[..., None]
y, x = np.mgrid[0:H, 0:W].astype(np.float32); P = np.stack([(x / W - .5) * 2.75, np.zeros_like(x), .56 - (y / H - .5) * 2.75 * H / W], -1); fall = (1 - .10 * ((x / W - .75) ** 2 + (y / H - .55) ** 2))[..., None]
lin = lambda c: np.array([((v / 255 + .055) / 1.055) ** 2.4 for v in c], np.float32); LIT, SH = lin((226, 203, 174)), lin((112, 102, 92))
for f in range(A, B):
    v = shadow(P, [0.52, 0.80, -0.32], C, f / 60 + 3, px=520)[..., None]; im = (SH + (LIT - SH) * v) * tex * fall; save(f'{O}/{f:04d}.jpg', np.where(im <= .0031308, im * 12.92, 1.055 * np.maximum(im, 1e-9) ** (1 / 2.4) - .055), 93)
