"""The detective's office: desk, filing cabinet, board, window, lamp, telephone, hat stand, television, boxes, folder."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
rng = np.random.default_rng(4)
def B(w, d, h, x=0, y=0, z=0, mat="wood", b=.012, n=3, mid=2): return box(w, d, h, b, n, mat, mid).move(x, y, z)

def handle(w, mat="brass"):
    a = np.linspace(0, 1, 22); p = np.stack([(a - .5) * w, -.045 * np.sin(np.pi * a) ** .45, 0 * a], -1)
    return [tube(p, .0085, 3, mat), lathe([(.018, 0), (.018, .006), (.010, .010)], 5, mat, cap=(False, True)).turn("X", 90).move(-w / 2, 0, 0), lathe([(.018, 0), (.018, .006), (.010, .010)], 5, mat, cap=(False, True)).turn("X", 90).move(w / 2, 0, 0)]

def desk():
    H = .86; out = [B(3.7, 1.62, .075, 0, 0, H - .075, b=.022, n=4, mid=4), B(3.56, 1.5, .03, 0, 0, H - .108, b=.01), B(2.05, .98, .010, 0, -.20, H - .004, "leather", b=.005)]
    edge = []
    for x0, x1, y0, y1 in ((-1.02, 1.02, -.70, -.685), (-1.02, 1.02, .285, .30), (-1.03, -1.015, -.70, .30), (1.015, 1.03, -.70, .30)): edge.append(B(x1 - x0, y1 - y0, .006, (x0 + x1) / 2, (y0 + y1) / 2, H + .002, "brass", b=.002, n=2))
    out += edge
    for s in (-1, 1):
        out.append(B(.98, 1.34, H - .14, s * 1.24, 0, .04)); out.append(B(1.04, 1.40, .07, s * 1.24, 0, 0, b=.02))
        for i in range(3):
            z = .11 + i * .215; out.append(B(.86, .03, .195, s * 1.24, -.68, z, b=.010)); out.append(B(.74, .02, .125, s * 1.24, -.697, z + .035, b=.008)); out += [q.move(s * 1.24, -.71, z + .10) for q in handle(.20)]
        for k in range(3): out.append(B(.30, .02, H - .30, s * 1.24 + (k - 1) * .31, .675, .12, b=.008))
    out.append(B(1.5, .05, .50, 0, .58, .24)); return out

def cabinet():
    """Shell plus four drawers that slide; each drawer's origin is at its closed place."""
    W, D, H = 1.06, 1.24, 2.62; t = .035; shell = [B(t, D, H, -W / 2 + t / 2, 0, 0, "tin"), B(t, D, H, W / 2 - t / 2, 0, 0, "tin"), B(W, D, t, 0, 0, H - t, "tin"), B(W, t, H, 0, D / 2 - t / 2, 0, "tin"), B(W, D, .07, 0, 0, 0, "tin")]
    for i in range(5): shell.append(B(W - .04, .05, .03, 0, -D / 2 + .03, .06 + i * .628, "tin", b=.006))
    build("cabinet", shell)
    for i in range(4):
        h = .585; z = .085 + i * .628; w = W - .10; parts = [B(W - .075, .035, h, 0, -D / 2, 0, "tin", b=.014, n=4), B(w, .02, h - .16, 0, D / 2 - .12, .02, "tinin"), B(.02, D - .14, h - .16, -w / 2, -.05, .02, "tinin"), B(.02, D - .14, h - .16, w / 2, -.05, .02, "tinin"), B(w, D - .14, .02, 0, -.05, .02, "tinin")]
        parts += [q.move(0, -D / 2 - .018, h * .36) for q in handle(.26, "steel")]
        f = [B(.30, .012, .012, 0, -D / 2 - .020, h * .60, "steel", b=.004), B(.30, .012, .012, 0, -D / 2 - .020, h * .60 + .13, "steel", b=.004), B(.012, .012, .14, -.15, -D / 2 - .020, h * .60, "steel", b=.004), B(.012, .012, .14, .15, -D / 2 - .020, h * .60, "steel", b=.004)]
        o = build(f"drawer{i}", parts + f, pivot=True); o.location = (0, 0, z)
        c = build(f"label{i}", grid(lambda u, v: ((u - .5) * .28, 0 * u - D / 2 - .0185, (v) * .12 + h * .60 + .012), 2, 2, "card"), pivot=False); c.parent = o

