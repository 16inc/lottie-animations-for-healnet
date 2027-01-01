"""python3 misty.py <camera> <out.exr> <w> <h> <spp> [beauty|matte|look]      the misty desk, in metres"""
import sys, os, math, random; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); SITE = os.path.join(HERE, '../sites/misty/blender'); sys.path.insert(1, SITE)
from imac import *; import numpy as np
PICK = ('screen',); CAM, OUT, W, H, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); MODE = sys.argv[6] if len(sys.argv) > 6 else 'beauty'
sc = reset(); vl = bpy.context.view_layer
import build as B, props as PR, ingredients as IN
L = sc.collection.objects.link
def grp(o, n):
    if n not in vl.lightgroups: vl.lightgroups.add(name=n)
    o.lightgroup = n
# ---- desk: pale frosted acrylic with a soft front edge
DESK = principled('desk', '#F7A8C9', 0.16, **{'Coat Weight': 0.5, 'Coat Roughness': 0.04, 'Specular IOR Level': 0.5}); nt = DESK.node_tree; N = nt.nodes.new; tc = N('ShaderNodeTexCoord'); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 5; no.inputs['Detail'].default_value = 4; nt.links.new(tc.outputs['Object'], no.inputs['Vector']); mr = N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.10; mr.inputs['To Max'].default_value = 0.24; nt.links.new(no.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], DESK.node_tree.nodes['Principled BSDF'].inputs['Roughness'])
dk = prism('desk', [(-1.5, -0.50), (1.5, -0.50), (1.5, 0.34), (-1.5, 0.34)], -0.050, 0.0, DESK); bevel(dk, 0.016, 10)
# ---- the fogged window behind it all
def backdrop(img, y, x0, x1, z0, z1, k=1.0):
    m = bpy.data.materials.new('win'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); t.extension = 'EXTEND'; e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = k; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs['Surface'])
    me = bpy.data.meshes.new('win'); me.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', c) for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]; me.materials.append(m); ob = bpy.data.objects.new('win', me); L(ob); ob.visible_shadow = False; ob.visible_camera = False; grp(ob, 'win'); return ob
BG = os.path.join(HERE, '../r/fog_bg.png')
backdrop(BG, 0.60, -1.3, 1.3, -0.55, 1.40, 0.62)
# ---- the machine
ROOT, D, SZ = imac((-0.085, 0.085, 0), tilt=-3.0, yaw=0.0, front='#A4CBEE', stand='#8DBBE2'); keyboard((-0.135, -0.245, 0.0), 0); mouse((0.075, -0.243, 0.0), -4)
# ---- three cans (their own recipe is in centimetres)
CANS = {'candy-floss': ((0.262, -0.335), -6, 0), 'lush': ((0.338, -0.232), 12, 0), 'blueberry': ((0.200, -0.212), -8, 0)}; cans = []
for f, ((x, y), yaw, _) in CANS.items():
    root, parts = B.build_can(f); root.scale = (.01,) * 3; root.location = (x, y, 0.0002); root.rotation_euler = (0, 0, math.radians(yaw)); cans.append((root, parts))
# ---- ice, dropped round the cans and left where it settles
ICE = bpy.data.materials.new('ice'); ICE.use_nodes = True; p = ICE.node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value = 1; p.inputs['IOR'].default_value = 1.31; p.inputs['Base Color'].default_value = (0.93, 0.975, 1, 1); nt = ICE.node_tree; n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 38; n1.inputs['Detail'].default_value = 3; mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .45; mr.inputs['From Max'].default_value = .75; mr.inputs['To Min'].default_value = 0.01; mr.inputs['To Max'].default_value = 0.22; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); nt.links.new(n1.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], p.inputs['Roughness'])
rng = random.Random(4)
def cube(i):
    s = rng.uniform(.0120, .0158); bm = PR.cube_sphere(14); sd = mathutils_noise_seed = Vector((i * 3.1, i * 1.7, 0))
    from mathutils import noise
    for v in bm.verts:
        c = v.co; pw = 6.5; r = (abs(c.x) ** pw + abs(c.y) ** pw + abs(c.z) ** pw) ** (1 / pw); d = c / r; d = d * (1 + 0.055 * noise.noise(d * 1.3 + sd) + 0.018 * noise.noise(d * 4 + sd)); v.co = Vector((d.x * s, d.y * s * rng_s[i % 7], d.z * s * 0.92))
    return PR.finish(bm, f'ice{i}', ICE)
