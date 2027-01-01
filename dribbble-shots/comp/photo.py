"""PW=2400 python3 photo.py <site> <out.png> <cam> <view> <page> [time]      one photo from the same scene, bigger than the film"""
import sys; site, out, cam, view, f, *t = sys.argv[1:]; sys.argv = ['comp.py', site, 'x']; import comp, cv2, importlib
E = comp.E; D = comp.page(int(f)); d = comp.ch.copy(); d[100:1135, 104:1944] = d[100:1135, 104:1944] * (1 - comp.hole) + D * comp.hole; v = getattr(E, view) if view.isidentifier() else tuple(map(float, view.split(',')))
cv2.imwrite(out, comp.grade(comp.one(cam, v, d, float(t[0]) if t else .5), 0)[..., ::-1])
