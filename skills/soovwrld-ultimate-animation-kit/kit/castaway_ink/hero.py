"""The hero: a toy-proportioned masked kid with a real armature.

Bones share the kit's names (Hips, Chest, Neck, Head, L_/R_ Shoulder Elbow Wrist Hip Knee Ankle).
Every bone's axes match the world while he stands, so a pose is just degrees:
  x  swings forward (+) or back (-)      y  tips sideways      z  twists
He faces -Y. His left hand is at +X.
"""
import bpy, math, os
import numpy as np
from mathutils import Matrix, Vector, Euler, Quaternion
import ink
from ink import mesh, blob, tube, join, mat, outline, spow
from faces import EYES, MOUTHS

HERE = os.path.dirname(os.path.abspath(__file__))
J = {  # joint positions, standing
    'Hips': (0, 0, .74), 'Chest': (0, 0, .92), 'Neck': (0, 0, 1.27), 'Head': (0, 0, 1.32),
    'L_Shoulder': (.255, 0, 1.17), 'L_Elbow': (.275, 0, .90), 'L_Wrist': (.285, 0, .655),
    'L_Hip': (.115, 0, .72), 'L_Knee': (.125, 0, .41), 'L_Ankle': (.13, 0, .10)}
for k in list(J):
    if k[0] == 'L' and k[1] == '_': J['R_' + k[2:]] = (-J[k][0],) + J[k][1:]
PAR = {'Chest': 'Hips', 'Neck': 'Chest', 'Head': 'Neck'}
for s in 'LR': PAR.update({f'{s}_Shoulder': 'Chest', f'{s}_Elbow': f'{s}_Shoulder', f'{s}_Wrist': f'{s}_Elbow', f'{s}_Hip': 'Hips', f'{s}_Knee': f'{s}_Hip', f'{s}_Ankle': f'{s}_Knee'})
ORDER = ['Hips', 'Chest', 'Neck', 'Head'] + [f'{s}_{b}' for s in 'LR' for b in ('Shoulder', 'Elbow', 'Wrist', 'Hip', 'Knee', 'Ankle')]
HC = np.array([0, 0, 1.64]); HR = np.array([.35, .325, .315]); HE = (.62, .72)     # head centre, size, roundness