rng_s = [rng.uniform(.9, 1.15) for _ in range(7)]; ices = []
spots = [(0.262 + a, -0.262 + b) for a, b in ((.045, -.122), (.080, -.098), (.022, -.028), (.126, -.110), (.072, -.135), (.066, -.080), (.098, -.062), (.112, .000), (.030, -.010), (.112, -.036), (-.008, .012), (.016, .030), (-.020, -.014), (.100, -.120), (.050, -.050), (.056, -.100), (.085, -.060), (.030, -.060), (.120, -.085))]
for i, (x, y) in enumerate(spots):
    o = cube(i); o.location = (x, y, 0.03 + 0.032 * (i % 4)); o.rotation_euler = [rng.uniform(0, 6) for _ in range(3)]; ices.append(o)
fruit = []
def add(ob, loc, s, rot): ob.location = loc; ob.scale = (s,) * 3; ob.rotation_euler = [math.radians(a) for a in rot]; fruit.append(ob); return ob
import cv2
if not os.path.exists(os.path.join(B.OUT, 'melon.png')):
    im = PR.melon_texture(None); cv2.imwrite(os.path.join(B.OUT, 'melon.png'), (np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8))
berry = PR.berry(); add(berry, (0.148, -0.300, 0.0078), 0.0080, (-35, 20, 10)); pos = [(0.130, -0.286, .0074, .0076), (0.136, -0.314, .0079, .0081), (0.152, -0.338, .0072, .0074), (0.345, -0.385, .0076, .0078)]
for k, (x, y, z, s) in enumerate(pos): o = bpy.data.objects.new(f'berry{k}', berry.data); L(o); add(o, (x, y, z), s, (-50 + 30 * k, 15 * k, 70 * k))
# settle the ice
bpy.ops.rigidbody.world_add(); sc.rigidbody_world.collection = bpy.data.collections.new('rb'); rc = sc.rigidbody_world.collection
def rb(o, kind, shape): rc.objects.link(o); o.rigid_body.type = kind; o.rigid_body.collision_shape = shape; o.rigid_body.use_margin = True; o.rigid_body.collision_margin = 0.0002; o.rigid_body.friction = .35; o.rigid_body.restitution = .05
rb(dk, 'PASSIVE', 'BOX')
for r_, parts in cans:
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0333, depth=0.116, location=(r_.location.x, r_.location.y, 0.058)); c = bpy.context.object; c.hide_render = True; rb(c, 'PASSIVE', 'CONVEX_HULL')
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.085, 0.10, 0.2)); c = bpy.context.object; c.scale = (0.55, 0.05, 0.4); c.hide_render = True; rb(c, 'PASSIVE', 'BOX')
for o in ices: rb(o, 'ACTIVE', 'CONVEX_HULL'); o.rigid_body.mass = 0.02; o.rigid_body.linear_damping = .25; o.rigid_body.angular_damping = .4
sc.rigidbody_world.substeps_per_frame = 20; sc.rigidbody_world.solver_iterations = 40; sc.frame_end = 160; sc.rigidbody_world.point_cache.frame_end = 160
for f in range(1, 140): sc.frame_set(f)
dg = bpy.context.evaluated_depsgraph_get(); M = {o: o.evaluated_get(dg).matrix_world.copy() for o in ices}; bpy.ops.rigidbody.world_remove()
for o, m in M.items(): o.matrix_world = m
# ---- water on the desk
WAT = bpy.data.materials.new('wat'); WAT.use_nodes = True; p = WAT.node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value = 1; p.inputs['IOR'].default_value = 1.33; p.inputs['Roughness'].default_value = 0.0
from mathutils import noise
def drop(x, y, r, k):
    bm = PR.cube_sphere(10 if r < .004 else 20)
    for v in bm.verts:
        d = v.co.normalized(); w = 1 + .22 * noise.noise(Vector((d.x * 1.2 + k, d.y * 1.2, 0))); v.co = Vector((d.x * r * w, d.y * r * w, max(d.z, -0.02) ** 1.0 * r * .30 if d.z > 0 else 0))
    o = PR.finish(bm, 'drop', WAT); o.location = (x, y, 0.0001); return o
for k in range(74):
    a = rng.uniform(0, 6.28); q = abs(rng.gauss(0, .075)) + .035; x, y = 0.262 + q * math.cos(a) * 1.15, -0.275 + q * math.sin(a)
    if y < -0.475 or x < 0.11 or any(math.hypot(x - r_.location.x, y - r_.location.y) < .036 for r_, _ in cans): continue
    drop(x, y, rng.choice([.0012, .0016, .002, .0026, .0035, .005]), k)
