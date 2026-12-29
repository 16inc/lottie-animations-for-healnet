"""python3 desk.py <shot> <mode sun|shade|depth|look> <outdir> <w> <h> <spp> <frame> [frame...]
Camera moves live in shots.json (made by shots.py), one matrix per film frame."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
SHOT, MODE, OUT, W, H, SPP = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); FR = [int(x) for x in sys.argv[7:]]
sc = reset(); S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.json')))[SHOT]
(poster_wall if S.get('set') == 'posters' else desk_set)(); sun, fill, bg = lights(S['sun']); cam = camera(S['lens'], S.get('fstop', 0)); cycles(SPP, W, H)
if MODE == 'shade': sun.hide_render = True
if MODE == 'sunonly': fill.hide_render = True; bg.inputs['Strength'].default_value = 0
if MODE == 'depth':
    r = sc.render; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.cycles.max_bounces = 0; cam.data.dof.use_dof = False
    m = bpy.data.materials.new('pos'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); g = nt.nodes.new('ShaderNodeNewGeometry'); e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(g.outputs['Position'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs['Surface'])
    bpy.context.view_layer.material_override = m; sun.hide_render = fill.hide_render = True; bg.inputs['Strength'].default_value = 0; r.image_settings.color_depth = '32'; r.image_settings.exr_codec = 'ZIP'; sc.cycles.pixel_filter_type = 'BOX'; sc.cycles.filter_width = 0.01
os.makedirs(OUT, exist_ok=True)
import time
for f in FR:
    c = S['cam'][f]; cam.matrix_world = Matrix(c['m']); cam.data.lens = c.get('lens', S['lens'])
    if cam.data.dof.use_dof: cam.data.dof.focus_distance = c['focus']
    t = time.time(); sc.render.filepath = os.path.join(OUT, f'{f:04d}.exr'); bpy.ops.render.render(write_still=True); print('done', SHOT, MODE, f, round(time.time() - t, 1), flush=True)