def board():
    W, H = 4.7, 2.75; f = .11; o = [B(W + 2 * f, .07, f, 0, 0, -f, b=.02), B(W + 2 * f, .07, f, 0, 0, H, b=.02), B(f, .07, H, -W / 2 - f / 2, 0, 0, b=.02), B(f, .07, H, W / 2 + f / 2, 0, 0, b=.02)]
    build("boardFrame", o); build("boardCork", grid(lambda u, v: ((u - .5) * W, 0 * u + .012, v * H), 24, 14, "cork"))

def window():
    """Tall sash window; the opening is 2.0 x 2.7. Slats come one by one from the page."""
    W, H = 2.0, 2.7; f = .13; o = [B(W + 2 * f, .20, f, 0, 0, H, b=.02), B(f, .20, H, -W / 2 - f / 2, 0, 0, b=.02), B(f, .20, H, W / 2 + f / 2, 0, 0, b=.02), B(W + .52, .42, .07, 0, -.08, -.07, b=.02), B(W + .38, .16, .12, 0, .0, -.19, b=.02), B(W + .46, .24, .07, 0, -.02, H + f, b=.02)]
    o += [B(.05, .07, H, 0, .03, 0, b=.01), B(W, .09, .07, 0, .03, H * .5 - .035, b=.012), B(W, .07, .035, 0, .03, H * .76, b=.008), B(W, .07, .035, 0, .03, H * .24, b=.008), B(W + .02, .10, .09, 0, -.07, H - .09, "slat", b=.015)]
    build("window", o)
    build("pane", grid(lambda u, v: ((u - .5) * W, 0 * u + .045, v * H), 2, 2, "pane"))
    s = grid(lambda u, v: ((u - .5) * (W - .04), (v - .5) * .115, .010 * np.cos((v - .5) * np.pi)), 40, 6, "slat"); build("slat", s)

def lamp():
    """Banker's lamp, origin under the foot."""
    foot = lathe([(.19, 0), (.20, .008), (.20, .028), (.17, .040), (.06, .052), (.030, .070), (.022, .10), (.022, .30), (.030, .33), (.020, .36), (.020, .60), (.030, .62)], 14, "brass", cap=(True, True)); foot.f = foot.f
    a = np.linspace(-.5, .5, 30); arm = tube(np.stack([a * 0, -.02 - .10 * np.cos(a * np.pi), .62 + .09 * (a + .5)], -1), .012, 3, "brass")
    def sh(u, v): t = (u * 1.0 - .5) * np.pi * 1.12; r = .135; e = 1 - .22 * abs(v * 2 - 1) ** 6; return (v - .5) * .62, -.13 + r * np.sin(t) * e, .64 + r * .92 * np.cos(t) * e
    shade = grid(sh, 18, 26, "jade"); inner = grid(lambda u, v: [q * s + o for q, s, o in zip(sh(u, v), (.985, .97, .97), (0, -.004, .012))], 18, 26, "opal", flip=True); tube_ = tube([(-.2, -.13, .66), (.2, -.13, .66)], .020, 3, "bulb")
    return [foot, arm, shade, inner, tube_]

def phone():
    b = B(.50, .42, .17, 0, 0, 0, "bake", b=.05, n=5, mid=6); b.warp(lambda v: np.stack([v[:, 0] * (1 - .30 * v[:, 2] / .17), (v[:, 1] - .04) * (1 - .40 * v[:, 2] / .17) + .04, v[:, 2] * (1 + .32 * smoothstep(-.1, .2, v[:, 1]))], -1))
    dial = lathe([(.118, 0), (.122, .006), (.118, .012), (.060, .014)], 12, "steel", cap=(False, True)); hub = lathe([(.050, .012), (.050, .020), (.040, .024)], 8, "card", cap=(False, True)); holes = [lathe([(.0165, .0125), (.0165, .0155)], 4, "hole", cap=(False, True)).move(.088 * math.cos(a), .088 * math.sin(a), 0) for a in np.linspace(.5, TAU - .6, 10)]
    d = [q.turn("X", 34).move(0, -.085, .165) for q in [dial, hub] + holes]
    c = [B(.05, .07, .07, s * .13, .09, .20, "bake", b=.018) for s in (-1, 1)]
    s = np.linspace(-1, 1, 30); grip = tube(np.stack([s * .25, 0 * s + .09, .315 - .055 * abs(s) ** 2.6], -1), .034 + .006 * (1 - s * s), 4, "bake"); ends = [lathe([(.040, .05), (.060, .02), (.068, -.02), (.062, -.040), (.02, -.044)][::-1], 8, "bake", cap=(True, True)).move(x * .265, .09, .255) for x in (-1, 1)]
    t = np.linspace(0, 1, 420); cx = .30 + .22 * np.sin(t * 3.0); cord = tube(np.stack([cx * 1 + .018 * np.cos(t * TAU * 34) - .02, .10 - .34 * t + .018 * np.sin(t * TAU * 34), .020 + .16 * (1 - smoothstep(0, .25, t)) + .010 * np.sin(t * TAU * 34)], -1), .0062, 1, "bake"); return [b] + d + c + [grip] + ends + [cord]

