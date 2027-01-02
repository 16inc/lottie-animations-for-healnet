"""python3 cover_misty.py <out.exr> <w> <h> <spp>      three cans in the air, in centimetres, on a clear background"""
import sys, os, math, random; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); SITE = os.path.join(HERE, '../sites/misty/blender'); sys.path.insert(1, SITE)
from imac import *; import numpy as np; from mathutils import noise
OUT, W, H, SPP = sys.argv[1], *map(int, sys.argv[2:5]); sc = reset(); vl = bpy.context.view_layer; L = sc.collection.objects.link
import build as B, props as PR, ingredients as IN
rng = random.Random(11)
# can: middle x, depth, middle z, lean in the picture, tip toward us, spin on its own axis, size     (the picture is 24 x 18, middle 0,0)
CANS = {'lush': (-6.75, 2.2, -4.35, -15, 7, 10, .95), 'candy-floss': (0.1, -2.4, -3.95, 7, 9, -4, 1.04), 'blueberry': (7.0, 2.0, -4.15, 18, 8, -12, .95)}
if os.environ.get('CANS'): CANS = eval(os.environ['CANS'])
for f, (x, y, z, lean, tip, spin, s) in CANS.items():
    root, parts = B.build_can(f); parts[-1].visible_shadow = False; M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(lean), 4, 'Y') @ Matrix.Rotation(math.radians(tip), 4, 'X') @ Matrix.Rotation(math.radians(spin), 4, 'Z') @ Matrix.Diagonal((s, s, s, 1)) @ Matrix.Translation((0, 0, -5.8)); root.matrix_world = M
    for p in parts:
        if p.name.startswith('body'):
            for m in p.data.materials:
                q = m.node_tree.nodes.get('Principled BSDF')
                if q and m.name != 'aluminium':
                    q.inputs['Coat Weight'].default_value = .5; q.inputs['Coat Roughness'].default_value = .05; lk = [l for l in m.node_tree.links if l.to_socket == q.inputs['Base Color']][0]; h = m.node_tree.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = 1.22 if f == 'candy-floss' else 1.06; h.inputs['Value'].default_value = 1.10 if f == 'candy-floss' else 1.0; src = lk.from_socket; m.node_tree.links.new(src, h.inputs['Color']); m.node_tree.links.new(h.outputs[0], q.inputs['Base Color'])
ICE = bpy.data.materials.new('ice'); ICE.use_nodes = True; p = ICE.node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value = 1; p.inputs['IOR'].default_value = 1.31; p.inputs['Base Color'].default_value = (.95, .985, 1, 1); nt = ICE.node_tree; n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = .5; n1.inputs['Detail'].default_value = 3; mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .5; mr.inputs['From Max'].default_value = .8; mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = .16; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); nt.links.new(n1.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], p.inputs['Roughness'])
WAT = B.water()
def cube(i, s):
    bm = PR.cube_sphere(18); sd = Vector((i * 3.1, i * 1.7, 0)); ry = rng.uniform(.9, 1.12)
    for v in bm.verts:
        c = v.co; r = (abs(c.x) ** 6.5 + abs(c.y) ** 6.5 + abs(c.z) ** 6.5) ** (1 / 6.5); d = c / r; d = d * (1 + .05 * noise.noise(d * 1.3 + sd) + .016 * noise.noise(d * 4 + sd)); v.co = Vector((d.x * s, d.y * s * ry, d.z * s * .93))
    o = PR.finish(bm, f'ice{i}', ICE); return o
ICES = [(-3.55, -4.0, 1.0, .82), (3.95, -4.5, .55, .95), (-40, -1, -30, .80), (10.9, -3, .9, .62), (-4.15, -6, -5.6, 1.0), (4.6, -6.5, -5.9, .78), (-11.0, -5, -6.2, .9), (11.1, -5, -5.6, 1.0), (3.15, 2, 2.6, .5), (-2.9, 3, 2.9, .46)]
for i, (x, y, z, s) in enumerate(ICES): o = cube(i, s); o.location = (x, y, z); o.rotation_euler = [rng.uniform(0, 6) for _ in range(3)]
def ball(r, k):
    bm = PR.cube_sphere(12)
    for v in bm.verts: d = v.co.normalized(); v.co = d * r * (1 + .10 * noise.noise(d * 1.1 + Vector((k * 1.7, 0, 0))))
    o = PR.finish(bm, 'drop', WAT); o.visible_shadow = False; return o
