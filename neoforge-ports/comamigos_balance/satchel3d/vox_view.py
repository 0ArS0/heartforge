"""Blender: load the satchel OBJ parts exactly as the game will (model space, pivots.json), pose them and render.
Reads view.json next to this file: {"assets": dir, "shots": [{"out": png, "cam": [x,y,z], "angles": {...}, "res": [w,h]}]}"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from hfpaths import HF_ATL, HF_HERE, HF_INSTANCE, HF_SCRATCH
import bpy, bmesh, json, math, os
from mathutils import Matrix, Vector

HERE = (HF_SCRATCH + 'satchel3d')
cfg = json.load(open(HERE + '/view.json'))
A = cfg['assets']
mdir = A + '/models/item/satchel'
piv = json.load(open(HERE + '/pivots.json'))
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith(('vx_', 'sb_', 'chk_', 'bk_', 'sbr_')):
        bpy.data.objects.remove(o, do_unlink=True)
for im in list(bpy.data.images):
    if im.name.startswith('leather_satchel_3d'):
        bpy.data.images.remove(im)
img = bpy.data.images.load(A + '/textures/item/leather_satchel_3d.png', check_existing=False)
mat = bpy.data.materials.new('vx_m')
mat.use_nodes = True
nt = mat.node_tree
tx = nt.nodes.new('ShaderNodeTexImage')
tx.image = img
tx.interpolation = 'Closest'
bsdf = nt.nodes['Principled BSDF']
nt.links.new(tx.outputs[0], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 1.0
if 'Specular IOR Level' in bsdf.inputs:
    bsdf.inputs['Specular IOR Level'].default_value = 0.0


def to_bl(p):
    return Vector((p[0], -p[2], p[1]))


def load(name):
    vs, vts, faces = [], [], []
    for line in open(mdir + '/' + name + '.obj'):
        t = line.split()
        if not t:
            continue
        if t[0] == 'v':
            vs.append(to_bl([float(x) for x in t[1:4]]))
        elif t[0] == 'vt':
            vts.append((float(t[1]), float(t[2])))
        elif t[0] == 'f':
            faces.append([(int(a.split('/')[0]) - 1, int(a.split('/')[1]) - 1) for a in t[1:]])
    me = bpy.data.meshes.new('vx_' + name)
    bm = bmesh.new()
    bv = [bm.verts.new(v) for v in vs]
    uvl = bm.loops.layers.uv.new()
    for f in faces:
        try:
            fa = bm.faces.new([bv[i] for i, _ in f])
        except ValueError:
            continue
        for l, (_, ti) in zip(fa.loops, f):
            l[uvl].uv = vts[ti]
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('vx_' + name, me)
    sc.collection.objects.link(o)
    me.materials.append(mat)
    return o


objs = {n: load(n) for n in ('body', 'flap_a', 'flap_b', 'latch', 'strap')}


def rot_x(y, z, deg):
    p = to_bl((0, y / 32, z / 32))
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-p)


cam = bpy.data.objects.new('vx_cam', bpy.data.cameras.new('vx_cam'))
sc.collection.objects.link(cam)
tgt = bpy.data.objects.new('vx_t', None)
sc.collection.objects.link(tgt)
c = cam.constraints.new('TRACK_TO')
c.target = tgt
c.track_axis = 'TRACK_NEGATIVE_Z'
c.up_axis = 'UP_Y'
cam.data.type = 'ORTHO'
for n, e, d in (('vx_sun', 3.2, (0.45, -0.6, -0.75)), ('vx_fill', 1.3, (-0.6, -0.7, -0.2))):
    l = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN'))
    sc.collection.objects.link(l)
    l.data.energy = e
    l.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
for o in bpy.data.objects:
    o.hide_render = not o.name.startswith('vx_')
sc.camera = cam
if not sc.world:
    sc.world = bpy.data.worlds.new('w')
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.5, 0.5, 0.5, 1)
bg.inputs[1].default_value = 1.1
sc.view_settings.view_transform = 'Standard'
sc.render.film_transparent = False
for shot in cfg['shots']:
    a = shot.get('angles', {})
    fa = rot_x(*piv['flap_a'], a.get('flap_a', 0))
    fb = fa @ rot_x(*piv['flap_b'], a.get('flap_b', 0))
    la = fb @ rot_x(*piv['latch'], a.get('latch', 0))
    st = rot_x(*piv['strap'], a.get('strap', 0))
    objs['flap_a'].matrix_world = fa
    objs['flap_b'].matrix_world = fb
    objs['latch'].matrix_world = la
    objs['strap'].matrix_world = st
    objs['body'].matrix_world = Matrix.Identity(4)
    if 'mc' in shot:
        # emulate Minecraft: p_view = pre + t/16 + R * s * (p - 0.5); the eye is at the origin looking down -Z
        m = shot['mc']
        rx, ry, rz = [math.radians(k) for k in m['rot']]
        Rm = Matrix.Rotation(rx, 3, 'X') @ Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rz, 3, 'Z')
        if 'pre_rx' in m:
            Rm = Matrix.Rotation(math.radians(m['pre_rx']), 3, 'X') @ Rm
        s_ = m.get('scale', 1.0)
        off = Vector(m.get('pre', (0, 0, 0))) + Vector(m.get('t', (0, 0, 0))) / 16
        Rt = Rm.transposed()
        eye = Vector((0.5, 0.5, 0.5)) + (Rt @ (-off)) / s_
        if m.get('ortho'):
            eye = eye + (Rt @ Vector((0, 0, 1))) * 5
        right, up, backv = to_bl(Rt @ Vector((1, 0, 0))), to_bl(Rt @ Vector((0, 1, 0))), to_bl(Rt @ Vector((0, 0, 1)))
        M = Matrix((right, up, backv)).transposed().to_4x4()
        M.translation = to_bl(eye)
        c.mute = True
        cam.matrix_world = M
        if m.get('ortho'):
            cam.data.type = 'ORTHO'
            cam.data.ortho_scale = 1.0 / s_
        else:
            cam.data.type = 'PERSP'
            cam.data.sensor_fit = 'VERTICAL'
            cam.data.angle_y = math.radians(70)
            cam.data.clip_start = 0.01
    else:
        c.mute = False
        cam.data.type = 'ORTHO'
        cam.location = shot['cam']
        tgt.location = shot.get('target', (0.5, -0.5, 0.5))
        cam.data.ortho_scale = shot.get('ortho', 1.5)
    sc.render.resolution_x, sc.render.resolution_y = shot.get('res', [600, 600])
    sc.render.filepath = shot['out']
    bpy.ops.render.render(write_still=True)
result = {'shots': len(cfg['shots'])}