def mug():
    m = lathe([(.085, 0), (.098, .006), (.102, .03), (.102, .22), (.098, .228), (.092, .222), (.090, .04), (.03, .032)], 14, "china", cap=(True, True)); h = np.linspace(-.5, .5, 24) * np.pi; e = tube(np.stack([.10 + .075 * np.cos(h), 0 * h, .12 + .070 * np.sin(h)], -1), .0135, 3, "china"); c = lathe([(.089, .19), (.02, .191)], 12, "coffee", cap=(False, True)); return [m, e, c]

def plate():
    """Last night's supper: a plate and what is left of the fish."""
    p = [lathe([(.10, 0), (.17, .004), (.26, .030), (.268, .036), (.262, .040), (.17, .014), (.05, .010)], 20, "china", cap=(True, True))]; z = .030
    s = np.linspace(-.17, .12, 20); p.append(tube(np.stack([s, 0 * s, z + .008 * np.sin(s * 9)], -1), .0062, 2, "bone"))
    for i, x in enumerate(np.linspace(-.09, .09, 8)):
        L = .030 + .034 * math.sin(math.pi * (i + 1) / 9.5)
        for q in (-1, 1): a = np.linspace(0, 1, 8); p.append(tube(np.stack([x - .022 * a, q * L * a, z + .012 * np.sin(a * 3)], -1), np.linspace(.0042, .0016, 8), 1, "bone"))
    hd = cube_sphere(8, "bone").scale(.050, .036, .016).move(.145, 0, z + .004); eye = lathe([(.0095, 0), (.0095, .003)], 3, "hole", cap=(False, True)).move(.150, .004, z + .0175)
    for q in (-1, 1): a = np.linspace(0, 1, 8); p.append(tube(np.stack([-.17 - .055 * a, q * .045 * a, z + 0 * a], -1), np.linspace(.006, .003, 8), 1, "bone"))
    return p + [hd, eye]

def fedora():
    def top(v):
        x, y, z = v.T; k = smoothstep(.06, .26, z); pinch = 1 - .20 * k * np.exp(-((y + .17) / .12) ** 2); dent = .055 * smoothstep(.17, .27, z) * np.exp(-(x / .075) ** 2) * (1 - .3 * smoothstep(0, .2, y)); return np.stack([x * pinch * .88, y, z - dent], -1)
    crown = lathe([(.205, .012), (.203, .05), (.200, .09), (.192, .16), (.180, .215), (.150, .250), (.09, .262), (.03, .262)], 18, "felt", cap=(False, True)).warp(top)
    band = lathe([(.2095, .014), (.2105, .030), (.2085, .072), (.2065, .078)], 18, "band").warp(top)
    brim = lathe([(.204, .012), (.25, .006), (.31, .004), (.355, .012), (.362, .020), (.355, .024), (.31, .014), (.25, .016), (.204, .024)][::-1], 24, "felt").warp(lambda v: np.stack([v[:, 0] * .90, v[:, 1], v[:, 2] + .30 * v[:, 0] ** 2 * (1 - .8 * smoothstep(0, -.3, v[:, 1])) - .22 * np.clip(-v[:, 1] - .18, 0, 1)], -1)); return [crown, band, brim]

def stand():
    p = [lathe([(.05, .1), (.028, .2), (.024, 1.0), (.030, 1.9), (.020, 2.55), (.034, 2.60), (.034, 2.64), (.012, 2.68)], 6, "wood", cap=(True, True))]
    for i in range(4): a = i * TAU / 4 + .4; t = np.linspace(0, 1, 18); p.append(tube(np.stack([np.cos(a) * (.02 + .34 * t), np.sin(a) * (.02 + .34 * t), .22 * (1 - t) ** 2 + .016], -1), .020, 2, "wood"))
    for i in range(5): a = i * TAU / 5; t = np.linspace(0, 1, 18); p.append(tube(np.stack([np.cos(a) * (.02 + .20 * t), np.sin(a) * (.02 + .20 * t), 2.26 + .05 * np.sin(t * 4.4) + .17 * t ** 2], -1), .0135, 2, "wood"))
    return p

