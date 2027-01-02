import OpenEXR, numpy as np
def read(p):
    c = OpenEXR.File(p).channels(); k = list(c)
    if len(k) == 1: return np.asarray(c[k[0]].pixels, np.float32)
    o = [n for n in ('R', 'G', 'B', 'A') if n in c]; return np.stack([np.asarray(c[n].pixels, np.float32) for n in o], -1)
