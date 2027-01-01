"""python3 sound.py <misty|waddle> <out.wav>     every move and hit gets its own sound, from the Kenyset and Rensei packs. It loops: tails past the end come back at the start."""
import sys, subprocess, numpy as np; from scipy.signal import butter, sosfilt
SITE, OUT = sys.argv[1], sys.argv[2]; SR = 48000; SD = '/home/user/lottie-animations-for-healnet/cubbly-film/sounds/'; LEN = dict(misty=21.2, waddle=17.8)[SITE]; N = int(round(LEN * SR)); MIX = np.zeros((N, 2), np.float32); RAW = {}; USED = []
def raw(f):
    if f not in RAW: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'quiet', '-i', SD + f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2); assert len(x), f; RAW[f] = x / np.abs(x).max()
    return RAW[f]
def loud(x): y = sosfilt(butter(2, 55, 'hp', fs=SR, output='sos'), x, 0); y = y + .6 * sosfilt(butter(1, 1500, 'hp', fs=SR, output='sos'), y, 0); w = int(.3 * SR); c = np.cumsum(np.pad((y ** 2).mean(1), (w, w))); return float(np.sqrt((c[w:] - c[:-w]).max() / w))
def play(f, t, g=1., at=0., a=0., z=None, rate=1., pan=0., fo=.08, fi=.004, lo=None, hi=None, rev=False, level=None):
    x = raw(f); z = len(x) / SR if z is None else z; x = x[int(a * SR):int(z * SR)].copy(); at -= a
    if rev: at = len(x) / SR - at; x = x[::-1]
    if rate != 1: n = int(len(x) / rate); i = np.arange(n) * rate; x = np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32); at /= rate
    if lo: x = sosfilt(butter(2, lo, 'hp', fs=SR, output='sos'), x, 0).astype(np.float32)
    if hi: x = sosfilt(butter(2, hi, 'lp', fs=SR, output='sos'), x, 0).astype(np.float32)
    k, j = min(len(x), int(fi * SR)), min(len(x), int(fo * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]; x[-j:] *= (np.cos(np.linspace(0, np.pi, j)) * .5 + .5)[:, None]
    if level: x *= level / max(1e-6, loud(x))
    x *= g * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)], np.float32) * 1.414; i = (np.arange(len(x)) + int(round((t - at) * SR))) % N; np.add.at(MIX, i, x)