def tv():
    """Old wooden television, origin under it, screen towards the viewer."""
    W, D, H = 1.28, .86, .98; b = [B(W, D, H, 0, 0, .10, "wood", b=.06, n=5, mid=6), B(W - .09, .03, H - .09, 0, -D / 2 - .001, .145, "bake", b=.014, n=3)]
    for sx in (-1, 1):
        for sy in (-1, 1): b.append(lathe([(.030, .12), (.022, 0)], 4, "brass", cap=(True, True)).move(sx * .5, sy * .3, 0))
    sw, sh, cx, cz = .84, .68, -.14, .59
    def rim(k, y): return lambda u, v: (cx + np.sign(np.cos(u * TAU)) * abs(np.cos(u * TAU)) ** .34 * (sw / 2 + .035 + k * (.5 - v) * .03), 0 * u + y - .030 * np.sin(v * np.pi), cz + np.sign(np.sin(u * TAU)) * abs(np.sin(u * TAU)) ** .34 * (sh / 2 + .035 + k * (.5 - v) * .03))
    b.append(grid(rim(3.2, -D / 2 - .010), 96, 8, "brass", close_u=True)); knobs = [q.turn("X", 90).move(.46, -D / 2 - .014, z) for z in (.84, .64) for q in [lathe([(.066, 0), (.066, .010), (.050, .016), (.046, .050), (.040, .056)], 10, "steel", cap=(False, True))]]
    grille = [B(.17, .012, .010, .46, -D / 2 - .018, .28 + i * .030, "brass", b=.004, n=2) for i in range(7)]; ears = [lathe([(.075, 0), (.075, .02), (.05, .05), (.02, .065)], 8, "bake", cap=(True, True)).move(-.05, .05, H + .10)] + [tube([(-.05, .05, H + .15), (-.05 + s * .42, .05 + .04 * s, H + .15 + q)], .0055, 2, "steel") for s, q in ((-1, .58), (1, .66))] + [cube_sphere(4, "steel").scale(.013).move(-.05 + s * .42, .05 + .04 * s, H + .15 + q) for s, q in ((-1, .58), (1, .66))]
    build("tv", b + knobs + grille + ears)
    def scr(u, v):
        x, y = u * 2 - 1, v * 2 - 1; k = (abs(x) ** 7 + abs(y) ** 7) ** (1 / 7.) ; m = np.maximum(abs(x), abs(y)); q = np.where(k > 1e-6, m / np.maximum(k, 1e-6), 1); x, y = x * q, y * q
        return cx + x * (sw / 2 + .012), -D / 2 - .012 - .045 * (1 - x * x) * (1 - y * y) , cz + y * (sh / 2 + .012)
    build("tvScreen", grid(scr, 40, 32, "screen"))

def boxes():
    for k, (w, d, h) in enumerate(((.92, .74, .56), (.86, .70, .52), (.90, .72, .50))):
        p = [B(w, d, h, 0, 0, 0, "kraft", b=.010), B(w + .035, d + .035, .13, 0, 0, h - .06, "kraft", b=.012), B(.17, .012, .05, 0, -d / 2 - .002, h * .62, "hole", b=.004, n=2)]; build(f"crate{k}", p)

def stacks():
    """Piles of old case files."""
    for k, n in enumerate((14, 22, 9)):
        z = 0; p = []
        for i in range(n):
            h = rng.uniform(.010, .034); q = B(.62 * rng.uniform(.94, 1.03), .84 * rng.uniform(.96, 1.02), h, 0, 0, 0, "manila" if rng.random() < .55 else "paper", b=.003, n=1, mid=2).turn("Z", rng.normal(0, 4.5)).move(rng.normal(0, .012), rng.normal(0, .012), z); z += h + .001; p.append(q)
        build(f"stack{k}", p)

def folder():
    """Landscape manila folder lying on its back: the back with its tab, and a cover that hinges along the bottom edge."""
    W, H = 1.56, 1.10; t = .010
    def sheet(tab):
        s = [B(W, H, t, 0, H / 2, 0, "manila", b=.004, n=2, mid=12)]
        if tab: s.append(B(.50, .11, t, .42, H + .045, 0, "manila", b=.004, n=2, mid=4))
        return s
    build("folderBack", sheet(True)); c = build("folderCover", sheet(False), pivot=True); c.location = (0, 0, .03)

def pin():
    return [lathe([(.022, .030), (.016, .034), (.013, .050), (.016, .066), (.027, .074), (.029, .082), (.022, .090)], 6, "pin", cap=(True, True)), lathe([(.0035, -.01), (.0035, .032)], 2, "steel")]

