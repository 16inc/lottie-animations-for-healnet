"""sound.py <out folder> : every visual hit in the film gets its sound, from the cue lists the scenes wrote plus the camera moves of the 3D shots. No music, no voice, no ambience.
Each sample is lined up by its own attack or loudest moment, so what you hear lands on the frame where it happens."""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from edl import *; from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; SD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../sounds'); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); N = int(TOTAL / 60 * SR) + SR // 2; MIX = np.zeros((N, 2), np.float32); APP = np.zeros((N, 2), np.float32); R = np.random.default_rng(16); RAW = {}; LOG = []
def raw(f):
    if f not in RAW: x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f'{SD}/{f}', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2); assert len(x), f; RAW[f] = x / np.abs(x).max()
    return RAW[f]
def play(f, t, g=1.0, at=0.0, a=None, z=None, rate=1.0, pan=0.0, fo=.08, fi=.004, lo=None, hi=None, rev=False, bus=None):
    """at: the moment inside the sample that must land on t (seconds, original speed); a..z: the part that is used; g: peak level"""
    x = raw(f); a = 0 if a is None else a; z = len(x) / SR if z is None else z; x = x[int(a * SR):int(z * SR)].copy(); at -= a
    if rev: at = len(x) / SR - at; x = x[::-1]
    if rate != 1: n = int(len(x) / rate); i = np.arange(n) * rate; x = np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32); at /= rate
    if lo: x = sosfilt(butter(2, lo, 'hp', fs=SR, output='sos'), x, 0).astype(np.float32)
    if hi: x = sosfilt(butter(2, hi, 'lp', fs=SR, output='sos'), x, 0).astype(np.float32)
    k, j = min(len(x), int(fi * SR)), min(len(x), int(fo * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]; x[-j:] *= (np.cos(np.linspace(0, np.pi, j)) * .5 + .5)[:, None]; x *= g * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)], np.float32) * 1.414
    s = int(round((t - at) * SR)); c = max(0, -s); e = min(N, s + len(x)); b = MIX if bus is None else bus
    if e > s + c: b[s + c:e] += x[c:e - s]
    LOG.append((round(t, 3), f, g))
K_, W_ = 'ken/', 'rensei/'; n_ = {}
def turn(k, L): n_[k] = n_.get(k, -1) + 1; return L[n_[k] % len(L)]
# ---- what each kind of hit sounds like
def word(t, g=1, pan=0): play(K_ + 'immersivecontrol-button-click-sound-463065.mp3', t, .92 * g, at=.028, rate=turn('w', [1, 1.04, .97, 1.02]), pan=pan)
def pop(t, g=1, pan=0): f, at, z = turn('pop', [('creatorshome-sharp-pop-328170.mp3', .03, .20), ('ui-pop-up-2-197887.mp3', .03, .30), ('pop-2-269283.mp3', .03, .25), ('soft-subtle-ui-pop-sfx-348820.mp3', .12, .35)]); play(K_ + f, t, .55 * g, at=at, z=z, rate=turn('popr', [1, 1.12, .94, 1.19, 1.06]), pan=pan)
def morph(t, g=1, pan=0): f, at, z = turn('m', [('Granular, Transform, Move, Splash  (71).wav', .30, 1.05), ('Granular, Transform, Move, Splash (2).wav', .14, .90), ('Granular, Transform, Move, Splash — wyx.motion.mp3', .02, .62), ('Granular, Transform, Move, Splash  (38).wav', .25, 1.0), ('Granular, Transform, Move, Splash (9).wav', .01, .52)]); play(W_ + f, t + .10, .60 * g, at=at, z=z, fo=.3, pan=pan); play(K_ + 'simple-whoosh-382724.mp3', t + .16, .42 * g, at=.16, z=.5, fo=.15, pan=pan)
def swish(t, g=1, pan=0): f, at, z = turn('s', [('swoosh-014-383768.mp3', .30, .80), ('simple-whoosh-382724.mp3', .16, .50), ('swoosh-sound-effect-for-fight-scenes-or-transitions-2-149890.mp3', .09, .36), ('quick-double-swish-sfx-230502.mp3', .62, 1.0), ('woosh-230554.mp3', .45, .75)]); play(K_ + f, t, .52 * g, at=at, z=z, fo=.2, rate=turn('sr', [1, 1.07, .95]), pan=pan)
def cam(t, d, g=1, pan=0, land=None):
    """a camera move of d seconds whose fastest moment is at t"""
    play(K_ + 'universfield-swoosh-023-454830.mp3', t, .75 * g, at=.47, z=1.1, rate=np.clip(.75 / d, .7, 1.5), fo=.3, pan=-pan); play(K_ + 'whoosh-velocity-383019.mp3', t, .58 * g, at=.49, z=1.0, rate=np.clip(.62 / d, .7, 1.6), fo=.25, pan=pan)
    if land: play(K_ + 'whoosh-end-384629.mp3', land, .62 * g, at=.37, z=1.0, fo=.3); play(W_ + 'Granular, Button, Select (25).wav', land, .55 * g, at=.03, z=.40, fo=.2)