K, W = 'ken/', 'rensei/'; X, Y, GR = W + 'wyx_sfxpack0.3.mp3', W + 'SaaS Sfx Audio all  01 mp3.mp3', W + 'Granular'
def move(t, f, a, z, at, g=1., **k): assert (f, a) not in USED, f; USED.append((f, a)); play(f, t, g, at=at, a=a, z=z, level=.16, **{**dict(fo=.3, fi=.02), **k})
pop = lambda t, i, g=.4, pan=0.: play(*[(K + 'creatorshome-sharp-pop-328170.mp3', t, g, .03, 0, .20), (K + 'ui-pop-up-2-197887.mp3', t, g, .03, 0, .30), (K + 'pop-2-269283.mp3', t, g, .03, 0, .25), (K + 'soft-subtle-ui-pop-sfx-348820.mp3', t, g, .12, 0, .35), (K + 'bubble_pop_1-476367.mp3', t, g, .07)][i % 5], rate=[1, 1.12, .94, 1.19, 1.06, .88][i % 6], pan=pan)
if SITE == 'misty':
    move(1.57, K + 'swoosh-06-351021.mp3', .10, 1.0, .39); move(3.30, GR + ' Combo (35).wav', .55, 1.95, 1.23, .9); move(5.22, X, 43.02, 44.50, 43.43, .9); move(9.38, Y, 6.28, 6.72, 6.35, .8, hi=13000); move(10.22, K + 'swoosh-015-383769.mp3', .15, 1.0, .50, .9); move(11.55, X, 24.72, 26.12, 25.40, .9); move(12.45, W + 'Speed Transform.wav', .10, 1.0, .53, .85, rate=1.15); move(14.80, Y, 4.40, 5.35, 4.74, .95); move(19.37, GR + ' Combo (37).wav', .55, 3.30, 1.84, .95, fi=.3, fo=1.2)
    for t, p, r in ((2.55, .3, 1.), (4.62, -.3, 1.1), (6.65, .3, .93), (13.65, -.3, 1.16), (18.35, -.3, 1.05), (20.45, -.3, .97)): play(W + 'Gradient Wipe SFX — wyx.motion.mp3', t, .20, at=.84, a=.25, z=1.35, rate=r, pan=p, fo=.3, fi=.1, lo=300)          # a finger across the fogged glass
    play(K + 'App Click 1.wav', 9.31, .55, at=.17, rate=.8); play(K + 'creatorshome-plop-333525.mp3', 9.33, .6, at=.09); play(K + 'simple-whoosh-382724.mp3', 9.36, .36, at=.16, a=.05, z=.5, rate=.55, lo=2500, fo=.5)     # the can gives
    play(K + 'bubble-pops-272427.mp3', 10.70, .30, at=.0, a=0, z=3.6, rate=1.9, fo=.5); play(K + 'flowing-water-sound-effect-418728.mp3', 11.45, .16, at=2.0, a=2.0, z=3.1, fi=.25, fo=.5); play(K + 'freesound_community-appearance-effect-6733.mp3', 10.75, .22, at=1.31, a=.3, z=2.4, fi=.3, fo=.8)
    for i, t in enumerate((13.85, 13.96, 14.10, 14.23, 14.33, 14.44, 14.52)): play(K + ('creatorshome-plop-333525.mp3', 'bubble-254777.mp3', 'multi-pop-2-188167.mp3')[i % 3], t, .26, at=(.09, .25, .05)[i % 3], rate=(1, .8, .9, 1.2, .72, 1.1, .85)[i], pan=(-.5, .4, 0, -.3, .5, -.1, .3)[i])
    for i, t in enumerate((16.80, 17.02, 17.25)): play(W + 'Granular, Transform, Move, Splash (52).wav', t, .22, at=.47, a=.2, z=1.0, rate=(1, 1.12, .9)[i], pan=(-.4, 0, .4)[i], fo=.3); pop(t, i, .34, (-.4, 0, .4)[i])
    for i, t in enumerate((17.40, 17.52, 17.72)): play(W + 'Impact, Sub, Drop.wav', t, .22, z=.7, rate=(1.3, 1.45, 1.2)[i], fo=.5, hi=900); play(K + 'flipcard-91468.mp3', t + .01, .40, at=.34, a=.3, z=.75, rate=(1.1, 1.25, .95)[i], lo=900, pan=(0, .2, .4)[i])
else:
    play(K + 'App Click 11.wav', 1.34, .5, at=.11, rate=.85, pan=-.4)
    play(K + 'App Click 1.wav', 16.95, .42, at=.17, rate=.72, pan=-.3)
    move(1.62, K + 'swoosh-010-352856.mp3', .25, 1.0, .48, .9, rate=1.1); move(2.45, GR + ', Transform, Move, Splash 2 — wyx.motion.mp3', 0, 1.30, .43, .8, fo=.5); move(5.25, X, 22.10, 22.95, 22.57, .9); move(7.00, Y, 1.80, 2.75, 2.03, .85); move(8.55, GR + ' combo 2 — wyx.motion.mp3', .62, 2.60, 1.16, .9, fo=1.); move(10.45, X, 19.50, 20.62, 19.93, .85); move(11.05, GR + ', Transform, Move, Splash, Warps — wyx.motion.mp3', 0, .95, .22, .6, fo=.35); move(15.66, GR + ' Combo (46).wav', .2, 1.9, .96, .55, fo=.6)
    for i, t in enumerate((3.95, 4.12, 4.30, 4.46, 4.64)): pop(t, i, .30, (.2, .5, .1, .6, .35)[i])
    play(W + 'Impact, Sub, Drop.wav', 5.98, .5, fo=2.2, hi=1400); play(K + 'sonar-ping-95840.mp3', 9.18, .16, at=.1, rate=.7, fo=2.); play(W + 'Impact, Wobbler, Sub, Drop.wav', 16.02, .15, at=.06, z=.68, fo=.4)
    for i, t in enumerate((13.62, 14.20, 14.64, 15.24)): play(K + 'immersivecontrol-button-click-sound-463065.mp3', t, .40, at=.028, rate=(1, 1.06, .95, 1.1)[i], pan=(-.3, .1, .3, 0)[i])
MIX = np.roll(MIX, -int(round(dict(misty=0, waddle=1000 / 60)[SITE] * SR)), 0); pk = np.abs(MIX).max(); MIX = np.tanh(MIX * 1.15 * (.85 / max(pk, .85)) * 1.) ; MIX *= .84 / np.abs(MIX).max()
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', OUT], input=MIX.tobytes()); print(SITE, 'moves', len(USED), 'peak in', round(float(pk), 2))