def face_mat(name, png, cell=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; m['face'] = 1; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; N = nt.nodes.new
    o = N('ShaderNodeOutputMaterial'); im = N('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(HERE, png), check_existing=True); im.extension = 'CLIP'
    uv = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.name = 'CELL'; mp.inputs['Scale'].default_value = (.25, .25, 1)
    L(uv.outputs['UV'], mp.inputs[0]); L(mp.outputs[0], im.inputs[0])
    t = N('ShaderNodeVectorMath'); t.operation = 'MULTIPLY'; t.name = 'TINT'; t.inputs[1].default_value = (1, 1, 1); L(im.outputs[0], t.inputs[0])
    e = N('ShaderNodeEmission'); L(t.outputs[0], e.inputs[0]); tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader')
    lp = N('ShaderNodeLightPath'); k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; q = N('ShaderNodeMath'); q.operation = 'SUBTRACT'; q.inputs[0].default_value = 1; L(lp.outputs['Is Shadow Ray'], q.inputs[1])
    L(im.outputs[1], k.inputs[0]); L(q.outputs[0], k.inputs[1]); L(k.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    return m

def head_y(x, z, s):
    a, b, c = HR * s; e1, e2 = HE
    k = np.clip(1 - np.abs(z / c) ** (2 / e1), 0, 1) ** (e1 / e2) - np.abs(x / a) ** (2 / e2)
    return -b * np.clip(k, 0, 1) ** (e2 / 2)

class Hero:
    def __init__(s, name='SxS', hoodie='393356', lining='f4f1fa', skin='b4aeca', mask='ffffff', pants='4d466c', shoes='f4f1fa', sole='ff2bd6',
                 hair=((0, '6b1f14'), (.16, 'e8590c'), (.52, 'ff8a1f'), (.80, 'ffd9a0')), line=.017, logo=True, sleeves=True, rim=0., cap=False):
        s.name = name; s.col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(s.col); s.parts = []; s.line = line; s.cap = cap          # cap=True: short hair that fits under a hat, no mask line
        A = bpy.data.armatures.new(name + '_Rig'); s.rig = bpy.data.objects.new(name + '_Rig', A); s.col.objects.link(s.rig)
        bpy.context.view_layer.objects.active = s.rig; bpy.ops.object.mode_set(mode='EDIT')
        for b in ORDER:
            e = A.edit_bones.new(b); e.head = J[b]; e.tail = Vector(J[b]) + Vector((0, .08, 0)); e.roll = 0
            if b in PAR: e.parent = A.edit_bones[PAR[b]]; e.inherit_scale = 'NONE'
        bpy.ops.object.mode_set(mode='OBJECT'); s.rig.rotation_mode = 'QUATERNION'
        for b in s.rig.pose.bones: b.rotation_mode = 'QUATERNION'
        M = lambda n, c, **k: mat(f'{name}_{n}', c, rim=rim, key=1., **k)
        mh, ml, msk, mm, mp, msh, mso = M('hoodie', hoodie), M('lining', lining), M('skin', skin), M('mask', mask), M('pants', pants), M('shoes', shoes), M('sole', sole)
        s.mats = dict(hoodie=mh, skin=msk, mask=mm)
        add = s.add
        # torso: hips blend into chest
        z = np.linspace(.70, 1.27, 16); t = (z - .70) / .57
        w = np.interp(t, [0, .12, .5, .82, 1], [.175, .20, .205, .215, .12]); d = np.interp(t, [0, .12, .5, .85, 1], [.115, .14, .145, .135, .09])
        a = np.linspace(0, 2 * np.pi, 28, endpoint=False); V = np.stack([np.stack([wi * spow(np.cos(a), .75), di * spow(np.sin(a), .75), np.full(28, zi)], -1) for zi, wi, di in zip(z, w, d)]).reshape(-1, 3)
        F = ink.grid_faces(16, 28, True) + [tuple(range(28))[::-1], tuple(range(15 * 28, 16 * 28))]
        k = np.clip((V[:, 2] - .80) / .16, 0, 1); add('torso', V, F, mh, {'Hips': 1 - k, 'Chest': k})
        v, f = tube([(0, 0, .725), (0, 0, .775)], [.212, .212], 28, flat=.70); add('hem', v, f, mh, 'Hips', w=.7)
        # hood: thick roll behind the neck, white lining in front
        th = np.radians(np.linspace(-40, 220, 26)); P = np.stack([.185 * np.cos(th), .02 + .15 * np.sin(th), 1.235 + .055 * np.sin(th)], -1)
        v, f = tube(P, np.interp(np.linspace(0, 1, 26), [0, .15, .5, .85, 1], [.03, .055, .085, .055, .03]), 14); add('hood', v, f, mh, 'Chest')
        v, f = blob((.17, .11, .15), (.9, .9), 14, 20, c=(0, .17, 1.12)); add('hoodback', v, f, mh, 'Chest')
        for sx in (1, -1):
            v, f = tube([(sx * .15, -.055, 1.275), (sx * .105, -.125, 1.215), (sx * .04, -.158, 1.13), (sx * .006, -.162, 1.07)], [.035, .034, .026, .012], 10); add('collar', v, f, ml, 'Chest', w=.6)
            v, f = tube([(sx * .055, -.17, 1.13), (sx * .06, -.182, 1.04), (sx * .056, -.176, .97)], [.0085, .0085, .012], 8); add('string', v, f, ml, 'Chest', w=.5)
        v, f = blob((.075, .02, .07), (.8, .8), 10, 16, c=(0, -.128, 1.175)); add('chest', v, f, msk, 'Chest', w=0)
        v, f = blob((.12, .03, .062), (.45, .45), 10, 20, c=(0, -.137, .845)); add('pocket', v, f, mh, 'Chest', w=.7)
        # limbs
        for sd, sx in (('L', 1), ('R', -1)):
            S0, E0, W0 = (np.array(J[f'{sd}_{b}']) for b in ('Shoulder', 'Elbow', 'Wrist')); u = np.linspace(0, 1, 23)
            path = np.array([np.interp(u, [0, .5, 1], [S0[i], E0[i], W0[i]]) for i in range(3)]).T
            path[0] = S0 + [-.05 * sx, 0, .02]; rad = np.interp(u, [0, .08, .3, .5, .8, .95, 1], [.055, .085, .086, .078, .076, .080, .070])
            if sleeves is False: rad = np.interp(u, [0, .08, .3, .5, .72, 1], [.055, .088, .092, .070, .076, .050])
            v, f = tube(path, rad, 16); q = np.repeat(np.clip((u - .40) / .20, 0, 1), 16); up = np.repeat(np.clip((.10 - u) / .10, 0, 1) * .5, 16)
            wt = {f'{sd}_Shoulder': (1 - q) * (1 - up), f'{sd}_Elbow': q, 'Chest': (1 - q) * up}
            if sleeves: add('arm', v, f, mh, wt)
            else:
                add('arm', v, f, msk, wt); vv, ff = tube(path[:8], rad[:8] + .012, 16); qq = np.repeat(np.clip((u[:8] - .40) / .20, 0, 1), 16); uu = np.repeat(np.clip((.10 - u[:8]) / .10, 0, 1) * .5, 16)
                add('sleeve', vv, ff, mh, {f'{sd}_Shoulder': (1 - qq) * (1 - uu), f'{sd}_Elbow': qq, 'Chest': (1 - qq) * uu})
            if sleeves: v, f = tube([W0 + [0, 0, .035], W0 + [0, 0, -.005]], [.078, .078], 16); add('cuff', v, f, mh, f'{sd}_Elbow', w=.7)
            palm = blob((.060, .048, .066), (.55, .55), 12, 18, c=W0 + [0, 0, -.062]); fg = [blob((.0165, .021, .034), (.7, .7), 8, 10, c=W0 + [sx * 0 + (i - 1) * .036, -.004, -.128]) for i in range(3)]
            th_ = tube([W0 + [-sx * .03, -.03, -.03], W0 + [-sx * .052, -.058, -.062], W0 + [-sx * .046, -.068, -.10]], [.02, .022, .016], 10)
            v, f = join([palm, th_] + fg); add('hand', v, f, msk, f'{sd}_Wrist', w=.75)
            H0, K0, A0 = (np.array(J[f'{sd}_{b}']) for b in ('Hip', 'Knee', 'Ankle')); path = np.array([np.interp(u, [0, .5, 1], [H0[i], K0[i], A0[i]]) for i in range(3)]).T
            rad = np.interp(u, [0, .1, .45, .55, .9, 1], [.075, .100, .086, .086, .088, .078]); v, f = tube(path, rad, 16); q = np.repeat(np.clip((u - .40) / .20, 0, 1), 16); up = np.repeat(np.clip((.12 - u) / .12, 0, 1), 16)
            add('leg', v, f, mp, {f'{sd}_Hip': (1 - q) * (1 - up), f'{sd}_Knee': q, 'Hips': (1 - q) * up})
            v, f = blob((.080, .135, .058), (.55, .7), 12, 22, c=A0 + [0, -.045, -.022]); v[:, 2] = np.maximum(v[:, 2], .026); add('shoe', v, f, msh, f'{sd}_Ankle')
            v, f = blob((.086, .142, .02), (.3, .7), 8, 22, c=A0 + [0, -.045, -.082]); add('sole', v, f, mso, f'{sd}_Ankle', w=.7)
        # head, mask, face
        v, f = tube([(0, 0, 1.22), (0, 0, 1.36)], [.075, .075], 16); add('neck', v, f, msk, 'Neck')
        v, f = blob(HR, HE, 26, 44, c=HC); add('head', v, f, msk, 'Head', w=1.15)
        v, f = blob(HR * 1.055, HE, 16, 44, lat=(-88, -3), c=HC); add('mask', v, f, mm, 'Head', w=1.15)
        a = np.linspace(0, 2 * np.pi, 72); e = HR * 1.062; k = math.cos(math.radians(3)) ** HE[0]
        v, f = tube(np.stack([e[0] * k * spow(np.cos(a), HE[1]), e[1] * k * spow(np.sin(a), HE[1]), np.full(72, -e[2] * math.sin(math.radians(3)) ** HE[0])], -1) + HC, np.full(72, .0075), 6, cap=False); cap or add('maskline', v, f, ink.ink_mat(), 'Head', w=0)
        n = 25; gx, gz = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing='ij'); uv = np.stack([(gx + 1) / 2, (gz + 1) / 2], -1).reshape(-1, 2); F = ink.grid_faces(n, n)
        X, Z = gx * .30, gz * .30 + .075; s.eyem = face_mat(name + '_eyes', 'eyes.png'); s.moum = face_mat(name + '_mouth', 'mouths.png')
        add('eyes', np.stack([X, head_y(X, np.minimum(Z, .24), 1.0) - .010, Z], -1).reshape(-1, 3) + HC, F, s.eyem, 'Head', w=0, uv=uv)
        X, Z = gx * .25, gz * .25 - .145; add('mouth', np.stack([X, head_y(X, np.maximum(Z, -.29), 1.055) - .010, Z], -1).reshape(-1, 3) + HC, F, s.moum, 'Head', w=0, uv=uv)
        s.hair(mat(name + '_hair', None, attr='t', ramp=hair, rim=rim, key=1.))
        if logo: s.logo()
        s.face(None, 'cool', 'grin')

    def add(s, n, V, F, m, bone, w=1., uv=None, attr=None):
        o = mesh(f'{s.name}_{n}', V, F, m, uv=uv, attr=attr, col=s.col); W = {bone: np.ones(len(V))} if isinstance(bone, str) else bone
        for b, k in W.items():
            g = o.vertex_groups.new(name=b); k = np.broadcast_to(k, len(V))
            for q in np.unique(np.round(k, 3)):
                if q > 0: g.add([int(i) for i in np.nonzero(np.round(k, 3) == q)[0]], float(q), 'REPLACE')
        o.parent = s.rig; a = o.modifiers.new('Rig', 'ARMATURE'); a.object = s.rig
        if w: outline(o, s.line * w)
        s.parts.append(o); return o

    def hair(s, m):
        rng = np.random.default_rng(7); parts, T = [], []
        def lock(p, d, L, w, droop, bend=0.):
            d = np.array(d, float); d /= np.linalg.norm(d); p = np.array(p, float); P = [p]; k = 9
            side = np.cross(d, [0, 0, 1.]); side /= np.linalg.norm(side) + 1e-6
            for i in range(k): d = d + np.array([0, 0, -droop / k]) + side * bend / k; d /= np.linalg.norm(d); P.append(P[-1] + d * L / k)
            P = np.array(P); u = np.linspace(0, 1, k + 1); R = w * np.interp(u, [0, .25, .55, 1], [.75, 1, .78, .03])
            # flatten each lock against the head
            Tn = np.gradient(P, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]; out = P - HC; out /= np.linalg.norm(out, axis=1)[:, None]
            V = []; a = np.linspace(0, 2 * np.pi, 8, endpoint=False)
            for i in range(k + 1):
                nx = out[i] - Tn[i] * out[i].dot(Tn[i]); nx /= np.linalg.norm(nx) + 1e-6; sx = np.cross(Tn[i], nx)
                V.append(P[i] + R[i] * (np.cos(a)[:, None] * sx + .42 * np.sin(a)[:, None] * nx))
            parts.append((np.concatenate(V), ink.grid_faces(k + 1, 8, True) + [tuple(range(8))[::-1], tuple(range(k * 8, k * 8 + 8))])); T.append(np.repeat(u, 8))
        def on(az, el, r=1.02):
            a, e = math.radians(az), math.radians(el); q = np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)])
            g = (np.abs(q[0] / HR[0]) ** (2 / HE[1]) + np.abs(q[1] / HR[1]) ** (2 / HE[1])) ** (HE[1] / HE[0]) + np.abs(q[2] / HR[2]) ** (2 / HE[0]); return HC + q * r * g ** (-HE[0] / 2), q
        cap = blob(HR * 1.05, HE, 12, 40, lat=(26, 90), c=HC); parts.append(cap); T.append(np.full(len(cap[0]), .3))
        # fringe, sides and back, then a messy crown on top
        for az, el, L, w, dr, b in ((-60, 40, .37, .10, 2.0, .15), (-38, 50, .37, .115, 2.1, .45), (-15, 52, .285, .10, 2.3, .55), (6, 50, .335, .115, 2.3, -.35), (26, 52, .28, .10, 2.3, -.5), (44, 48, .36, .115, 2.1, -.35), (64, 40, .37, .10, 2.0, -.1)) * (not s.cap):
            p, q = on(az, el, 1.04); lock(p, (q[0] * 1.0, q[1] * 1.25, .16), L, w, dr, b)
        for el, L, n, dr, out, w in ((-14, .25, 9, 1.2, .5, .11), (4, .30, 11, 1.3, .55, .115), (30, .36, 11, 1.7, .62, .125), (54, .40, 9, 1.8, .8, .125))[:2 if s.cap else 4]:
            for k, az in enumerate(np.linspace(74, 286, n) if el > -10 else np.linspace(112, 248, n)):
                p, q = on(az + rng.uniform(-5, 5), el, 1.02); lock(p, (q[0] * out * 1.4, q[1] * out * 1.4, .10), L * rng.uniform(.82, 1.2), w, dr, rng.uniform(-.6, .6))
        for k, (az, el, L, b) in enumerate(((-30, 66, .34, .9), (25, 68, .36, -.8), (75, 64, .40, .7), (120, 66, .38, -.7), (165, 68, .40, .6), (215, 66, .38, -.6), (262, 64, .40, .8), (310, 68, .36, -.9)) * (not s.cap)):
            p, q = on(az, el, 1.04); lock(p, (q[0] * 1.7, q[1] * 1.7, .62), L, .115, 2.2, b)
        for az, el, L, b, z in ((-50, 84, .27, .9, 1.4), (40, 82, .30, -.9, 1.5), (110, 84, .28, .8, 1.2), (190, 82, .30, -.8, 1.4), (270, 84, .28, .9, 1.1)) * (not s.cap):
            p, q = on(az, el, 1.05); lock(p, (q[0] * 5, q[1] * 5, z), L, .085, 2.0, b)
        V, F = join(parts); s.add('hair', V, F, m, 'Head', attr=np.concatenate(T))

    def logo(s):
        fp = os.path.join(HERE, 'logo.ttf'); f = bpy.data.fonts.load(fp) if os.path.exists(fp) else None
        for txt, c, x in (('S', 'ff2bd6', -.112), ('X', 'ffffff', 0), ('S', 'ff2bd6', .112)):
            t = bpy.data.curves.new('logo', 'FONT'); t.body = txt; t.size = .17; t.extrude = .002; t.align_x = 'CENTER'; t.shear = .25
            if f: t.font = f
            o = bpy.data.objects.new('logo', t); s.col.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
            V = np.array([v.co for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]; W = np.stack([-(V[:, 0] + x), .158 + V[:, 2] * 1 - .018 * (np.abs(V[:, 0] + x) / .15) ** 2, .86 + V[:, 1]], -1)
            s.add('logo', W, F, mat(s.name + '_logo' + txt + str(x), c, light=.25), 'Chest', w=0)

    # ------------------------------------------------------------ acting
    def face(s, frame, eyes=None, mouth=None):
        """hero.face(24, 'wide', 'o'): switches on that frame, never slides."""
        for m, L, k in ((s.eyem, EYES, eyes), (s.moum, MOUTHS, mouth)):
            if k is None: continue
            i = L.index(k); n = m.node_tree.nodes['CELL'].inputs['Location']; n.default_value = (i % 4 / 4, 1 - (i // 4 + 1) / 4, 0)
            if frame is not None:
                n.keyframe_insert('default_value', frame=frame)
                for c in curves(m.node_tree):
                    for kp in c.keyframe_points: kp.interpolation = 'CONSTANT'

    def pose(s, frame=None, at=(0, 0, 0), turn=0, scale=1., **B):
        """hero.pose(1, at=(0,0,0), turn=20, Head=(10,0,15), L_Shoulder=(80,0,0)). Missing bones rest."""
        r = s.rig; r.location = at; r.scale = (scale,) * 3; r.rotation_quaternion = B.pop('tilt', Quaternion()) @ Quaternion((0, 0, 1), math.radians(turn)); lift = B.pop('drop', 0)
        for b in ORDER:
            p = r.pose.bones[b]; v = B.get(b, (0, 0, 0)); p.rotation_quaternion = v if isinstance(v, Quaternion) else rot(*v)
            if b == 'Hips': p.location = (0, 0, -lift) if not isinstance(lift, tuple) else lift
            p.scale = (1, 1, B.get(b + '#', 1))
            if frame is not None:
                p.keyframe_insert('rotation_quaternion', frame=frame)
                p.keyframe_insert('scale', frame=frame); b == 'Hips' and p.keyframe_insert('location', frame=frame)
        if frame is not None: r.keyframe_insert('location', frame=frame); r.keyframe_insert('rotation_quaternion', frame=frame); r.keyframe_insert('scale', frame=frame)

def rot(x=0, y=0, z=0): return Euler((-math.radians(x), math.radians(y), math.radians(z)), 'XYZ').to_quaternion()

def curves(idb):
    """All F-curves of a datablock, on old and new Blender animation systems."""
    a = idb.animation_data and idb.animation_data.action
    if not a: return []
    if hasattr(a, 'fcurves') and len(getattr(a, 'fcurves', [])): return list(a.fcurves)
    return [c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]

def reach(hero_pose, side, target, pole=(0, .3, -1), legs=False):
    """Two-bone IK. Returns the Shoulder/Elbow (or Hip/Knee) rotations that put the wrist (ankle) on a
    target given in the hero's own space. hero_pose holds the parents (Hips, Chest, drop)."""
    a, b, c = (('Hip', 'Knee', 'Ankle') if legs else ('Shoulder', 'Elbow', 'Wrist')); A, B, C = (Vector(J[f'{side}_{k}']) for k in (a, b, c))
    M = Matrix.Identity(4); d = hero_pose.get('drop', 0); off = Vector((0, 0, -d)) if not isinstance(d, tuple) else Vector(d)
    q = lambda k: (lambda v: v if isinstance(v, Quaternion) else rot(*v))(hero_pose.get(k, (0, 0, 0)))
    H = Vector(J['Hips']); M = Matrix.Translation(H + off) @ q('Hips').to_matrix().to_4x4() @ Matrix.Translation(-H)
    if not legs: Cc = Vector(J['Chest']); M = M @ Matrix.Translation(Cc) @ q('Chest').to_matrix().to_4x4() @ Matrix.Translation(-Cc)
    T = M.inverted() @ Vector(target); po = (M.to_3x3().inverted() @ Vector(pole)).normalized()
    l1, l2 = (B - A).length, (C - B).length; D = T - A; dist = min(max(D.length, abs(l1 - l2) + 1e-3), (l1 + l2) * .999); D = D.normalized()
    po = (po - D * po.dot(D)).normalized(); ca = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist); el = A + D * l1 * ca + po * l1 * math.sqrt(max(0, 1 - ca * ca)); wr = A + D * dist
    n = (el - A).cross(wr - el); n = n.normalized() if n.length > 1e-5 else Vector((1, 0, 0))
    def frame(y, ref):                       # basis from a direction and the hinge axis
        y = y.normalized(); x = (ref - y * ref.dot(y)).normalized(); return Matrix((x, y, x.cross(y))).transposed()
    # which way the hinge points at rest: knees fold back, elbows fold forward
    hinge = Vector((-1, 0, 0)) if legs else Vector((1, 0, 0)); hinge = hinge if legs else -hinge * -1
    if legs: hinge = Vector((1, 0, 0)); 
    r0a, r0b = frame(B - A, hinge), frame(C - B, hinge); sgn = -1 if n.dot(hinge) < 0 else 1; n = n * sgn
    q1 = (frame(el - A, n) @ r0a.transposed()).to_quaternion(); g2 = (frame(wr - el, n) @ r0b.transposed()).to_quaternion()
    out = {f'{side}_{a}': q1, f'{side}_{b}': q1.inverted() @ g2}
    k = (T - A).length / (l1 + l2)
    if k > 1: out[f'{side}_{a}#'] = out[f'{side}_{b}#'] = k          # cartoon stretch: the limb gets longer
    return out
