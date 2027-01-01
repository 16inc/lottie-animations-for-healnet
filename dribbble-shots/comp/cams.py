import math
io = lambda x, p: (lambda x: x ** p / (x ** p + (1 - x) ** p))(min(1., max(0., x)))
def mix(a, b, k): z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * k); q = k if abs(a[2] - b[2]) < 1e-3 else (1 / a[2] - 1 / z) / (1 / a[2] - 1 / b[2]); return (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, z)
def make(shots, cut=.20, push=1.55, floor=1.0):
    """shots: [cam, from, to, [(t0, t1, view, power), ...]] ; inside a shot the camera holds, then snaps. Shots hand over by pushing through."""
    def at(s, u):
        v = s[3][0][2]
        for t0, t1, w, p in s[3][1:]:
            if u >= t0: v = mix(prev(s, t0), w, io((u - t0) / (t1 - t0), p))
        return v
    def prev(s, t):
        v = s[3][0][2]
        for t0, t1, w, p in s[3][1:]:
            if t0 < t - 1e-6: v = w
        return v
    def camera(u):
        out = []
        for i, s in enumerate(shots):
            a, b = s[1], s[2]
            if not (a - .03 <= u < b + .03): continue
            v = at(s, u); k = 1.
            if i > 0 and u < a + cut * 1.9: q = min(1, max(0, (a + cut * 1.9 - u) / (cut * 1.9))); v = (v[0], v[1], v[2] * min(push, v[2] / floor) ** (-(q ** 3.2)))
            if i < len(shots) - 1 and u > b - cut: q = min(1, (u - b + cut) / cut); v = (v[0], v[1], v[2] * push ** (q ** 3.0))
            if i > 0 and u < a + .03: k = (u - a + .03) / .06
            if i < len(shots) - 1 and u > b - .03: k = 1 - (u - b + .03) / .06
            out.append((s[0], v, k))
        return out
    return camera
