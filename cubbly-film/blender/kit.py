"""Shared parts for the Cubbly film's 3D scenes: materials, rounded prisms, the desk set. Metres, camera looks toward +Y."""
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene

def principled(name, color, rough=0.5, metal=0.0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*(srgb(color) if isinstance(color, str) else color), 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    for k, v in kw.items(): p.inputs[k].default_value = v
    return m

def rr(w, h, r, n=12):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def prism(name, outline, z0, z1, mat, plane='XY'):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    if plane == 'XY': a = [bm.verts.new((x, y, z0)) for x, y in outline]; b = [bm.verts.new((x, y, z1)) for x, y in outline]
    else: a = [bm.verts.new((x, z0, y)) for x, y in outline]; b = [bm.verts.new((x, z1, y)) for x, y in outline]
    bm.faces.new(a); bm.faces.new(list(reversed(b)))
    for i in range(len(outline)): j = (i + 1) % len(outline); bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(mat); return ob

def bevel(ob, w, seg=4, angle=40):
    m = ob.modifiers.new('bevel', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle)
    ob.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True
    for p in ob.data.polygons: p.use_smooth = True

def plaster(color='#DDD2C4'):
    m = bpy.data.materials.new('wall'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*srgb(color), 1); p.inputs['Roughness'].default_value = 0.94
    tc = nt.nodes.new('ShaderNodeTexCoord'); hs = []
    for scale, det in ((9, 5), (70, 8)):
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = 0.6; nt.links.new(tc.outputs['Object'], n.inputs['Vector']); hs.append(n)
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 0.35; nt.links.new(hs[1].outputs['Fac'], add.inputs[0]); nt.links.new(hs[0].outputs['Fac'], add.inputs[2])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.16; b.inputs['Distance'].default_value = 0.004; nt.links.new(add.outputs[0], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    return m

def walnut():
    m = bpy.data.materials.new('wood'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; N = nt.nodes.new; Lk = nt.links.new
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.30, 9.0, 9.0); Lk(tc.outputs['Object'], mp.inputs['Vector'])
    warp = N('ShaderNodeTexNoise'); warp.inputs['Scale'].default_value = 1.6; warp.inputs['Detail'].default_value = 3; Lk(mp.outputs['Vector'], warp.inputs['Vector'])
    wv = N('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 1.7; wv.inputs['Distortion'].default_value = 9; wv.inputs['Detail'].default_value = 4; wv.inputs['Detail Scale'].default_value = 1.4; Lk(mp.outputs['Vector'], wv.inputs['Vector'])
    mp2 = N('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (6, 420, 420); Lk(tc.outputs['Object'], mp2.inputs['Vector'])
    fib = N('ShaderNodeTexNoise'); fib.inputs['Scale'].default_value = 1.0; fib.inputs['Detail'].default_value = 6; Lk(mp2.outputs['Vector'], fib.inputs['Vector'])
    a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = 0.42; Lk(fib.outputs['Fac'], a.inputs[0])
    b = N('ShaderNodeMath'); b.operation = 'MULTIPLY_ADD'; b.inputs[1].default_value = 0.3; b.inputs[2].default_value = 0.0; Lk(wv.outputs['Fac'], b.inputs[0]); c = N('ShaderNodeMath'); c.operation = 'MULTIPLY_ADD'; c.inputs[1].default_value = 0.34; Lk(warp.outputs['Fac'], c.inputs[0]); Lk(b.outputs[0], c.inputs[2]); Lk(c.outputs[0], a.inputs[2])
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0.18; e[0].color = (*srgb('#6A3A1F'), 1); e[1].position = 0.86; e[1].color = (*srgb('#AC6B3E'), 1); mid = e.new(0.5); mid.color = (*srgb('#8F532E'), 1)
    Lk(a.outputs[0], r.inputs['Fac']); Lk(r.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.44; p.inputs['Coat Weight'].default_value = 0.22; p.inputs['Coat Roughness'].default_value = 0.3
    bw = N('ShaderNodeBump'); bw.inputs['Strength'].default_value = 0.06; bw.inputs['Distance'].default_value = 0.0006; Lk(fib.outputs['Fac'], bw.inputs['Height']); Lk(bw.outputs['Normal'], p.inputs['Normal'])
    return m

SW, SH = 0.6232 - 0.0244, 0.3620 - 0.0244          # the display's picture, metres
def desk_set():
    """wall, shelf, Studio Display, Mac mini, full-size Magic Keyboard, Magic Mouse. Returns the screen object."""
    ALU = principled('alu', '#DADBDD', 0.34, 1.0); ALU_D = principled('alu_d', '#8F9297', 0.4, 1.0); GLASS = principled('glass', '#050506', 0.07, **{'Coat Weight': 0.6, 'Coat Roughness': 0.04}); SCREEN = principled('screen', '#000000', 0.05, **{'Specular IOR Level': 0.35})
    PORT = principled('port', '#101012', 0.6); KEY = principled('key', '#F3F2EF', 0.42); MOUSE = principled('mouse', '#F7F6F3', 0.16, **{'Coat Weight': 0.6, 'Coat Roughness': 0.08}); CABLE = principled('cable', '#3A342F', 0.55); LEG = principled('legend', '#8C8C90', 0.6)
    prism('wall', [(-6, -4), (6, -4), (6, 5), (-6, 5)], 0.0, 0.03, plaster(), 'XZ')
    shelf = prism('shelf', [(-3.2, -0.34), (3.2, -0.34), (3.2, -0.0005), (-3.2, -0.0005)], -0.105, 0.0, walnut()); bevel(shelf, 0.004, 4)
    disp = bpy.data.objects.new('display', None); bpy.context.scene.collection.objects.link(disp); DW, DH, DD = 0.6232, 0.3620, 0.0190
    b = prism('d_back', rr(DW, DH, 0.0105, 14), 0.0, DD, ALU, 'XZ'); bevel(b, 0.003, 5); f = prism('d_glass', rr(DW - 0.0008, DH - 0.0008, 0.0101, 14), -0.0012, 0.0002, GLASS, 'XZ'); s = prism('screen', rr(SW, SH, 0.0022, 4), -0.00135, -0.00122, SCREEN, 'XZ')
    for o in (b, f, s): o.parent = disp
    disp.location = (0, -0.20, 0.122 + DH / 2); disp.rotation_euler = (math.radians(-2), 0, 0)
    base = prism('st_base', rr(0.150, 0.166, 0.006), 0.0, 0.0072, ALU); bevel(base, 0.002, 3); base.location = (0, -0.150, 0)
    neck = prism('st_neck', rr(0.150, 0.27, 0.003, 3), -0.0036, 0.0036, ALU, 'XZ'); bevel(neck, 0.0016, 3); neck.location = (0, -0.128, 0.138); neck.rotation_euler = (math.radians(-9), 0, 0)
    M = 0.127; mac = prism('mini', rr(M, M, 0.030, 18), 0.004, 0.050, ALU); bevel(mac, 0.0028, 5, 30); mac.location = (-0.505, -0.205, 0); ft = prism('mini_ft', rr(0.104, 0.104, 0.05, 20), 0.0, 0.0045, ALU_D); ft.parent = mac
    for x in (-0.040, -0.0265):
        q = prism('usbc', rr(0.0088, 0.0030, 0.00145, 6), -0.0006, 0.0016, PORT, 'XZ'); q.parent = mac; q.location = (x, -M / 2 - 0.0002, 0.021)
    q = prism('jack', rr(0.0044, 0.0044, 0.00215, 8), -0.0006, 0.0016, PORT, 'XZ'); q.parent = mac; q.location = (0.040, -M / 2 - 0.0002, 0.021)
    led = principled('led', '#FFFFFF', 0.3, **{'Emission Color': (1, 1, 1, 1), 'Emission Strength': 4}); q = prism('led', rr(0.0018, 0.0018, 0.00085, 5), -0.0006, 0.0009, led, 'XZ'); q.parent = mac; q.location = (0.050, -M / 2 - 0.0002, 0.021)
    kb = bpy.data.objects.new('kb', None); bpy.context.scene.collection.objects.link(kb); KW_, KD = 0.4187, 0.1149
    kbase = prism('kb_base', rr(KW_, KD, 0.0085, 8), 0.0, 0.0048, ALU); bevel(kbase, 0.0014, 3); kbase.parent = kb
    U = 0.01905; x0 = -KW_ / 2 + 0.0062; top = KD / 2 - 0.0062
    def key(cx, cy, w, h):
        k = prism('key', rr(w, h, 0.0019, 4), 0.0048, 0.0072, KEY); bevel(k, 0.0004, 2); k.parent = kb; k.location = (cx, cy, 0)
    G = 0.0029; rows = [[1] * 14, [1] * 13 + [1.5], [1.5] + [1] * 13, [1.75] + [1] * 11 + [1.75], [2.25] + [1] * 10 + [2.25], [1.25, 1.25, 1.25, 5.2, 1.25, 1.25, 1.25, 1.75]]
    MAIN = 14.5 * U - 0.0022; y = top
    for ri, r in enumerate(rows):
        h = 0.0108 if ri == 0 else 0.0159; pitch = (MAIN + G) / sum(r); x = x0
        for u in r: w = u * pitch - G; key(x + w / 2, y - h / 2, w, h); x += u * pitch
        y -= h + G
    y = top; blk = x0 + MAIN + 0.0068
    for ri in range(6):
        h = 0.0108 if ri == 0 else 0.0159
        for c in range(3):
            if ri == 3 or (ri == 4 and c != 1): continue
            key(blk + (c + .5) * (0.0159 + G) - G / 2, y - h / 2, 0.0159, h)
        for c in range(4):
            if ri == 5 and c == 1: continue
            if ri == 5 and c == 0: key(blk + 3 * (0.0159 + G) + 0.0048 + (0.0159 * 2 + G) / 2, y - h / 2, 0.0159 * 2 + G, h); continue
            cx = blk + 3 * (0.0159 + G) + 0.0048 + (c + .5) * (0.0159 + G) - G / 2
            if cx + 0.008 < KW_ / 2 - 0.003: key(cx, y - h / 2, 0.0159, h)
        y -= h + G
    kb.location = (0.335, -0.262, 0.0); kb.rotation_euler = (math.radians(2.4), 0, 0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0); mo = bpy.context.object; mo.name = 'mouse'; mo.scale = (0.0288, 0.0570, 0.0165)
    bm = bmesh.new(); bm.from_mesh(mo.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0], context='VERTS')
    for v in bm.verts: v.co.x = math.copysign(abs(v.co.x) ** 0.82, v.co.x); v.co.z = v.co.z ** 0.9
    bm.to_mesh(mo.data); bm.free(); mo.data.materials.append(MOUSE); [setattr(p, 'use_smooth', True) for p in mo.data.polygons]; mo.location = (0.645, -0.255, 0.004); mo.rotation_euler = (0, 0, math.radians(-5))
    rim = prism('m_rim', rr(0.0562, 0.1130, 0.026, 12), 0.0, 0.0042, ALU); rim.location = mo.location - Vector((0, 0, 0.004)); rim.rotation_euler = mo.rotation_euler
    cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0021; cu.bevel_resolution = 4; sp = cu.splines.new('BEZIER'); pts = [(-0.47, -0.150, 0.012), (-0.40, -0.10, 0.0024), (-0.24, -0.085, 0.0024), (-0.09, -0.10, 0.0024), (-0.02, -0.085, 0.03)]
    sp.bezier_points.add(len(pts) - 1)
    for bp, co in zip(sp.bezier_points, pts): bp.co = co; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cab = bpy.data.objects.new('cable', cu); bpy.context.scene.collection.objects.link(cab); cu.materials.append(CABLE)
    return s

def lights(sundir, sun=6.4, color='#FFEBD2', angle=0.9, sky=0.40, skycol='#DDDCE0', fill=45):
    sc = bpy.context.scene; d = bpy.data.lights.new('sun', 'SUN'); d.energy = sun; d.angle = math.radians(angle); d.color = srgb(color); o = bpy.data.objects.new('sun', d); sc.collection.objects.link(o); o.rotation_euler = Vector(sundir).normalized().to_track_quat('-Z', 'Y').to_euler()
    f = bpy.data.lights.new('fill', 'AREA'); f.energy = fill; f.size = 3.0; f.color = srgb('#EFE6DD'); fo = bpy.data.objects.new('fill', f); sc.collection.objects.link(fo); fo.location = (1.8, -3.4, 2.2); fo.rotation_euler = (Vector((0, 0, 0.2)) - fo.location).to_track_quat('-Z', 'Y').to_euler()
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*srgb(skycol), 1); bg.inputs['Strength'].default_value = sky
    return o, fo, bg

def camera(lens=50, fstop=0):
    sc = bpy.context.scene; cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.005; o = bpy.data.objects.new('cam', cd); sc.collection.objects.link(o); sc.camera = o
    if fstop: cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    return o

def cycles(spp, w, h, thresh=0.02):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = thresh; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; r.resolution_x, r.resolution_y = w, h; r.use_persistent_data = True; r.film_transparent = False
    sc.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.color_mode = 'RGB'; r.image_settings.exr_codec = 'DWAA'

PW, PH, PX, PZ = 0.64, 0.36, 0.98, 0.70                     # a print, and the spacing of the 3 x 3 on the wall
def poster_pos(i): return ((i % 3) - 1) * PX, (1 - i // 3) * PZ + 1.6
def poster_wall():
    """nine framed prints on the sunlit wall: thin walnut frames, white mounts, the picture itself a plain white card (the art is laid on afterwards)"""
    prism('wall', [(-7, -2), (7, -2), (7, 6), (-7, 6)], 0.0, 0.03, plaster(), 'XZ'); wd = walnut(); card = principled('card', (1, 1, 1), 0.85); mount = principled('mount', '#F6F3EC', 0.9); obs = []
    for i in range(9):
        x, z = poster_pos(i); F = 0.017; M = 0.030; W, H = PW + 2 * M, PH + 2 * M
        for (w, h, ox, oz) in ((W + 2 * F, F, 0, H / 2 + F / 2), (W + 2 * F, F, 0, -H / 2 - F / 2), (F, H, -W / 2 - F / 2, 0), (F, H, W / 2 + F / 2, 0)):
            b = prism('fr', rr(w, h, 0.0012, 2), -0.030, -0.001, wd, 'XZ'); bevel(b, 0.0015, 3); b.location = (x + ox, 0, z + oz)
        m = prism('mount', rr(W, H, 0.0005, 1), -0.012, -0.002, mount, 'XZ'); m.location = (x, 0, z); a = prism('art', rr(PW, PH, 0.0005, 1), -0.0128, -0.0118, card, 'XZ'); a.location = (x, 0, z); obs.append(a)
    return obs
