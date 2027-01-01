"""python3 prep.py mW mA wW wB ...   big renders -> clean, split by light, ready to be mixed every frame"""
import sys, json, os, numpy as np, cv2, OpenEXR; sys.path.insert(0, '/tmp/claude-0/s/795634908458/scratchpad/dl2/oi'); import ctypes
ctypes.CDLL('/tmp/claude-0/s/795634908458/scratchpad/dl2/oi/oidn/lib.linux.x64/libtbb.so.12.5', mode=ctypes.RTLD_GLOBAL); import oidn
R = os.environ.get('SETDIR', '/tmp/claude-0/s/795634908458/scratchpad/db/r/set/')
def layers(p):
    out = {}
    with OpenEXR.File(p) as f:
        ch = {k: v.pixels for q in f.parts for k, v in q.channels.items()}
    for k, v in ch.items():
        b, _, c = k.rpartition('.')
        if v.ndim == 3: out[k] = v.astype(np.float32); continue
        out.setdefault(b or 'main', {})[c] = v.astype(np.float32)
    return out
def rgb(x):
    if isinstance(x, dict): x = np.stack([x[c] for c in ('RGB' if 'R' in x else 'XYZ')], -1)
    return np.ascontiguousarray(x[..., :3], np.float32)
def alpha(x): return x['A'] if isinstance(x, dict) else x[..., 3]
dev = oidn.NewDevice(); oidn.CommitDevice(dev)
def clean(c, al=None, no=None):
    h, w = c.shape[:2]; out = np.zeros_like(c); f = oidn.NewFilter(dev, 'RT'); oidn.SetSharedFilterImage(f, 'color', c, oidn.FORMAT_FLOAT3, w, h)
    if al is not None: oidn.SetSharedFilterImage(f, 'albedo', al, oidn.FORMAT_FLOAT3, w, h); oidn.SetSharedFilterImage(f, 'normal', no, oidn.FORMAT_FLOAT3, w, h)
    oidn.SetSharedFilterImage(f, 'output', out, oidn.FORMAT_FLOAT3, w, h); oidn.RawFunctions.oidnSetFilter1b(f, b'hdr', True) if hasattr(oidn.RawFunctions, 'oidnSetFilter1b') and oidn.RawFunctions.oidnSetFilter1b else None
    oidn.CommitFilter(f); oidn.ExecuteFilter(f); oidn.ReleaseFilter(f); return out
import ctypes
lib = ctypes.CDLL([os.path.join(r, x) for r, _, fs in os.walk('/tmp/claude-0/s/795634908458/scratchpad/dl2/oi') for x in fs if x.startswith('libOpenImageDenoise')][0]); fn = lib.oidnSetFilter1b; fn.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool]; fn.restype = None; oidn.RawFunctions.oidnSetFilter1b = fn
for n in sys.argv[1:]:
    L = layers(R + n + '.exr'); key = lambda s: next((k for k in L if k.endswith(s)), None); L = {k.replace('Normal.X', 'Normal'): v for k, v in L.items()}; al, no = rgb(L[key('Denoising Albedo')]), rgb(L[key('Denoising Normal')]); G = {k.split('Combined_')[1]: k for k in L if 'Combined_' in k}; d = {}
    half = lambda x: np.ascontiguousarray(cv2.resize(x, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); al2, no2 = half(al), half(no)          # the screen's own light is soft, half size is plenty
    for g, k in sorted(G.items()):
        d[g] = clean(half(rgb(L[k])), al2, no2) if g[0] == 'z' else clean(rgb(L[k]), al, no)
    d['alpha'] = np.clip(alpha(L[key('.Combined') or key('Combined')]), 0, 1); J = json.load(open(R + n + '.json')); d['quad'] = np.array(J['quad'], np.float32)
    for s in 'sf':
        if os.path.exists(R + f'{n}_{s}.exr'): M = layers(R + f'{n}_{s}.exr'); m = next(iter(M.values())) if 'main' not in M else M['main']; d['m' + s] = np.clip(rgb(m)[..., 0], 0, 1)
    if os.path.exists(R + n + '_v.exr'):
        V = layers(R + n + '_v.exr')
        for g in ('torch', 'moon'): k = next(k for k in V if k.endswith('Combined_' + g)); d['v_' + g] = clean(rgb(V[k]))
    np.savez(R + n + '.npz', **{k: v.astype(np.float16) if k != 'quad' else v for k, v in d.items()}); print(n, {k: (v.shape, round(float(np.nanmean(v)), 4)) for k, v in d.items()})
