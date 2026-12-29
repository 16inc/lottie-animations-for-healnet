"""An iPhone in one hand and an Android phone in the other, in the sun in front of the plaster wall.
python3 hands.py <mode sun|shade|sunonly|depth|ids> <outdir> <w> <h> <spp> <frame>...   (camera from shots.json 'H'; frame -1 = the wide view)"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import mhhand
MODE, OUT, W_, H_, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); FR = [int(x) for x in sys.argv[6:]]
sc = reset()
PH = {'iphone': dict(W=0.0719, H=0.1500, T=0.0086, R=0.0118, frame='#C8703A', back='#C8703A', bz=0.00165, hole=None), 'android': dict(W=0.0720, H=0.1528, T=0.0085, R=0.0098, frame='#B9BDB6', back='#DAD9D2', bz=0.0019, hole=0.0021)}
SCREEN = {}
def slab(name, w, h, r, y0, y1, mat, n=20, bev=0): o = prism(name, rr(w, h, r, n), y0, y1, mat, 'XZ'); bevel(o, bev, 5, 50) if bev else None; return o
def phone(kind, rig):
    p = PH[kind]; W, H, T, R = p['W'], p['H'], p['T'], p['R']; fr = principled(kind + '_frame', p['frame'], 0.30, 1.0); gl = principled(kind + '_glass', '#040405', 0.05, **{'Specular IOR Level': 0.5}); scr = principled(kind + '_screen', '#000000', 0.045, **{'Specular IOR Level': 0.4}); isl = principled('isl', '#010102', 0.12)
    obs = [slab(kind + '_body', W, H, R, -T / 2, T / 2, fr, bev=0.0013), slab(kind + '_front', W - 0.0011, H - 0.0011, R - 0.0005, -T / 2 - 0.00022, -T / 2 + 0.0002, gl), slab(kind + '_back', W - 0.0013, H - 0.0013, R - 0.0006, T / 2 - 0.0002, T / 2 + 0.0003, principled('bk', p['back'], 0.5))]
    sw, sh = W - 2 * p['bz'] - 0.0011, H - 2 * p['bz'] - 0.0011; s = slab(kind + '_screen', sw, sh, R - p['bz'] - 0.0003, -T / 2 - 0.00030, -T / 2 - 0.00024, scr, 24); obs.append(s); SCREEN[kind] = (sw, sh, -T / 2 - 0.0003, R - p['bz'] - 0.0003)
    if kind == 'iphone': pt = sw / 402; o = slab('island', 125 * pt, 36.7 * pt, 18.3 * pt, -T / 2 - 0.00036, -T / 2 - 0.00031, isl, 16); o.location.z = sh / 2 - (14 + 18.3) * pt; obs.append(o)
    else: o = slab('hole', 2 * p['hole'], 2 * p['hole'], p['hole'] - 1e-6, -T / 2 - 0.00036, -T / 2 - 0.00031, isl, 16); o.location.z = sh / 2 - 0.0042; obs.append(o)
    btn = [(-1, 0.047, 0.0068), (-1, 0.031, 0.0118), (-1, 0.0165, 0.0118), (1, 0.027, 0.0180)] if kind == 'iphone' else [(1, 0.040, 0.0105), (1, 0.0165, 0.0215)]
    for sd, z, h in btn: b = slab('btn', 0.0024, h, 0.0011, -0.0009, 0.0009, fr, 8); b.rotation_euler = (0, 0, math.radians(90)); b.location = (sd * (W / 2 + 0.0002), 0, z); obs.append(b); bevel(b, 0.0004, 3)
    for o in obs: o.parent = rig
    return p
def skin():
    m = bpy.data.materials.new('skin'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new
    def rgb(c): n = N('ShaderNodeRGB'); n.outputs[0].default_value = (*srgb(c), 1); return n.outputs[0]
    def mixc(f, a, b): n = N('ShaderNodeMix'); n.data_type = 'RGBA'; L(f, n.inputs['Factor']); L(a, n.inputs['A']); L(b, n.inputs['B']); return n.outputs['Result']
    def math_(op, a, b): n = N('ShaderNodeMath'); n.operation = op; L(a, n.inputs[0]) if not isinstance(a, (int, float)) else setattr(n.inputs[0], 'default_value', a); L(b, n.inputs[1]) if not isinstance(b, (int, float)) else setattr(n.inputs[1], 'default_value', b); return n.outputs[0]
    tc = N('ShaderNodeTexCoord').outputs['Object']
    def noise(s, d, r=0.55): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = r; L(tc, n.inputs['Vector']); return n.outputs['Fac']
    ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.0035; ao.samples = 8; cre = math_('SUBTRACT', 1.0, ao.outputs['AO']); geo = N('ShaderNodeNewGeometry').outputs['Pointiness']; ridge = N('ShaderNodeMapRange'); L(geo, ridge.inputs[0]); ridge.inputs[1].default_value = 0.50; ridge.inputs[2].default_value = 0.56
    c = mixc(math_('MULTIPLY', noise(130, 7, 0.65), 0.62), rgb('#D9AB90'), rgb('#C08A73')); c = mixc(math_('MULTIPLY', ridge.outputs[0], 0.45), c, rgb('#E0A590')); c = mixc(math_('MULTIPLY', cre, 0.75), c, rgb('#8E5847')); L(c, p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.47; p.inputs['Specular IOR Level'].default_value = 0.42; p.subsurface_method = 'BURLEY'; p.inputs['Subsurface Weight'].default_value = 0.35; p.inputs['Subsurface Radius'].default_value = (1.0, 0.36, 0.2); p.inputs['Subsurface Scale'].default_value = 0.0026
    v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 1500; L(tc, v.inputs['Vector']); w = N('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 260; w.inputs['Distortion'].default_value = 14; w.inputs['Detail'].default_value = 5; L(tc, w.inputs['Vector'])
    h = math_('ADD', math_('MULTIPLY', v.outputs['Distance'], 1.4), math_('MULTIPLY', w.outputs['Fac'], 0.30)); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.55; b.inputs['Distance'].default_value = 0.00022; L(h, b.inputs['Height']); L(b.outputs['Normal'], p.inputs['Normal']); return m
SKIN = skin(); NAIL = principled('nail', '#E3B2A0', 0.22, **{'Subsurface Weight': 0.3, 'Subsurface Scale': 0.0015, 'Coat Weight': 0.4, 'Coat Roughness': 0.12})
def knit(c1, c2):
    m = bpy.data.materials.new('knit'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; N, L = nt.nodes.new, nt.links.new; uv = N('ShaderNodeUVMap').outputs[0]; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (30, 70, 1); L(uv, mp.inputs[0])
    w = N('ShaderNodeTexWave'); w.bands_direction = 'X'; w.inputs['Scale'].default_value = 1.0; L(mp.outputs[0], w.inputs[0]); w2 = N('ShaderNodeTexWave'); w2.bands_direction = 'DIAGONAL'; w2.inputs['Scale'].default_value = 1.6; w2.inputs['Distortion'].default_value = 1.2; L(mp.outputs[0], w2.inputs[0]); a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = 0.4; L(w2.outputs['Fac'], a.inputs[0]); L(w.outputs['Fac'], a.inputs[2])
    r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*srgb(c2), 1); r.color_ramp.elements[0].position = 0.1; r.color_ramp.elements[1].color = (*srgb(c1), 1); r.color_ramp.elements[1].position = 0.7; L(a.outputs[0], r.inputs[0]); L(r.outputs[0], p.inputs['Base Color']); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.7; b.inputs['Distance'].default_value = 0.0009; L(a.outputs[0], b.inputs['Height']); L(b.outputs['Normal'], p.inputs['Normal']); p.inputs['Roughness'].default_value = 0.92; p.inputs['Sheen Weight'].default_value = 0.4; return m
def hand(kind, rig, flip, edge, thumb, sleeve):
    """a right hand behind the phone, fingertips over its left edge, thumb up the right one; flip = -1 makes it the left hand"""
    p = PH[kind]; W, T = p['W'], p['T']; arm, ob, HI = mhhand.build(sc); ob.name = kind + '_hand'; ob.data.materials.clear(); ob.data.materials.append(SKIN); ob.data.materials.append(NAIL); ab, me = arm.data.bones, ob.data
    for f in range(1, 6):
        bn = ab[f'finger{f}-3.R']; h, t = bn.head_local, bn.tail_local; ax = t - h; Ln = ax.length; ax.normalize(); zb = (bn.matrix_local.to_3x3() @ Vector((0, 0, 1))).normalized(); xb = ax.cross(zb).normalized(); g = ob.vertex_groups[f'finger{f}-3.R'].index
        st = {v.index for v in me.vertices if any(e.group == g and e.weight > 0.6 for e in v.groups)}; q = [me.vertices[i].co - h for i in st]; rad = max(abs(c.dot(zb)) for c in q); wid = max(abs(c.dot(xb)) for c in q)
        for pg in me.polygons:
            if all(i in st for i in pg.vertices):
                c = pg.center - h
                if c.dot(ax) / Ln > 0.42 and c.dot(zb) > 0.45 * rad and abs(c.dot(xb)) < 0.62 * wid: pg.material_index = 1
    mid = (HI['index_mcp'] + HI['pinky_mcp']) / 2; d = (mid - HI['wrist']).normalized(); n = (HI['back']).normalized(); n = (n - d * n.dot(d)).normalized(); x = n.cross(d); u = Vector((-0.80, 0.02, 0.60)).normalized(); nw = Vector((0, -1, 0)); nw = (nw - u * nw.dot(u)).normalized(); xw = nw.cross(u); R = Matrix((xw, nw, u)).transposed() @ Matrix((x, n, d))
    arm.matrix_world = Matrix.Translation(Vector((0.0155, 0.0315, -0.044)) - R @ HI['wrist'].lerp(mid, 0.55)) @ R.to_4x4(); bpy.context.view_layer.update(); pb = arm.pose.bones; SP = {2: 3, 3: 0, 4: -3, 5: -7}
    def curl(n, a1, a2):
        for k, a in ((1, a1), (2, a2), (3, 0.62 * a2)): b = pb[f'finger{n}-{k}.R']; b.rotation_mode = 'XYZ'; b.rotation_euler = (math.radians(a), 0, math.radians(SP[n]) if k == 1 else 0)
    for n, z in zip((2, 3, 4, 5), edge):
        goal = Vector((-W / 2 - 0.0030, -0.0010, z)); best = (9,)
        for rnd, (r1, r2) in enumerate((((-24, 64, 8), (0, 104, 8)), None and 0 or ((0, 0, 0), (0, 0, 0)))):
            if rnd: r1, r2 = (best[1] - 6, best[1] + 7, 2), (best[2] - 6, best[2] + 7, 2)
            for a1 in range(*r1):
                for a2 in range(*r2):
                    curl(n, a1, a2); bpy.context.view_layer.update(); e = ((arm.matrix_world @ pb[f'finger{n}-3.R'].tail) - goal).length + 0.00002 * abs(a1)
                    if e < best[0]: best = (e, a1, a2)
        curl(n, best[1], best[2])
    tgt = bpy.data.objects.new('t', None); sc.collection.objects.link(tgt); tgt.location = thumb; pole = bpy.data.objects.new('p', None); sc.collection.objects.link(pole); pole.location = (0.085, -0.035, -0.02); c = pb['finger1-3.R'].constraints.new('IK'); c.target = tgt; c.pole_target = pole; c.chain_count = 3; c.use_tail = True; bpy.context.view_layer.update()
    # the sleeve: a tube up the forearm with soft folds, its cuff just past the wrist
    wr = arm.matrix_world @ pb['wrist.R'].head; el = arm.matrix_world @ pb['lowerarm01.R'].head; ax = (el - wr).normalized(); a = ax.cross(Vector((0, 1, 0))).normalized(); b_ = ax.cross(a); vs, fs, uvs = [], [], []; NU, NV = 96, 90; Ls = 0.30
    for j in range(NV + 1):
        v = j / NV; s = 0.016 + v * Ls; rad = 0.0315 + 0.013 * v ** 0.7; cuff = 1 if s < 0.055 else 0; rad += -0.0028 * cuff - 0.006 * max(0, 1 - j / 1.5)
        for i in range(NU):
            t = 2 * math.pi * i / NU; fold = (0.0024 * math.sin(3 * t + 34 * s + 2 * math.sin(t)) + 0.0020 * math.sin(2 * t - 61 * s) + 0.0012 * math.sin(5 * t + 90 * s)) * (0.15 if cuff else 1); rr_ = rad + fold; vs.append(wr + ax * s + (a * math.cos(t) * 1.12 + b_ * math.sin(t) * 0.92) * rr_); uvs.append((i / NU * 4, v * 6))
    for j in range(NV):
        for i in range(NU): fs.append((j * NU + i, j * NU + (i + 1) % NU, (j + 1) * NU + (i + 1) % NU, (j + 1) * NU + i))
    ms = bpy.data.meshes.new('sleeve'); ms.from_pydata(vs, [], fs); ul = ms.uv_layers.new(name='UVMap')
    for pg in ms.polygons:
        for li, vi in zip(pg.loop_indices, pg.vertices): uu, vv = uvs[vi]; ul.data[li].uv = (uu if not (vi % NU == 0 and any(q % NU == NU - 1 for q in pg.vertices)) else 4.0, vv)
        pg.use_smooth = True
    so = bpy.data.objects.new(kind + '_sleeve', ms); sc.collection.objects.link(so); ms.materials.append(sleeve); sd = so.modifiers.new('s', 'SUBSURF'); sd.levels = sd.render_levels = 1
    hold = bpy.data.objects.new(kind + '_hold', None); sc.collection.objects.link(hold)
    for o in (arm, so, tgt, pole): m0 = o.matrix_world.copy(); o.parent = hold; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_world = m0
    bpy.context.view_layer.update(); hold.parent = rig; hold.scale = (flip, 1, 1)
WALL_Y = 0.21
prism('wall', [(-4, -3), (4, -3), (4, 4), (-4, 4)], WALL_Y, WALL_Y + 0.03, plaster(), 'XZ')
RIG = {'iphone': ((-0.066, 0.0, 0.0), (-7, 4.5, 9)), 'android': ((0.066, 0.006, -0.003), (-7, -5.5, -9))}
rigs = {k: bpy.data.objects.new(k, None) for k in RIG}
for k, r in rigs.items(): sc.collection.objects.link(r); phone(k, r)
hand('iphone', rigs['iphone'], -1, (0.034, 0.008, -0.019, -0.043), (0.0345, -0.0098, 0.0125), knit('#F2E7D5', '#C9B79C')); hand('android', rigs['android'], 1, (0.028, 0.003, -0.024, -0.046), (0.0350, -0.0100, 0.0040), knit('#7C94A6', '#4E6273'))
for k, (loc, rot) in RIG.items(): rigs[k].location = loc; rigs[k].rotation_euler = [math.radians(a) for a in rot]
bpy.context.view_layer.update(); json.dump({k: {'m': [list(r) for r in rigs[k].matrix_world], 'w': SCREEN[k][0], 'h': SCREEN[k][1], 'y': SCREEN[k][2], 'r': SCREEN[k][3]} for k in rigs}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'phones.json'), 'w'))
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.json')))['H']; sun, fill, bg = lights(S['sun'], sun=5.6, sky=0.45, fill=0); fill.location = (0.7, -1.4, 0.5); fill.data.energy = 7; fill.data.size = 1.4; fill.rotation_euler = (Vector((0, 0, 0)) - fill.location).to_track_quat('-Z', 'Y').to_euler(); cam = camera(S['lens']); cycles(SPP, W_, H_)
if MODE == 'shade': sun.hide_render = True
if MODE == 'sunonly': fill.hide_render = True; bg.inputs['Strength'].default_value = 0
if MODE == 'depth':
    r = sc.render; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.cycles.max_bounces = 0; m = bpy.data.materials.new('pos'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); g = nt.nodes.new('ShaderNodeNewGeometry'); e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(g.outputs['Position'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs['Surface'])
    bpy.context.view_layer.material_override = m; sun.hide_render = fill.hide_render = True; bg.inputs['Strength'].default_value = 0; r.image_settings.color_depth = '32'; r.image_settings.exr_codec = 'ZIP'; sc.cycles.pixel_filter_type = 'BOX'; sc.cycles.filter_width = 0.01
os.makedirs(OUT, exist_ok=True); import time
for f in FR: c = S['cam'][f]; cam.matrix_world = Matrix(c['m']); t = time.time(); sc.render.filepath = os.path.join(OUT, f'{f:04d}.exr'); bpy.ops.render.render(write_still=True); print('done H', MODE, f, round(time.time() - t, 1), flush=True)