def clip():
    a = []
    for x, y, r, s, e in ((0, .09, .030, 0, 1), (0, -.09, .024, 1, 2), (.006, .06, .018, 0, 1)):
        t = np.linspace(s, e, 14) * np.pi; a += [(x + r * math.cos(q), y + r * math.sin(q), 0) for q in t]
    return tube(a, .0052, 2, "steel")

if __name__ == "__main__":
    reset(); build("desk", desk()); cabinet(); board(); window(); build("lamp", lamp()); build("phone", phone()); build("mug", mug()); build("plate", plate()); build("fedora", fedora()); build("stand", stand()); tv(); boxes(); stacks(); folder(); build("pin", pin()); build("paperclip", clip()); bpy.context.view_layer.update(); report(); export("office")
    if "preview" in sys.argv:
        O = bpy.data.objects; at = dict(desk=(0, 0, 0), cabinet=(3.4, 0, 0), boardFrame=(0, 2, 1), boardCork=(0, 2, 1), window=(-4.2, 1, .8), pane=(-4.2, 1, .8), slat=(-4.2, .8, 2), lamp=(-1.4, .2, .86), phone=(1.35, .2, .86), mug=(.85, .35, .86), plate=(-.9, .35, .87), fedora=(4.9, .2, 1.2), stand=(5.2, 0, 0), tv=(6.6, 0, 0), tvScreen=(6.6, 0, 0), crate0=(2.2, -2.2, 0), crate1=(2.2, -2.2, .57), crate2=(3.3, -2.2, 0), stack0=(-2.3, -1.8, 0), stack1=(-3.2, -1.8, 0), stack2=(4.4, -2.2, 0), folderBack=(0, -.35, .88), folderCover=(0, -.35, .90), pin=(0, -2, .3), paperclip=(.3, -2, .3))
        for k, p in at.items(): O[k].location = p
        for i in range(4): O[f"drawer{i}"].location.x = 3.4
        O["drawer2"].location.y = -.7; O["folderCover"].rotation_euler.x = math.radians(140); O["pin"].scale = (5,) * 3; O["paperclip"].scale = (3,) * 3; O["paperclip"].rotation_euler.x = 1.2
        C = dict(wood=(.10, .045, .022, .4), leather=(.02, .07, .04, .5), brass=(.7, .48, .2, .3, 1), tin=(.13, .16, .15, .45), tinin=(.08, .1, .1, .6), steel=(.5, .5, .52, .3, 1), card=(.8, .76, .62, .8), cork=(.42, .25, .13, .9), pane=(.05, .07, .12, .1), slat=(.6, .58, .52, .5), jade=(.01, .16, .09, .2), opal=(.8, .8, .75, .5), bulb=(1, .9, .6, .4), bake=(.012, .012, .014, .25), hole=(.005, .005, .005, .9), china=(.75, .74, .70, .25), coffee=(.03, .015, .008, .1), bone=(.8, .76, .66, .6), felt=(.10, .09, .085, .95), band=(.02, .02, .02, .5), screen=(.05, .06, .08, .1), kraft=(.34, .23, .13, .9), manila=(.72, .55, .32, .85), paper=(.82, .8, .74, .9), pin=(.6, .03, .03, .25))
        s = bpy.context.scene; import time; t0 = time.time()
        bpy.context.scene.render.engine = "CYCLES"; _p = preview
        def go(name, tg, dist, yaw, pitch, lens, size):
            s.render.engine = "CYCLES"; s.cycles.samples = 24; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = size
            if not s.world:
                s.world = bpy.data.worlds.new("w"); s.world.use_nodes = True; s.world.node_tree.nodes.get("Background").inputs[0].default_value = (.3, .32, .36, 1); l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); l.data.energy = 3; l.rotation_euler = (.8, 0, .6); s.collection.objects.link(l)
                for m, c in C.items():
                    b = bpy.data.materials.get(m)
                    if b: b.use_nodes = True; n = b.node_tree.nodes.get("Principled BSDF"); n.inputs["Base Color"].default_value = (*c[:3], 1); n.inputs["Roughness"].default_value = c[3]; n.inputs["Metallic"].default_value = c[4] if len(c) > 4 else 0
            cam = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
            if cam.name not in s.collection.objects: s.collection.objects.link(cam)
            cam.data.lens = lens; a, b = math.radians(yaw), math.radians(pitch); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); cam.location = Vector(tg) + d * dist; cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); s.camera = cam; s.view_settings.view_transform = "Standard"; s.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True); print(name, time.time() - t0)
        go("wide", (1, 0, 1.3), 15, 8, 14, 50, (1500, 800)); go("close", (.1, 0, .95), 4.6, -6, 28, 50, (1300, 800))
