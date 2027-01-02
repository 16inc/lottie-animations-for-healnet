"""python3 cover_waddle.py <out.exr> <w> <h> <spp> [beauty|vol]      the detective up close, his flashlight on the big letters. Metres, penguin 1 unit = .112 m"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); args = sys.argv[1:]; src = open(os.path.join(HERE, 'waddle.py')).read().split('# ---- the room')[0]
mark = "sys.argv = keep; sys.path.remove(SITE)"; assert mark in src; src = src.replace(mark, "import letters as LZ, json as _js; LT = [LZ.make(k, l) for k, l in enumerate(_js.load(open(os.path.join(SITE, 'logo.json'))))]; " + mark, 1)
OUT_, W_, H_, SPP_ = args[0], *args[1:4]; MODE_ = args[4] if len(args) > 4 else 'beauty'; sys.argv = ['waddle.py', 'W', OUT_, W_, H_, SPP_, MODE_]; exec(compile(src, 'waddle.py', 'exec')); env = lambda k, d: eval(os.environ[k]) if k in os.environ else d
# ---- the six letters from the site, standing behind him
print([(o.name, [round(v, 2) for v in o.location], [round(v, 2) for v in o.dimensions]) for o in LT])
LP = LT; LT = [c for o in LP for c in ([o] + list(o.children_recursive)) if c.type == 'MESH']; LM = principled('letterM', '#F4EFE6', .34, **{'Coat Weight': .55, 'Coat Roughness': .10, 'Subsurface Weight': .0}); LR = bpy.data.objects.new('letters', None); L(LR)
for o in LT: o.data.materials.clear(); o.data.materials.append(LM); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
for o in LP: o.parent = LR
LS = env('LS', .0815); LR.scale = (LS,) * 3; LR.location = env('LL', (.208, .215, .004)); LR.rotation_euler = (0, 0, math.radians(env('LR', -7)))
PB.location = env('PL', (-.088, -.060, 0)); PB.rotation_euler = (0, 0, math.radians(env('PR', 10))); rp['head'].rotation_euler = tuple(math.radians(a) for a in env('HEAD', (-3, -8, 6)))
WALL = plaster('#39414F'); prism('wall', [(-5, -3), (5, -3), (5, 4), (-5, 4)], .50, .53, WALL, 'XZ'); wd = walnut()
for nd in wd.node_tree.nodes:
    if nd.type == 'VALTORGB':
        for e, cc in zip(nd.color_ramp.elements, ('#24140D', '#3A2115', '#4A2B1A')): e.color = (*srgb(cc), 1)
wp = wd.node_tree.nodes['Principled BSDF']; wp.inputs['Roughness'].default_value = .30; wp.inputs['Coat Weight'].default_value = .45; wp.inputs['Coat Roughness'].default_value = .14; dk = prism('desk', [(-2.4, -.9), (2.4, -.9), (2.4, .50), (-2.4, .50)], -.05, 0, wd)
# ---- flashlight: lying in front of him, thrown up across the letters
FP = Vector(env('FP', (.050, -.300, .034))); FT = Vector(env('FT', (.205, .200, .235))); fl.scale = (env('FS', .135),) * 3; fl.location = FP; d = (FT - FP).normalized(); fl.rotation_euler = d.to_track_quat('-Y', 'Z').to_euler(); mag.hide_render = True; magg.hide_render = True
def spot(n, loc, tgt, e, col, size, blend, rad): l = bpy.data.lights.new(n, 'SPOT'); l.energy = e; l.color = srgb(col); l.spot_size = math.radians(size); l.spot_blend = blend; l.shadow_soft_size = rad; o = bpy.data.objects.new(n, l); L(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
torch = spot('torch', FP + d * (.44 * fl.scale[0] + .012), FT, env('TE', 9.5), '#FFBE78', env('TA', 60), .55, .005)
face = spot('face', env('FL', (.100, -.52, .035)), (-.060, -.10, .185), env('FE', 9.5), '#FFC98E', 30, .9, .012)
s = bpy.data.lights.new('moon', 'SUN'); s.energy = env('ME', 3.4); s.angle = math.radians(.55); s.color = srgb('#86AAFF'); so = bpy.data.objects.new('moon', s); L(so); md = Vector((.60, .66, -.40)).normalized(); so.rotation_euler = md.to_track_quat('-Z', 'Y').to_euler()
SL = principled('slat', '#000000', 1); ctr = Vector((0.0, .05, .18)) - md * 2.2; right = md.cross(Vector((0, 0, 1))).normalized(); upv = right.cross(md).normalized()
def quad(x0, x1, z0, z1): me = bpy.data.meshes.new('slat'); me.from_pydata([ctr + right * x + upv * z for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], [], [(0, 1, 2, 3)]); me.materials.append(SL); o = bpy.data.objects.new('slat', me); L(o); o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_transmission = False
p_ = .070; z0 = -.50; nS = 16
for i in range(nS): quad(-1.3, 1.3, z0 + i * p_, z0 + i * p_ + p_ * .58)
quad(-4, -1.3, -4, 4); quad(1.3, 4, -4, 4); quad(-1.3, 1.3, -4, z0); quad(-1.3, 1.3, z0 + nS * p_ - p_ * .4, 4)
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*srgb('#3B5590'), 1); bg.inputs['Strength'].default_value = .035
def area(n, loc, tgt, w, h, e, col): l = bpy.data.lights.new(n, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, h; l.energy = e; l.color = srgb(col); o = bpy.data.objects.new(n, l); L(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
rimo = area('rim', (-.62, .30, .50), (-.12, -.06, .16), .16, .7, env('RE', 75), '#7FA6FF'); rcv = bpy.data.collections.new('rimrc'); [rcv.objects.link(o) for o in PB.children_recursive if o.type == 'MESH']; rimo.light_linking.receiver_collection = rcv
lrim = area('lrim', (.75, .34, .55), (.19, .2, .2), .2, .6, env('LE', 10), '#6F98FF'); rc2 = bpy.data.collections.new('lrc'); [rc2.objects.link(o) for o in LT]; lrim.light_linking.receiver_collection = rc2
e, t, lens = env('CAM', ((.045, -1.02, .150), (.045, .05, .192), 60)); cam = camera(lens, env('FSTOP', 10)); cam.matrix_world = Matrix.Translation(Vector(e)) @ (Vector(t) - Vector(e)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.dof.focus_distance = env('FOC', .88)
cycles(SPP, W, H, .015); cy = sc.cycles; cy.max_bounces = 8; cy.transmission_bounces = 6; cy.glossy_bounces = 4; cy.transparent_max_bounces = 16; cy.caustics_refractive = cy.caustics_reflective = False; cy.blur_glossy = .6; cy.sample_clamp_indirect = 3
if MODE_ == 'vol':
    dm = bpy.data.materials.new('dk'); dm.use_nodes = True; nt = dm.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeBsdfDiffuse'); a.inputs[0].default_value = (0, 0, 0, 1); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0], o.inputs['Surface'])
    for ob in bpy.data.objects:
        if ob.type == 'MESH':
            for m_ in [m for m in ob.modifiers if m.type == 'PARTICLE_SYSTEM']: ob.modifiers.remove(m_)
            for i in range(len(ob.data.materials)): ob.data.materials[i] = dm
    for o in (rimo, lrim, face): o.hide_render = True
    torch.data.spot_size = math.radians(30); torch.data.spot_blend = .35; torch.location = FP + d * (.44 * fl.scale[0] - .004); so.hide_render = bool(env('NOMOON', 1)); fl.hide_render = True
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.20, .5)); q = bpy.context.object; q.scale = (3, 1.38, 1.2); m = bpy.data.materials.new('air'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeVolumeScatter'); a.inputs['Density'].default_value = .5; a.inputs['Anisotropy'].default_value = .30; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs[0], o.inputs['Volume']); q.data.materials.append(m); bg.inputs['Strength'].default_value = 0; cy.max_bounces = 1; cy.volume_bounces = 0; cam.data.dof.use_dof = False
import time; t0 = time.time(); sc.render.filepath = OUT_; bpy.ops.render.render(write_still=True); print('rendered', MODE_, round(time.time() - t0, 1), 's')