# ---- light: sun through the window on the left, one big soft box for the cans, the site's own picture
def area(n, loc, tgt, w, h, e, col):
    l = bpy.data.lights.new(n, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, h; l.energy = e; l.color = srgb(col); o = bpy.data.objects.new(n, l); L(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); grp(o, n); o.visible_camera = False; return o
s = bpy.data.lights.new('sun', 'SUN'); s.energy = 5.2; s.angle = math.radians(1.1); s.color = srgb('#FFF0DC'); so = bpy.data.objects.new('sun', s); L(so); so.rotation_euler = Vector((0.62, 0.46, -0.50)).to_track_quat('-Z', 'Y').to_euler(); grp(so, 'sun')
area('key', (-0.95, -0.75, 0.75), (0.2, 0, 0.08), 0.5, 1.0, 5, '#F3F8FF'); area('fill', (1.15, -0.55, 0.45), (0.2, 0, 0.1), 0.35, 1.0, 3, '#FFE3EE')
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*srgb('#CFE2FA'), 1); bg.inputs['Strength'].default_value = 0.30; vl.lightgroups.add(name='env'); sc.world.lightgroup = 'env'
# the window's bars, as shadows only
BAR = principled('bar', '#FFFFFF', .5)
for (x, y, z, w, h, d) in ((-0.95, -0.12, 0.80, .02, .030, 1.6), (-0.95, 0.10, 0.80, .02, 0.9, .03), (-0.95, -0.34, 0.80, .02, .9, .03)): pass
# ---- cameras
def look(eye, tgt, roll=0):
    e, t = Vector(eye), Vector(tgt); return Matrix.Translation(e) @ (t - e).to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Z')
CAMS = {'W': ((0.02, -1.50, 0.300), (0.02, 0.06, 0.188), 58, 7.1, 1.45), 'A': ((0.66, -0.96, 0.235), (0.085, 0.02, 0.172), 36.8, 6.4, 1.12), 'B': ((-0.58, -0.60, 0.145), (0.10, 0.03, 0.150), 40, 4.0, 0.70)}
e, t, lens, fst, foc = CAMS[CAM]; cam = camera(lens, fst); cam.matrix_world = look(e, t); cam.data.dof.focus_distance = foc
cycles(SPP, W, H, 0.015); sc.render.film_transparent = True; cy = sc.cycles; cy.max_bounces = 14; cy.transmission_bounces = 12; cy.glossy_bounces = 5; cy.diffuse_bounces = 3; cy.caustics_refractive = True; cy.caustics_reflective = False; cy.blur_glossy = 0.6; cy.sample_clamp_indirect = 4.0; cy.sample_clamp_direct = 0; cy.use_denoising = False; sc.render.threads_mode = 'AUTO'
if MODE in ('beauty',):
    zones(D, SZ, 4, 3); vl.cycles.denoising_store_passes = True
    sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.exr_codec = 'DWAA'
elif MODE == 'look': cy.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
elif MODE in ('matte', 'front'):
    if MODE == 'front': PICK = [o.name.split('.')[0] for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] not in ('desk', 'win', 'drop')]
    m0 = principled('k', '#000000', 1); em = bpy.data.materials.new('m1'); em.use_nodes = True; nt = em.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0], o.inputs['Surface'])
    hold = bpy.data.materials.new('m0'); hold.use_nodes = True; nt = hold.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeEmission'); a.inputs['Strength'].default_value = 0; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0], o.inputs['Surface'])
    for ob in bpy.data.objects:
        if ob.type == 'MESH':
            for i in range(len(ob.data.materials)): ob.data.materials[i] = em if ob.name.split('.')[0] in PICK else hold
        if ob.type == 'LIGHT': ob.hide_render = True
    bg.inputs['Strength'].default_value = 0; cy.max_bounces = 0; cy.use_denoising = False
import json
bpy.context.view_layer.update(); sobj = bpy.data.objects['screen']; c4 = [sobj.matrix_world @ Vector((x * SW / 2, -0.00135, z * SH / 2)) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
from bpy_extras.object_utils import world_to_camera_view as w2c
sc.render.resolution_x, sc.render.resolution_y = W, H; q = [w2c(sc, cam, c) for c in c4]; json.dump(dict(w=W, h=H, quad=[[v.x * W, (1 - v.y) * H] for v in q], depth=[v.z for v in q], focus=foc, lens=lens, fstop=fst), open(os.path.splitext(OUT)[0] + '.json', 'w'))
import time; t0 = time.time(); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('rendered', CAM, MODE, round(time.time() - t0, 1), 's')
