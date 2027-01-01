"""python3 waddle.py <camera> <out> <w> <h> <spp> [beauty|matte|front|vol|look]      the detective's desk at night, in metres"""
import sys, os, math, random, runpy; HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(HERE, '../sites/waddle/blender')
PICK = ('screen',); CAM, OUT, W, H, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); MODE = sys.argv[6] if len(sys.argv) > 6 else 'beauty'
# ---- the detective himself, from his own recipe
keep = sys.argv; sys.argv = ['penguin.py', '--']; sys.path.insert(0, SITE); G = runpy.run_path(os.path.join(SITE, 'penguin.py'), run_name='__main__'); PG = {k: G[k] for k in ('RIM',)}
import kit as WK, props as WP; import bpy, numpy as np
made = set(bpy.data.objects); fl = WK.build('flashlight', WP.flashlight()); mg, gl = WP.magnifier(); mag = WK.build('magnifier', mg); magg = WK.build('magnifierGlass', gl); magg.parent = mag; lk = WK.build('link', WP.link()); clip = WK.build('clip', WP.clip())
sys.argv = keep; sys.path.remove(SITE); del sys.modules['kit']; sys.path.insert(0, HERE)
from imac import *
sc = bpy.context.scene; vl = bpy.context.view_layer; L = sc.collection.objects.link; rng = random.Random(3)
def grp(o, n):
    if n not in vl.lightgroups: vl.lightgroups.add(name=n)
    o.lightgroup = n
O = bpy.data.objects
for n in ('coat', 'coatL', 'coatR'): O[n].hide_render = True; O[n].hide_viewport = True
def setm(name, col, rough, metal=0., **kw):
    m = bpy.data.materials.get(name)
    if not m: return
    m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*srgb(col), 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    for k, v in kw.items(): p.inputs[k.replace('_', ' ')].default_value = v