def sub(t, g=1, z=1.5): play(W_ + 'Impact, Sub, Drop.wav', t, .85 * g, at=.01, z=z, fo=z * .7)
def riser(t, g=1, d=1.0): play(W_ + 'Riser granular — wyx.motion.mp3', t, .50 * g, at=2.27, a=2.27 - d, z=2.33, fi=d * .7, fo=.05)
DOG = [2 ** (s / 12) for s in (0, 2, 4, 7, 9, 12, 14, 16, 19)]
def cue(t, k, g, pan=0):
    if k == 'word': word(t, g, pan)
    elif k == 'tick': play(K_ + 'soft-ui-pop-light-minimal-click-451232.mp3', t, .42 * g, at=.05, z=.35, fo=.2, rate=turn('tk', [1, 1.12, 1.26, 1.5]))
    elif k == 'pop': pop(t, g, turn('pp', [-.4, .3, -.15, .45]))
    elif k == 'morph': morph(t, g, turn('mp', [-.2, .2]))
    elif k in ('snap', 'snap2'): swish(t + .06, 1.15 * g, turn('sp', [-.45, .45])); play(W_ + turn('sb', ['Granular, Button, Select (13).wav', 'Granular, Button, Select (22).wav', 'Granular, Button, Select (17).wav']), t + .22, .30 * g, at=.06, z=.27, fo=.12)
    elif k == 'pull': cam(t + .40, .78, 1.05 * g, land=t + .76); riser(t + .4, .7, .8); sub(t + .74, .75)
    elif k == 'lift': play(W_ + 'Speed Transform.wav', t + .14, .55 * g, at=.53, a=.10, z=1.0, fo=.3, rate=1.15); play(K_ + 'universfield-swoosh-023-454830.mp3', t + .16, .55 * g, at=.47, z=1.0, fo=.3, rate=1.25)
    elif k == 'doors': play(W_ + 'Gradient Wipe SFX — wyx.motion.mp3', t + .30, .60 * g, at=1.09, a=.55, z=1.55, fi=.15, fo=.3); play(K_ + 'swoosh-2-359826.mp3', t + .28, .70 * g, at=.49, z=1.0, fo=.3); play(W_ + 'Granular, Button, Select (33).wav', t + .52, .55 * g, at=.11, z=.6, fo=.3)
    elif k == 'ding': play(K_ + 'sonar-ping-95840.mp3', t, .50 * g, at=.03, z=1.1, fo=.8, rate=turn('d', [1.189, 1.122, 1.059, 1.0, .891, .891, .891]))
    elif k == 'lock': play(W_ + 'Granular, Button, Select (13).wav', t, .85 * g, at=.05, z=.27); play(W_ + 'Enter.wav', t + .03, .70 * g, at=.07, z=.4, fo=.2)
    elif k == 'slide': swish(t + .08, .95 * g, .25)
    elif k == 'open': play(W_ + turn('o', ['Granular, Transform, Move, Splash (9).wav', 'Granular Combo (46).wav', 'Granular, Transform, Move, Splash — wyx.motion.mp3', 'Granular, Transform, Move, Splash  (38).wav']), t + .10, .50 * g, at=turn('oa', [.05, .85, .05, .25]), a=turn('ob', [0, .45, 0, 0]), z=turn('oz', [.5, 1.45, .6, .95]), fi=.03, fo=.3); swish(t + .12, .75 * g)
    elif k == 'card': play(K_ + 'flipcard-91468.mp3', t + .05, .70 * g, at=.53, a=.34, z=.80, fo=.1, rate=turn('c', [1, 1.08, 1.16])); pop(t + .16, .6 * g)
    elif k == 'type': play(K_ + 'keyboard-typing-fast-371229.mp3', t, .60 * g, a=.0, z=1.0, fo=.15)
    elif k == 'toggle': play(W_ + 'Granular, Button, Select (17).wav', t + .04, .80 * g, at=.10, z=.33); play(K_ + 'ui-sound-off-270300.mp3', t + .06, .32 * g, at=.25, a=.15, z=.6, fo=.25, rate=1.5)
    elif k == 'theme': i = n_['th'] = n_.get('th', -1) + 1; play(K_ + 'notification-pluck-off-269290.mp3', t + .08, .52 * g, at=.05, z=.5, fo=.35, rate=.75 * DOG[i % 9]); play(W_ + 'Granular, Transform, Move, Splash (52).wav', t + .14, .42 * g, at=.37, a=.12, z=1.0, fo=.35, rate=1 + .03 * i); swish(t + .16, .55 * g, turn('tp', [-.5, .5]))
    elif k == 'water': play(K_ + 'flowing-water-sound-effect-418728.mp3', t, .50 * g, a=9.2, z=10.6, fi=.25, fo=.6)
    elif k == 'whoosh': cam(t + .22, .5, .95 * g)
    elif k.startswith('app:'): f = k[4:]; f = {'cheer': 'stream-viewer-join'}.get(f, f); play(f'app/{f}.mp3', t, .50 * g, z=1.6, fo=.4, bus=APP)
    else: raise SystemExit('no sound for ' + k)
