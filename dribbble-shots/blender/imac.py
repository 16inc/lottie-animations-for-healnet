"""24-inch iMac with Magic Keyboard (Touch ID) and Magic Mouse, metres, front faces -Y. Measured from Apple's sizes: 547 x 461 x 147 mm."""
from kit import *
BW, BH, BT = 0.547, 0.375, 0.0115; SW, SH = 0.5216, 0.2934; BZ = (BW - SW) / 2; CHIN = BH - SH - 2 * BZ
def imac(loc=(0, 0, 0), tilt=-4.0, yaw=0.0, back='#3F7FB8', front='#B9D5EC', stand='#9CC3E2', zones=None):
    """returns (root, body, screen centre in body space). Screen quad sits at y = -0.0016 in body space."""
    BACK = principled('im_back', back, 0.32, 0.55); CHINM = principled('im_chin', front, 0.30, 0.25, **{'Coat Weight': 0.5, 'Coat Roughness': 0.05}); ST = principled('im_stand', stand, 0.33, 0.6); BEZ = principled('im_bezel', '#E9ECEF', 0.10, **{'Coat Weight': 0.8, 'Coat Roughness': 0.03}); BLK = principled('im_black', '#020203', 0.10, **{'Specular IOR Level': 0.10}); CAMM = principled('im_cam', '#0A0A0C', 0.1)
    R = bpy.data.objects.new('imac', None); D = bpy.data.objects.new('im_disp', None)
    for o in (R, D): bpy.context.scene.collection.objects.link(o)
    D.parent = R; R.location = loc; R.rotation_euler = (0, 0, math.radians(yaw)); D.location = (0, 0, 0.461 - BH / 2 - 0.002); D.rotation_euler = (math.radians(tilt), 0, 0)
    b = prism('im_body', rr(BW, BH, 0.0135, 16), 0.0, BT, BACK, 'XZ'); bevel(b, 0.0022, 5); b.parent = D
    top = BH / 2; sz = top - BZ - SH / 2                                    # the picture's middle, in the display's own space
    # glass front: bezel area and chin are two flush panels
    zc = top - (SH + 2 * BZ); full = rr(BW - 0.0008, BH - 0.0008, 0.0131, 16)
    up = [(x, max(z, zc)) for x, z in full]; lo = [(x, min(z, zc - 0.0004)) for x, z in full]
    def dd(p):
        o = []
        for q in p:
            if not o or (abs(q[0] - o[-1][0]) + abs(q[1] - o[-1][1])) > 1e-6: o.append(q)
        return o
    f = prism('im_glass', dd(up), -0.0012, 0.0002, BEZ, 'XZ'); c = prism('im_chin', dd(lo), -0.0012, 0.0002, CHINM, 'XZ'); s = prism('screen', rr(SW, SH, 0.0006, 2), -0.00135, -0.00121, BLK, 'XZ'); s.location = (0, 0, sz)
    k = prism('im_camera', rr(0.0032, 0.0032, 0.00155, 8), -0.0014, -0.0011, CAMM, 'XZ'); k.location = (0, 0, top - BZ / 2)
    for o in (f, c, s, k): o.parent = D
    # stand: one blade that bends into a flat foot
    t = 0.0050; w = 0.150; path = [(0.030, 0.205)]; cx, cz, r = 0.112, 0.030, 0.0275
    import numpy as np
    for a in np.linspace(math.radians(200), math.radians(270), 14): path.append((cx - 0.030 + r * math.cos(a), cz + r * math.sin(a)))
    me = bpy.data.meshes.new('im_stand'); bm = bmesh.new()
    ft = prism('im_foot', rr(w, 0.147, 0.006, 8), 0.0, t, ST); bevel(ft, 0.0016, 4); ft.parent = R; ft.location = (0, 0.012, 0)
    nk = prism('im_neck', rr(w, 0.235, 0.004, 4), 0.0, t, ST, 'XZ'); bevel(nk, 0.0016, 4); nk.parent = R; nk.location = (0, 0.078, 0.1165); nk.rotation_euler = (math.radians(13), 0, 0); bm.free()
    return R, D, sz