setm('lid', '#D9D6D1', .72); setm('lash', '#08080A', .45, Coat_Weight=.4); setm('bead', '#030304', .1, Coat_Weight=1.); setm('beak', '#0C0C0E', .45, Coat_Weight=.55, Coat_Roughness=.28); setm('foot', '#17171A', .6); setm('claw', '#242428', .3); setm('steel', '#3A3B41', .3, 1.); setm('silver', '#D8D9DE', .22, 1.); setm('anodised', '#141519', .36, .85); setm('rubber', '#0A0A0B', .7); setm('reflector', '#F2F2F2', .08, 1.); setm('grip', '#3A0E10', .22, 0., Coat_Weight=.7); setm('enamel', '#123', .3) if False else None
for n in ('glass', 'lens'):
    m = bpy.data.materials.get(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeBsdfTransparent'); b = nt.nodes.new('ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value = .02; f = nt.nodes.new('ShaderNodeFresnel'); f.inputs['IOR'].default_value = 1.45; mx = nt.nodes.new('ShaderNodeMixShader'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(f.outputs[0], mx.inputs[0]); nt.links.new(a.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface'])
m = bpy.data.materials['bulb']; m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (1, .78, .5, 1); p.inputs['Emission Strength'].default_value = 40
# the big eye, drawn by angle from straight ahead exactly as on the site
m = bpy.data.materials['eye']; m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; p = nt.nodes['Principled BSDF']; p.inputs['Coat Weight'].default_value = 1; p.inputs['Coat Roughness'].default_value = .035; lkn = nt.links.new
tc = N('ShaderNodeTexCoord'); nm = N('ShaderNodeVectorMath'); nm.operation = 'NORMALIZE'; lkn(tc.outputs['Object'], nm.inputs[0])
def ang(d): x = N('ShaderNodeVectorMath'); x.operation = 'DOT_PRODUCT'; lkn(nm.outputs[0], x.inputs[0]); x.inputs[1].default_value = Vector(d).normalized(); a = N('ShaderNodeMath'); a.operation = 'ARCCOSINE'; lkn(x.outputs['Value'], a.inputs[0]); return a.outputs[0]
def step(v, a, b, lo, hi): r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b; r.inputs['To Min'].default_value = lo; r.inputs['To Max'].default_value = hi; lkn(v, r.inputs['Value']); return r.outputs['Result']
def mix(f, a, b):
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; lkn(f, x.inputs['Factor'])
    for i, c in ((6, a), (7, b)):
        if isinstance(c, tuple): x.inputs[i].default_value = (*c, 1)
        else: lkn(c, x.inputs[i])
    return x.outputs[2]
GAZE = (.20, -.96, .10); off = ang(GAZE); c = mix(step(off, .72, .80, 0, 1), (.45, .45, .44), (.93, .925, .91)); c = mix(step(off, .715, .725, 1, 0), c, (.030, .029, .030)); c = mix(step(off, .555, .570, 1, 0), c, (.0015, .0015, .0015)); gd = ang((.26 + .07, -.86, .40)); c = mix(step(gd, .18, .19, 1, 0), c, (.80, .80, .80)); lkn(c, p.inputs['Base Color']); lkn(step(off, .71, .73, .07, .38), p.inputs['Roughness'])
O['lidTop'].rotation_euler = (math.radians(-33), math.radians(-7), 0); O['lidLow'].rotation_euler.x = math.radians(58); O['beadLow'].rotation_euler.x = math.radians(50)
# black coat, white face and belly, under real down
def skin(name, objs, n, length):
    for o in objs:
        a = o.data.color_attributes['Col'].data; k = np.empty(len(a) * 4, np.float32); a.foreach_get('color', k); k = k.reshape(-1, 4); gw = o.vertex_groups.new(name='W'); gb = o.vertex_groups.new(name='B'); gl_ = o.vertex_groups.new(name='LEN')
        w = np.clip((k[:, 0] - .5) / .03 + .5, 0, 1)
        for i in range(len(w)):
            if w[i] > .02: gw.add([i], float(w[i]), 'REPLACE')
            if w[i] < .98: gb.add([i], float(1 - w[i]), 'REPLACE')
            gl_.add([i], float(k[i, 1]), 'REPLACE')
        mats = o.data.materials; base = mats[0]; base = bpy.data.materials.new('coat_' + o.name); base.use_nodes = True; nt = base.node_tree; p = nt.nodes['Principled BSDF']; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(v.outputs[0], s.inputs[0]); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .485; r.inputs['From Max'].default_value = .515; nt.links.new(s.outputs[0], r.inputs['Value']); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (.020, .020, .027, 1); x.inputs[7].default_value = (.80, .80, .82, 1); nt.links.new(r.outputs['Result'], x.inputs['Factor']); nt.links.new(x.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .9; mats[0] = base
        HW = principled('hairW', (.86, .86, .88), .75); HB = principled('hairB', (.032, .032, .042), .42); mats.append(HW); mats.append(HB)
        share = len(w) and float(w.mean())
        for tag, grpn, slot, cnt in (('w', 'W', 2, max(.06, share)), ('b', 'B', 3, max(.06, 1 - share))):
            md = o.modifiers.new('fur' + tag, 'PARTICLE_SYSTEM'); ps = o.particle_systems[-1]; st = ps.settings; st.type = 'HAIR'; st.use_advanced_hair = False; st.count = int(n * cnt * .10); st.hair_length = length; st.hair_step = 3; st.render_step = 3; st.display_step = 2; st.child_type = 'INTERPOLATED'; st.rendered_child_count = 12; st.child_percent = 1; st.child_length = 1; st.roughness_1 = .022; st.roughness_1_size = .2; st.roughness_2 = .030; st.clump_factor = .35; st.material = slot; st.root_radius = .22; st.tip_radius = 0.06; st.radius_scale = .01; st.hair_length = length; ps.vertex_group_density = grpn; ps.vertex_group_length = 'LEN'; ps.seed = 5
skin('body', [O['body']], 560000, .040); skin('wings', [O['wingL_'], O['wingR_']], 90000, .026)
PB = bpy.data.objects.new('peng', None); L(PB); rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; rig.parent = PB; S = .112; PB.scale = (S,) * 3
rp = rig.pose.bones; 
for b in rp: b.rotation_mode = 'XYZ'
rp['head'].rotation_euler = (math.radians(2), math.radians(-7), math.radians(2)); vl.update()
# chain from the monocle to his coat
a = Vector(G['RIM']) + Vector((.34, .02, -.28)); b = Vector((.66, -.44, .74)); n = 27; pts = [a.lerp(b, t) + Vector((.05 * math.sin(t * math.pi), -.06 * math.sin(t * math.pi), -.24 * math.sin(t * math.pi) ** .9)) for t in np.linspace(0, 1, n)]
for i in range(n - 1): q = bpy.data.objects.new('chain', lk.data); L(q); q.parent = PB; d = pts[i + 1] - pts[i]; q.matrix_local = Matrix.Translation((pts[i] + pts[i + 1]) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(90 * (i % 2)), 4, 'Z') @ Matrix.Diagonal((1, 1, max(.8, d.length / .030), 1))
lk.hide_render = True; clip.parent = PB; clip.location = pts[-1]
# ---- the room
WALL = plaster('#3A4150'); prism('wall', [(-5, -3), (5, -3), (5, 4), (-5, 4)], 0.44, 0.47, WALL, 'XZ')
wd = walnut(); 
for nd in wd.node_tree.nodes:
    if nd.type == 'VALTORGB':
        for e, cc in zip(nd.color_ramp.elements, ('#24140D', '#3A2115', '#4A2B1A')): e.color = (*srgb(cc), 1)
wp = wd.node_tree.nodes['Principled BSDF']; wp.inputs['Roughness'].default_value = .32; wp.inputs['Coat Weight'].default_value = .45; wp.inputs['Coat Roughness'].default_value = .16
dk = prism('desk', [(-2.4, -0.60), (2.4, -0.60), (2.4, 0.44), (-2.4, 0.44)], -0.050, 0.0, wd); bevel(dk, 0.006, 5)
IX = .130; ROOT, D, SZ = imac((IX, 0.085, 0), tilt=-3.0, back='#C9CCD1', front='#D9DBDF', stand='#C4C7CC'); keyboard((IX - .045, -0.245, 0.0), 0, base='#C9CCD1'); mouse((IX + .155, -0.243, 0.0), -4, base='#C9CCD1')
PB.location = (-.268, -.110, 0.0); PB.rotation_euler = (0, 0, math.radians(14))
TGT = Vector((-.262, -.110, .150)); FP = Vector((-.110, -.470, .0208)); fl.scale = (.150,) * 3; fl.location = FP; d = TGT - FP; d.z = 0.012; fl.rotation_euler = d.to_track_quat('-Y', 'Z').to_euler()
mag.scale = (.105,) * 3; mag.location = (.335, -.330, .0036); mag.rotation_euler = (math.radians(-90), 0, math.radians(52))
# ---- light: the moon through blinds, the flashlight, and whatever is on the screen
def spot(n, loc, tgt, e, col, size, blend, rad): l = bpy.data.lights.new(n, 'SPOT'); l.energy = e; l.color = srgb(col); l.spot_size = math.radians(size); l.spot_blend = blend; l.shadow_soft_size = rad; o = bpy.data.objects.new(n, l); L(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); grp(o, n); return o
spot('torch', FP + d.normalized() * .070 + Vector((0, 0, .085)), TGT + Vector((.01, 0, .01)), 4.6, '#FFDCAE', 52, .5, .006)
s = bpy.data.lights.new('moon', 'SUN'); s.energy = 5.5; s.angle = math.radians(.55); s.color = srgb('#8FB2FF'); so = bpy.data.objects.new('moon', s); L(so); md = Vector((.62, .66, -.36)).normalized(); so.rotation_euler = md.to_track_quat('-Z', 'Y').to_euler(); grp(so, 'moon')
SL = principled('slat', '#000000', 1); ctr = Vector((0.0, .10, .18)) - md * 2.2; right = md.cross(Vector((0, 0, 1))).normalized(); upv = right.cross(md).normalized()
def quad(x0, x1, z0, z1): me = bpy.data.meshes.new('slat'); me.from_pydata([ctr + right * x + upv * z for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], [], [(0, 1, 2, 3)]); me.materials.append(SL); o = bpy.data.objects.new('slat', me); L(o); o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = False; return o
p_ = .074; z0 = -.50; nS = 15
for i in range(nS): quad(-.62, .62, z0 + i * p_, z0 + i * p_ + p_ * .60)
quad(-4, -.62, -4, 4); quad(.62, 4, -4, 4); quad(-.62, .62, -4, z0); quad(-.62, .62, z0 + nS * p_ - p_ * .4, 4); quad(-.020, .020, -4, 4)
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*srgb('#3B5590'), 1); bg.inputs['Strength'].default_value = 0.09; vl.lightgroups.add(name='env'); sc.world.lightgroup = 'env'
def area(n, loc, tgt, w, h, e, col): l = bpy.data.lights.new(n, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, h; l.energy = e; l.color = srgb(col); o = bpy.data.objects.new(n, l); L(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); grp(o, n); o.visible_camera = False; return o
rimo = area('rim', (-.70, .34, .46), (-.27, -.1, .15), .16, .7, 26.0, '#8FB0FF')
rcv = bpy.data.collections.new('rimrc')
for o in PB.children_recursive:
    if o.type == 'MESH': rcv.objects.link(o)
rimo.light_linking.receiver_collection = rcv
def look(eye, tgt, roll=0): e, t = Vector(eye), Vector(tgt); return Matrix.Translation(e) @ (t - e).to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Z')
CAMS = {'W': ((0.0, -1.50, 0.285), (0.0, 0.06, 0.192), 57, 5.6, 1.44), 'A': ((-0.62, -0.66, 0.20), (-0.02, 0.06, 0.160), 40, 2.8, 0.66), 'B': ((0.52, -0.98, 0.205), (-0.045, 0.02, 0.172), 37.6, 2.6, 1.15)}
e, t, lens, fst, foc = CAMS[CAM]; cam = camera(lens, fst); cam.matrix_world = look(e, t); cam.data.dof.focus_distance = foc
cycles(SPP, W, H, 0.015); cy = sc.cycles; cy.max_bounces = 8; cy.transmission_bounces = 6; cy.glossy_bounces = 4; cy.diffuse_bounces = 3; cy.transparent_max_bounces = 16; cy.caustics_refractive = cy.caustics_reflective = False; cy.blur_glossy = 0.6; cy.sample_clamp_indirect = 3.0; cy.use_denoising = False
if os.environ.get('CROP'): x0_, x1_, y0_, y1_ = map(float, os.environ['CROP'].split(',')); sc.render.use_border = True; sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = x0_, x1_, y0_, y1_
if MODE == 'beauty':
    zones(D, SZ, 4, 3); vl.cycles.denoising_store_passes = True
    sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.exr_codec = 'DWAA'
elif MODE == 'look':
    for z in zones(D, SZ, 4, 3): z.data.materials[0].node_tree.nodes['Emission'].inputs[0].default_value = (.50, .30, .75, 1); z.data.materials[0].node_tree.nodes['Emission'].inputs[1].default_value = .8
    cy.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
elif MODE in ('matte', 'front'):
    if MODE == 'front': PICK = [o.name.split('.')[0] for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] not in ('desk', 'wall')]
    def em(v): m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeEmission'); a.inputs['Strength'].default_value = v; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0], o.inputs['Surface']); return m
    on, offm = em(1), em(0)
    for ob in bpy.data.objects:
        if ob.type == 'MESH':
            for i in range(len(ob.data.materials)): ob.data.materials[i] = on if ob.name.split('.')[0] in PICK else offm
        if ob.type == 'LIGHT': ob.hide_render = True
    bg.inputs['Strength'].default_value = 0; cy.max_bounces = 0
elif MODE == 'vol':                          # only what the lights do to the air
    def dark(v=0): m = bpy.data.materials.new('dk'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeBsdfDiffuse'); a.inputs[0].default_value = (0, 0, 0, 1); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0], o.inputs['Surface']); return m
    dm = dark()
    for ob in bpy.data.objects:
        if ob.type == 'MESH':
            for md in [m for m in ob.modifiers if m.type == 'PARTICLE_SYSTEM']: ob.modifiers.remove(md)
            for i in range(len(ob.data.materials)): ob.data.materials[i] = dm
        if ob.type == 'LIGHT' and ob.name == 'rim': ob.hide_render = True
    bpy.data.objects['flashlight'].hide_render = True
    bpy.data.objects['torch'].location = FP + d.normalized() * .070 + Vector((0, 0, .004)); bpy.data.objects['torch'].rotation_euler = (TGT - FP).to_track_quat('-Z', 'Y').to_euler(); bpy.data.lights['torch'].spot_size = math.radians(34)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.55, .5)); q = bpy.context.object; q.scale = (3, 1.95, 1.2); m = bpy.data.materials.new('air'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeVolumeScatter'); a.inputs['Density'].default_value = .5; a.inputs['Anisotropy'].default_value = .35; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0], o.inputs['Volume']); q.data.materials.append(m)
    bg.inputs['Strength'].default_value = 0; cy.max_bounces = 1; cy.volume_bounces = 0; cam.data.dof.use_dof = False
    sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth = '16'
import json, time
vl.update(); sobj = bpy.data.objects['screen']; c4 = [sobj.matrix_world @ Vector((x * SW / 2, -0.00135, z * SH / 2)) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
from bpy_extras.object_utils import world_to_camera_view as w2c
sc.render.resolution_x, sc.render.resolution_y = W, H; q = [w2c(sc, cam, c) for c in c4]; json.dump(dict(w=W, h=H, quad=[[v.x * W, (1 - v.y) * H] for v in q], depth=[v.z for v in q], focus=foc, lens=lens, fstop=fst), open(os.path.splitext(OUT)[0] + '.json', 'w'))
t0 = time.time(); sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('rendered', CAM, MODE, round(time.time() - t0, 1), 's')