def scene(lay, name, start=0):
    I = json.load(open(f'{L}/{lay}/info.json')); T = START[name] / 60 + start / 60; end = {c[0]: c[2] for c in CUT}[name] / 60
    for c in I['cues']:
        if c['t'] + start / 60 < end - .05: cue(T + c['t'], c['k'], c['g'])
for n in 'FVNGCR': scene(n, n)
for l in ('A_w1', 'A_w2', 'A_w3', 'A_d'): scene(l, 'A')
for l in ('H_w1', 'H_i', 'H_a'): scene(l, 'H')
for l in ('B_w1', 'B_w2', 'B_d'): scene(l, 'B')
for l in ('E_w', 'E_d'): scene(l, 'E')
for i in range(8): scene(f'P_l{i}', 'P', round((.30 + i * .72 - .16) * 60) if i else 12)
# ---- small things that happen inside the screens
for t in (.62, 1.02, 1.36, 1.52): cue(START['V'] / 60 + t, 'tick', .55)                                        # who is talking
for t in (2.10, 2.46, 2.94, 3.44): pop(START['V'] / 60 + t, .55, .3)                                            # guesses coming in under the drawing
T1 = START['G'] / 60 + 8.22
for t, pn in ((.64, 0), (1.22, .05), (1.87, .1)): play(K_ + 'marimba-bloop-3-188151.mp3', T1 + t, .34, at=.08, z=.35, fo=.2, rate=1 + t * .12, pan=pn)   # players joining
for t in (.86, 1.10, 1.42, 1.60): play(K_ + 'bubble_pop_1-476367.mp3', T1 + t, .40, at=.07, fo=.02, rate=.9 + t * .2, pan=.55)                           # squads landing
play(W_ + 'Granular, Button, Select (25).wav', T1 + 1.74, .55, at=.03, z=.4, fo=.2, pan=-.5); swish(T1 + 1.72, .5, -.5)                                  # the round starts
# ---- the 3D camera: (scene, when it arrives, how long it travels, level, landing?)
for n, arr, d, g, ld in [('A', 2.05, .75, .9, 0), ('A', 4.25, 1.0, 1.1, 1), ('A', 6.9, 1.05, 1.1, 0), ('H', 1.95, .85, 1, 1), ('H', 3.65, .70, .9, 0), ('H', 5.25, .80, .9, 0), ('H', 6.75, .70, .9, 1), ('B', 3.0, .9, 1, 1), ('B', 6.0, .9, 1, 1), ('E', 1.15, 1.1, 1.1, 1), ('P', 6.56, .95, 1.1, 1), ('P', 8.61, .80, 1.1, 0)]: t = START[n] / 60 + arr; cam(t - d / 2, d, g, turn('cp', [-.3, .3]), t - .06 if ld else None)
for i in range(1, 8): t = START['P'] / 60 + .30 + i * .72; swish(t - .23, 1.15, .4 * (-1) ** i); play(W_ + 'Granular, Button, Select (25).wav', t - .03, .45, at=.03, z=.35, fo=.2, rate=1 + .04 * i)
for n, t, g in [('A', .28, .55), ('A', 4.2, 1), ('H', 1.88, .8), ('P', 6.48, .9), ('E', 1.08, .8), ('E', 1.66, 1)]: sub(START[n] / 60 + t, g, 1.6)
for n, t, d in [('A', 3.8, .9), ('A', 6.45, .9), ('P', 8.25, .9), ('E', 1.44, .5)]: riser(START[n] / 60 + t, .9, d)
for n, m in [('H', 13), ('B', 13)]: t = START[n] / 60 + m / 60; cam(t, .43, 1.15, .4, t + .20)
t = START['R'] / 60 + 20 / 60; play(K_ + 'simple-whoosh-02-433006.mp3', t, .75, at=1.23, a=.45, z=1.95, fi=.2, fo=.5); play(W_ + 'Granular Combo (46).wav', t, .30, at=.91, z=1.6, fi=.3, fo=.5); play(W_ + 'Gradient Wipe SFX — wyx.motion.mp3', t + .1, .42, at=1.09, a=.4, z=1.6, fi=.3, fo=.3)
# ---- a touch of the same room on everything, then loudness
ir = R.standard_normal((int(.32 * SR), 2)).astype(np.float32) * np.exp(-np.arange(int(.32 * SR)) / SR / .055)[:, None]; ir[:int(.006 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); wet = np.stack([fftconvolve(sosfilt(butter(2, [250, 7000], 'bp', fs=SR, output='sos'), (MIX + APP)[:, c]), ir[:, c])[:N] for c in (0, 1)], 1)
m = MIX + APP + .16 * wet; m = sosfilt(butter(2, 28, 'hp', fs=SR, output='sos'), m, 0); m = m[:int(TOTAL / 60 * SR)]; j = int(.25 * SR); m[-j:] *= np.linspace(1, 0, j)[:, None]
w = f'{OUT}/raw.wav'; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', w], input=m.astype(np.float32).tobytes(), check=True)
def lufs(f): o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = o[o.rfind('Summary'):]; return float(s.split('I:')[1].split('LUFS')[0]), float(s.split('Peak:')[1].split('dBFS')[0])
g = -14 - lufs(w)[0]
for _ in range(5):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', w, '-af', f'volume={g}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000', '-c:a', 'pcm_s24le', f'{OUT}/sfx.wav'], check=True); i, p = lufs(f'{OUT}/sfx.wav'); print(f'gain {g:.1f} dB -> {i} LUFS, peak {p} dBTP')
    if abs(i + 14) < .3: break
    g += (-14 - i)
json.dump(sorted(LOG), open(f'{OUT}/cues.json', 'w')); print(len(LOG), 'sounds')