for k in range(64):
    a = rng.uniform(0, 6.283); q = rng.uniform(3.0, 12.5); x, z = q * math.cos(a), -2.2 + .62 * q * math.sin(a); r = rng.choice([.07, .09, .11, .14, .18, .24]); o = ball(r, k); o.location = (x, rng.uniform(-7, 3), z); o.scale = (1, 1, rng.uniform(1, 1.35)); o.rotation_euler = (0, rng.uniform(-.6, .6), 0)
berry = PR.berry(); BR = [(8.9, -4.6, 2.35, .62), (3.9, -5.2, -2.3, .60), (10.6, -3.5, -2.7, .74), (9.9, 1, 4.6, .44)]
for k, (x, y, z, s) in enumerate(BR): o = berry if k == 0 else bpy.data.objects.new(f'berry{k}', berry.data); (k and L(o)); o.location = (x, y, z); o.scale = (s,) * 3; o.rotation_euler = (math.radians(-50 + 37 * k), math.radians(20 * k - 20), math.radians(70 * k))
w0 = IN.wedge(); w0 = w0[0] if isinstance(w0, (tuple, list)) else w0; print('wedge', w0.name, tuple(round(v, 2) for v in w0.dimensions), [c.name for c in w0.children_recursive][:3])
w0.location = (-8.95, -3.5, 1.7); WS = 2.35 / max(w0.dimensions); w0.scale = (WS,) * 3; w0.rotation_euler = eval(os.environ.get('WROT', '(1.35, .5, .25)'))
# ---- light: sun from high left, two long soft boxes for the metal, sky above and candy floss below
def area(loc, tgt, w, h, e, col): l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, h; l.energy = e; l.color = srgb(col); o = bpy.data.objects.new('a', l); L(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
s = bpy.data.lights.new('sun', 'SUN'); s.energy = 2.9; s.angle = math.radians(2.2); s.color = srgb('#FFF1DE'); so = bpy.data.objects.new('sun', s); L(so); so.rotation_euler = Vector((.50, .62, -.62)).to_track_quat('-Z', 'Y').to_euler()
area((3, -46, 20), (0, 0, -4), 26, 12, 5200, '#FFFFFF'); area((-27, -17, 12), (0, 0, -2), 7, 34, 5200, '#FFFFFF'); area((27, -10, 8), (0, 0, -2), 8, 34, 4600, '#FFD6EA'); area((0, 16, 26), (0, 0, 0), 34, 14, 5200, '#FFFFFF'); area((-16, 20, 2), (0, 0, -2), 8, 26, 4200, '#FFC2DE'); area((18, 20, 2), (0, 0, -2), 8, 26, 4200, '#BFE2FF')
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; nt = sc.world.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1; rp = nt.nodes.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (*srgb('#FF9CC8'), 1); e[1].position = 1; e[1].color = (*srgb('#3F9BF2'), 1)
for ps, c in ((.40, '#FFC4DF'), (.50, '#FFFFFF'), (.62, '#9DD0FF')): k = e.new(ps); k.color = (*srgb(c), 1)
nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], rp.inputs['Fac']); nt.links.new(rp.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = .62
cam = camera(86.25, 0); cam.location = (0, -57.5, 0); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 500        # 24 wide at y = 0
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 52.5; cam.data.dof.aperture_fstop = .09
cycles(SPP, W, H, .012); sc.render.film_transparent = True; cy = sc.cycles; cy.max_bounces = 14; cy.transmission_bounces = 12; cy.glossy_bounces = 5; cy.transparent_max_bounces = 16; cy.caustics_refractive = cy.caustics_reflective = False; cy.blur_glossy = .5; cy.sample_clamp_indirect = 6; sc.render.image_settings.color_mode = 'RGBA'
import time; t0 = time.time(); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('rendered', round(time.time() - t0, 1), 's')