def zones(D, sz, nx=6, ny=4):
    """the picture as a grid of plain white lights, each in its own light group, a hair above the black glass"""
    vl = bpy.context.view_layer; out = []
    for j in range(ny):
        for i in range(nx):
            n = f'z{j * nx + i:02d}'; vl.lightgroups.add(name=n); m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.0; o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface'])
            w, h = SW / nx, SH / ny; me = bpy.data.meshes.new(n); x0, z0 = -SW / 2 + i * w, sz + SH / 2 - (j + 1) * h; me.from_pydata([(x0, -0.0016, z0), (x0 + w, -0.0016, z0), (x0 + w, -0.0016, z0 + h), (x0, -0.0016, z0 + h)], [], [(0, 1, 2, 3)]); me.materials.append(m)
            ob = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(ob); ob.parent = D; ob.lightgroup = n; ob.visible_camera = False; out.append(ob)
    return out
def keyboard(loc, yaw=0.0, base='#B9D5EC', key='#FBFBFC'):
    K = bpy.data.objects.new('kb', None); bpy.context.scene.collection.objects.link(K); K.location = loc; K.rotation_euler = (math.radians(2.2), 0, math.radians(yaw)); KW_, KD = 0.279, 0.1149
    AL = principled('kb_alu', base, 0.34, 0.6); KE = principled('kb_key', key, 0.45); TI = principled('kb_touch', '#DDE6EE', 0.25, 0.3)
    b = prism('kb_base', rr(KW_, KD, 0.0085, 8), 0.0, 0.0048, AL); bevel(b, 0.0014, 3); b.parent = K; G = 0.0029; y = KD / 2 - 0.0062; x0 = -KW_ / 2 + 0.0058; MAIN = KW_ - 0.0116
    rows = [[1.5] + [1] * 13, [1] * 13 + [1.5], [1.5] + [1] * 13, [1.75] + [1] * 11 + [1.75], [2.25] + [1] * 10 + [2.25], [1, 1, 1, 1.25, 5, 1.25, 1, 1, 1, 1]]
    for ri, r in enumerate(rows):
        h = 0.0159; h = 0.0152 if ri else 0.0152; pitch = (MAIN + G) / sum(r); x = x0
        for n, u in enumerate(r):
            w = u * pitch - G
            if ri == 5 and n == 8: hh, yy = (h - 0.0012) / 2, (y - (h - 0.0012) / 4, y - h + (h - 0.0012) / 4)
            else: hh, yy = h, (y - h / 2,)
            for q in yy: k = prism('key', rr(w, hh, 0.0019, 4), 0.0048, 0.0070, KE); bevel(k, 0.0004, 2); k.parent = K; k.location = (x + w / 2, q, 0)
            if ri == 0 and n == 13: t = prism('touch', rr(0.0125, 0.0125, 0.0062, 16), 0.0066, 0.0071, TI); t.parent = K; t.location = (x + w / 2, y - h / 2, 0)
            x += u * pitch
        y -= h + G
    return K
def mouse(loc, yaw=0.0, base='#B9D5EC'):
    AL = principled('mo_alu', base, 0.34, 0.6); MO = principled('mo_top', '#FBFBFC', 0.14, **{'Coat Weight': 0.6, 'Coat Roughness': 0.06}); bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0); mo = bpy.context.object; mo.name = 'mouse'; mo.scale = (0.0288, 0.0570, 0.0165)
    bm = bmesh.new(); bm.from_mesh(mo.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-5], context='VERTS')
    for v in bm.verts: v.co.x = math.copysign(abs(v.co.x) ** 0.82, v.co.x); v.co.z = max(v.co.z, 0) ** 0.9
    bm.to_mesh(mo.data); bm.free(); mo.data.materials.append(MO); [setattr(p, 'use_smooth', True) for p in mo.data.polygons]; mo.location = (loc[0], loc[1], loc[2] + 0.004); mo.rotation_euler = (0, 0, math.radians(yaw))
    rim = prism('m_rim', rr(0.0562, 0.1130, 0.026, 12), 0.0, 0.0042, AL); rim.location = loc; rim.rotation_euler = (0, 0, math.radians(yaw)); return mo
