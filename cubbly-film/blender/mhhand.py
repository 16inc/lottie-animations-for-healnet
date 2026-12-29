"""MakeHuman (CC0) right hand + forearm as a rigged Blender object.
build(scene) -> (armature, mesh, info). Joint positions come from the skeleton's helper vertices,
weights from default_weights.mhw. Units: metres (MakeHuman's base mesh is in decimetres)."""
import bpy, json, os
from mathutils import Vector

MH = os.environ.get('MH_DATA', os.path.expanduser('~/makehuman/makehuman/data'))
HAND_BONES = ['lowerarm01.R', 'lowerarm02.R', 'wrist.R', 'metacarpal1.R', 'metacarpal2.R', 'metacarpal3.R', 'metacarpal4.R'] + \
    [f'finger{i}-{j}.R' for i in range(1, 6) for j in range(1, 4)]
S = 0.1  # decimetres -> metres


def load_obj():
    V, VT, F = [], [], []; grp = None
    for line in open(os.path.join(MH, '3dobjs/base.obj')):
        if line.startswith('v '): V.append(tuple(float(x) for x in line.split()[1:4]))
        elif line.startswith('vt '): VT.append(tuple(float(x) for x in line.split()[1:3]))
        elif line.startswith('g '): grp = line.split()[1]
        elif line.startswith('f ') and grp == 'body':
            idx = [p.split('/') for p in line.split()[1:]]
            F.append(([int(a[0]) - 1 for a in idx], [int(a[1]) - 1 if len(a) > 1 and a[1] else -1 for a in idx]))
    return V, VT, F


def to_blender(v):  # MakeHuman is Y-up; Blender Z-up
    x, y, z = v; return Vector((x * S, -z * S, y * S))


def build(sc):
    V, VT, F = load_obj()
    skel = json.load(open(os.path.join(MH, 'rigs/default.mhskel')))
    W = json.load(open(os.path.join(MH, 'rigs/default_weights.mhw')))['weights']
    joint = lambda n: sum((to_blender(V[i]) for i in skel['joints'][n]), Vector()) / len(skel['joints'][n])
    # the hand region: vertices that any hand/forearm bone moves
    keep = {}
    for b in HAND_BONES:
        for vi, w in W.get(b, []): keep.setdefault(vi, {})[b] = w
    vset = set(vi for vi, d in keep.items() if sum(d.values()) > 0.5)
    faces = [(f, t) for f, t in F if all(i in vset for i in f)]
    used = sorted(set(i for f, _ in faces for i in f)); remap = {v: k for k, v in enumerate(used)}
    me = bpy.data.meshes.new('mh_hand')
    me.from_pydata([to_blender(V[i]) for i in used], [], [[remap[i] for i in f] for f, _ in faces])
    uvl = me.uv_layers.new(name='UVMap')
    li = 0
    for (f, t) in faces:
        for k in range(len(f)):
            if t[k] >= 0: uvl.data[li].uv = VT[t[k]]
            li += 1
    me.update()
    ob = bpy.data.objects.new('mh_hand', me); sc.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    for b in HAND_BONES:
        g = ob.vertex_groups.new(name=b)
        for vi, w in W.get(b, []):
            if vi in remap: g.add([remap[vi]], w, 'REPLACE')
    # armature from the joints
    ad = bpy.data.armatures.new('mh_arm'); arm = bpy.data.objects.new('mh_arm', ad); sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    eb = ad.edit_bones
    for b in HAND_BONES:
        e = eb.new(b); e.head = joint(skel['bones'][b]['head']); e.tail = joint(skel['bones'][b]['tail'])
    for b in HAND_BONES:
        par = skel['bones'][b]['parent']
        if par in eb: eb[b].parent = eb[par]
    # rolls: bone Z -> back of the hand. The back is where (index MCP - wrist) x (pinky MCP - wrist) points, up to sign.
    w0 = eb['wrist.R'].head; i0 = eb['finger2-1.R'].head; p0 = eb['finger5-1.R'].head
    back = (i0 - w0).cross(p0 - w0).normalized()
    info = {'back': back.copy(), 'wrist': w0.copy(), 'index_mcp': i0.copy(), 'pinky_mcp': p0.copy(),
            'thumb_tip': eb['finger1-3.R'].tail.copy(), 'mid_tip': eb['finger3-3.R'].tail.copy()}
    for e in eb: e.align_roll(back)
    bpy.ops.object.mode_set(mode='OBJECT')
    mod = ob.modifiers.new('arm', 'ARMATURE'); mod.object = arm; ob.parent = arm
    sub = ob.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    return arm, ob, info
