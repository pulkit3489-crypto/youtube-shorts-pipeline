"""Sets and creatures for Castaway Ink. Everything is plain mesh, so all of it can be reshaped."""
import bpy, math, os
import numpy as np
import ink
from ink import mesh, blob, tube, join, mat, glow, outline, grid_faces, lin

HERE = os.path.dirname(os.path.abspath(__file__))
def cached(name, *a, fn=mat, **k): return bpy.data.materials.get(name) or fn(name, *a, **k)
def put(o, at=(0, 0, 0), rot=(0, 0, 0), s=1.):
    o.location = at; o.rotation_euler = [math.radians(a) for a in rot]; o.scale = (s,) * 3 if np.isscalar(s) else s; return o
def copy(o, at, rot=(0, 0, 0), s=1.):
    c = o.copy(); (o.users_collection[0] if o.users_collection else bpy.context.scene.collection).objects.link(c); return put(c, at, rot, s)
def hide(o, h=True): o.hide_render = bool(h); return o

# ---------------------------------------------------------------- jungle
def hills(x, y, seed=0, amp=.25):
    s = seed * 7.3
    return amp * (np.sin(x * .55 + s) * np.cos(y * .47 - s) + .5 * np.sin(x * 1.3 + 2 + s) * np.sin(y * 1.1 + s) + .22 * np.sin(x * 2.9 + s) * np.cos(y * 3.1))

def ground(m, size=60, n=150, flat=5., amp=.45, seed=0, at=(0, 0)):
    g = np.linspace(-1, 1, n); g = np.sign(g) * np.abs(g) ** 1.5 * size / 2; X, Y = np.meshgrid(g, g, indexing='ij'); r = np.hypot(X, Y)
    Z = hills(X, Y, seed, amp) * np.clip((r - flat * .5) / flat, .06, 1); return put(mesh('Ground', np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(n, n), m), (*at, 0))

def big_leaf(m, L=1.6, w=.34, droop=1., n=12, notch=0., rib=.35):
    """Banana leaf: a folded, drooping blade that grows along +X from the origin."""
    u = np.linspace(0, 1, n); W = w * np.sin(np.pi * np.clip(u * .94 + .05, 0, 1)) ** .7; W[0] = .015
    if notch: W = W * (1 - notch * (np.arange(n) % 2))
    ang = .95 - droop * 1.7 * u; x = np.concatenate([[0], np.cumsum(np.cos(ang[1:]) * L / (n - 1))]); z = np.concatenate([[0], np.cumsum(np.sin(ang[1:]) * L / (n - 1))])
    v = np.array([-1, -.5, 0, .5, 1]); V = np.stack([np.repeat(x, 5), (W[:, None] * v).ravel(), np.repeat(z, 5) + (W[:, None] * rib * np.abs(v) * 1.2).ravel()], -1); return V, grid_faces(n, 5)

def rotz(V, a, tilt=0., s=1., at=(0, 0, 0)):
    ct, st = math.cos(tilt), math.sin(tilt); V = np.asarray(V) * s; V = np.stack([V[:, 0] * ct - V[:, 2] * st, V[:, 1], V[:, 0] * st + V[:, 2] * ct], -1); c, q = math.cos(a), math.sin(a)
    return np.stack([V[:, 0] * c - V[:, 1] * q, V[:, 0] * q + V[:, 1] * c, V[:, 2]], -1) + np.array(at)

def plant(kind, m, seed=0):
    r = np.random.default_rng(seed); P = []
    if kind == 'banana':
        for i in range(8): V, F = big_leaf(m, r.uniform(1.2, 2.), r.uniform(.26, .38), r.uniform(.6, 1.15)); P.append((rotz(V, i * 2.4 + r.uniform(-.3, .3), r.uniform(-.1, .35)), F))
    if kind == 'fern':
        for i in range(11):
            a, L, t = i * 2.4, r.uniform(.8, 1.3), r.uniform(-.2, .2); ang = .9 - np.linspace(0, 1.9, 15); x, z = np.cumsum(np.cos(ang)) * L / 15, np.cumsum(np.sin(ang)) * L / 15; V, F = [], []
            for k in range(1, 15):
                l = .30 * L * math.sin(math.pi * (k + 1) / 17) ** .8
                for sd in (-1, 1): b = len(V); V += [(x[k] - .022, 0, z[k]), (x[k] + .022, 0, z[k]), (x[k] + .10 * L * .5, sd * l, z[k] - l * .32)]; F.append((b, b + 1, b + 2))
            P.append((rotz(V, a, t), F))
    if kind == 'grass':
        for i in range(26):
            a = r.uniform(0, 6.3); d = r.uniform(0, .28); h = r.uniform(.14, .42); b = r.uniform(.05, .2); w = .016; o = np.array([d * math.cos(a), d * math.sin(a), 0]); q = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-q[1], q[0], 0])
            P.append((np.array([o - t * w, o + t * w, o + q * b * .4 + [0, 0, h * .6] + t * w * .7, o + q * b * .4 + [0, 0, h * .6] - t * w * .7, o + q * b + [0, 0, h]]), [(0, 1, 2, 3), (3, 2, 4)]))
    if kind == 'flower':
        for i in range(5):
            a = i * 2.5; d = r.uniform(.05, .3); h = r.uniform(.2, .5); o = np.array([d * math.cos(a), d * math.sin(a), h])
            for k in range(5): c = k * 1.257; e = np.array([math.cos(c), math.sin(c), .35]); s = np.array([-math.sin(c), math.cos(c), 0]); P.append((np.array([o, o + e * .06 + s * .045, o + e * .13, o + e * .06 - s * .045]), [(0, 1, 2, 3)]))
    V, F = join(P); return mesh('Plant_' + kind, V, F, m, smooth=False)

def trunk(m, r=.55, h=16, roots=5, seed=0, lean=.0):
    """Rainforest giant: buttress roots at the foot, bark grooves, straight up out of frame."""
    q = np.random.default_rng(seed); z = np.concatenate([np.linspace(0, 2.4, 14) ** 1.3 * .8, np.linspace(3, h, 10)]); a = np.linspace(0, 2 * np.pi, 48, endpoint=False); ph = q.uniform(0, 6)
    V = []
    for i, zz in enumerate(z):
        f = math.exp(-zz * 1.15); R = r * (1 + 1.5 * f * np.clip(np.cos(roots * a + ph + .3 * np.sin(2 * a)), 0, 1) ** 2 + .25 * f) * (1 + .035 * np.cos(17 * a + zz * .4) + .03 * np.sin(5 * a + zz)); V.append(np.stack([R * np.cos(a) + lean * zz, R * np.sin(a), np.full(48, zz - .1)], -1))
    return mesh('Trunk', np.concatenate(V), grid_faces(len(z), 48, True), m)

def rock(m, s=(1, 1, 1), seed=0, e=(.7, .7), rough=.16, nu=26, nv=40):
    V, F = blob((1, 1, 1), e, nu, nv); q = np.random.default_rng(seed); d = np.zeros(len(V))
    for k in range(9): w = q.normal(size=3) * (1.2 + .55 * k); d += np.sin(V @ w + q.uniform(0, 6)) * rough / (1 + .5 * k)
    d = np.round(d * 9) / 9 * .55 + d * .45; return mesh('Rock', V * (1 + d)[:, None] * np.array(s), F, m)

def shaft(m, at, h=12, w=1.6, tilt=18, turn=0):
    o = mesh('Shaft', [(-w / 2, 0, 0), (w / 2, 0, 0), (w * .3, 0, h), (-w * .3, 0, h)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.visible_shadow = False; return put(o, at, (0, tilt, turn))

def halo(m, at, s=1.):
    """A round soft glow that always faces the camera."""
    o = mesh('Halo', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.visible_shadow = False; put(o, at, s=s)
    c = o.constraints.new('COPY_ROTATION'); c.target = bpy.context.scene.camera; return o

def dots(name, P, r, m):
    """Thousands of tiny glowing beads in one mesh."""
    P = np.asarray(P); r = np.broadcast_to(r, len(P)); O = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float); F0 = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]])
    V = (P[:, None] + O[None] * r[:, None, None]).reshape(-1, 3); F = (F0[None] + np.arange(len(P))[:, None, None] * 6).reshape(-1, 3); o = mesh(name, V, F, m, smooth=False); o.visible_shadow = False; return o

# ---------------------------------------------------------------- the glass scorpion
class Scorpion:
    """Black glass with light inside. pose(frame, curl, claws, walk, look) moves all of it."""
    def __init__(s, name='Scorpion', body='16264f', light='37c8ff', hot='d8f8ff', line=.02, simple=False):
        s.root = bpy.data.objects.new(name, None); s.col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(s.col); s.col.objects.link(s.root); s.line = line; s.simple = simple
        mb = cached(name + '_shell', body, rim=1.1, haze=.6); ml = cached(name + '_light', light, 1.5, fn=glow); mh = cached(name + '_hot', hot, 2.6, fn=glow); s.mb, s.ml = mb, ml
        def part(n, vf, m, par, at=(0, 0, 0), w=1.):
            o = mesh(f'{name}_{n}', *vf, m, col=s.col); o.parent = par; o.location = at
            if w and not simple: outline(o, line * w)
            return o
        def piv(par, at): e = bpy.data.objects.new('piv', None); s.col.objects.link(e); e.parent = par; e.location = at; e.empty_display_size = .05; return e
        s.body = piv(s.root, (0, 0, .62))
        part('head', blob((.42, .40, .17), (.7, .8), 14, 24), mb, s.body, (0, -.42, 0))
        for i in range(5):
            w = .46 - .035 * i; part('seg', blob((w, .17, .19 - .012 * i), (.7, .75), 10, 22), mb, s.body, (0, -.06 + i * .22, .02), .8); part('band', blob((w * .86, .035, .20 - .012 * i), (.6, .7), 8, 20), ml, s.body, (0, .05 + i * .22, .035), 0)
        for sx in (-1, 1):
            part('eye', blob((.055, .05, .05), (1, 1), 8, 12), mh, s.body, (sx * .11, -.76, .10), 0); part('eye', blob((.03, .03, .03), (1, 1), 8, 10), mh, s.body, (sx * .24, -.70, .09), 0); part('cheek', blob((.10, .03, .035), (.6, .6), 8, 14), ml, s.body, (sx * .17, -.80, -.02), 0)
        s.tail = []; s.tubes = []; p, at = s.body, (0, 1.0, .05)
        for i in range(7):
            e = piv(p, at); r = .17 - .013 * i; L = .40; _t = part('tail', blob((r, L * .56, r), (.6, .8), 10, 18), mb, e, (0, L * .5, 0), .8); part('tband', blob((r * 1.04, .032, r * 1.04), (.7, .9), 8, 16), ml, e, (0, L * .98, 0), 0); s.tail.append(e); s.tubes.append(_t); p, at = e, (0, L, 0)
        e = piv(p, at); s.tail.append(e); part('bulb', blob((.17, .23, .17), (.9, .9), 12, 18), mb, e, (0, .18, 0)); part('core', blob((.08, .12, .178), (.9, .9), 10, 14), ml, e, (0, .16, .02), 0)
        t = np.linspace(0, 1, 9); part('sting', tube(np.stack([0 * t, .36 + .30 * t, -.26 * t ** 2], -1), .062 * (1 - t) ** .8 + .003, 10), mh, e, w=.5); s.sting = e
        s.arms = []
        for sx in (-1, 1):
            a = piv(s.body, (sx * .34, -.62, 0)); part('arm', tube([(0, 0, 0), (sx * .20, -.12, .05), (sx * .42, -.34, .02)], [.075, .085, .07], 10), mb, a, w=.8); b = piv(a, (sx * .42, -.34, .02)); part('fore', tube([(0, 0, 0), (sx * .06, -.22, .02), (0, -.42, 0)], [.07, .10, .08], 10), mb, b, w=.8)
            c = piv(b, (0, -.44, 0)); part('claw', blob((.17, .27, .13), (.8, .8), 12, 20), mb, c, (0, -.16, 0)); part('cl', blob((.04, .16, .135), (.7, .8), 8, 12), ml, c, (0, -.12, .01), 0); u = np.linspace(0, 1, 9)
            f1 = piv(c, (sx * .08, -.34, 0)); part('f1', tube(np.stack([sx * (.02 + .10 * np.sin(u * 2.6)), -.44 * u, 0 * u], -1), .075 * (1 - u) ** .7 + .006, 8), mb, f1, w=.8); f2 = piv(c, (-sx * .09, -.33, 0)); part('f2', tube(np.stack([-sx * (.02 + .09 * np.sin(u * 2.6)), -.40 * u, 0 * u], -1), .062 * (1 - u) ** .7 + .006, 8), mb, f2, w=.8); s.arms.append((sx, a, b, c, f1, f2))
        s.legs = []
        for sx in (-1, 1):
            for k in range(4): h = piv(s.body, (sx * .34, -.30 + .26 * k, -.04)); part('thigh', tube([(0, 0, 0), (sx * .38, 0, .34)], [.052, .045], 8), mb, h, w=.7); q = piv(h, (sx * .38, 0, .34)); part('shin', tube([(0, 0, 0), (sx * .30, 0, -.44), (sx * .40, 0, -.90)], [.045, .036, .010], 8), mb, q, w=.7); part('knee', blob((.055, .055, .055), (1, 1), 8, 10), ml, q, w=0); s.legs.append((sx, k, h, q))
    def pose(s, frame=None, at=(0, 0, 0), turn=0, scale=1., curl=1., claws=.4, walk=0., rear=0., tail_swing=0., snap=0., lift=0., strike=0.):
        """curl: 0 tail flat behind .. 1 arched over .. 1.35 striking. claws: how far they open."""
        K = []; R = math.radians; s.root.location = at; s.root.rotation_euler = (0, 0, R(turn)); s.root.scale = (scale,) * 3; K += [(s.root, 'location'), (s.root, 'rotation_euler'), (s.root, 'scale')]
        s.body.location = (0, 0, .62 + lift + .03 * math.sin(walk * 2)); s.body.rotation_euler = (R(-rear), 0, 0); K += [(s.body, 'location'), (s.body, 'rotation_euler')]
        prof = [.55, .85, 1., 1.05, 1.1, 1.05, 1., .7]
        hit = [84, 29, 31, 19, 9, 20, 13, 33]         # strike=1: the tail whips over the head and lands in front
        for i, e in enumerate(s.tail):
            a = 29 * curl * prof[i] + (10 if i == 0 else 0); e.rotation_euler = (R(a + (hit[i] - a) * strike), 0, R(tail_swing * .5)); K.append((e, 'rotation_euler'))
            if i: e.location = (0, .40 * (1 + .22 * strike), 0); e.scale = (1, 1, 1); K.append((e, 'location'))
        for i, e in enumerate(s.tail[:7]): s.tubes[i].scale[1] = 1 + .22 * strike
        for sx, a, b, c, f1, f2 in s.arms:
            a.rotation_euler = (R(-8 - 14 * claws), 0, R(sx * (6 + 16 * claws))); b.rotation_euler = (R(16 * claws), 0, R(sx * (18 - 40 * claws) * -1)); o = claws * (1 - snap); f1.rotation_euler = (0, 0, R(sx * 24 * o)); f2.rotation_euler = (0, 0, R(-sx * 22 * o)); K += [(q, 'rotation_euler') for q in (a, b, f1, f2)]
        for sx, k, h, q in s.legs:
            ph = walk * 6.283 + (k % 2) * math.pi + (sx > 0) * math.pi; sw = math.sin(ph) * (18 if walk else 0); up = max(0, math.cos(ph)) * (16 if walk else 0); h.rotation_euler = (0, R(-sx * (up - lift * 20)), R(sx * ((k - 1.5) * 26 * 1) + sw * sx)); q.rotation_euler = (0, R(-sx * lift * 14), 0); K += [(h, 'rotation_euler'), (q, 'rotation_euler')]
        if frame is not None:
            for o, p in K: o.keyframe_insert(p, frame=frame)
    def bake_small(s, name='Mini', keep=True):
        """Freeze this pose into one light mesh, to scatter by the hundred."""
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); P = {}
        for o in s.col.objects:
            if o.type != 'MESH' or o.name.endswith('INK'): continue
            me = o.data; M = np.array(o.matrix_world); V = np.array([v.co for v in me.vertices]); V = V @ M[:3, :3].T + M[:3, 3]; P.setdefault(me.materials[0].name, []).append((V, [tuple(p.vertices) for p in me.polygons]))
        out = []; V, F, mi, k = [], [], [], 0; names = list(P)
        for i, n in enumerate(names):
            v, f = join(P[n]); V.append(v); F += [tuple(q + k for q in p) for p in f]; mi += [i] * len(f); k += len(v)
        o = mesh(name, np.concatenate(V), F); [o.data.materials.append(bpy.data.materials[n]) for n in names]; o.data.polygons.foreach_set('material_index', mi); return o

# ---------------------------------------------------------------- sea
def sea_mat(name='Sea', top='5fe0d8', mid='1aa6c4', deep='06264f', foam='f2fffc', z0=-1.2, z1=-26, opacity=.0):
    """What you see through the water: color comes from depth alone."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    o = N('ShaderNodeOutputMaterial'); g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = z0; mr.inputs[2].default_value = z1; L(s.outputs[2], mr.inputs[0])
    r = N('ShaderNodeValToRGB'); E = r.color_ramp.elements; E[0].color = (*lin(top), 1); E[1].color = (*lin(deep), 1); x = E.new(.16); x.color = (*lin(mid), 1); x = E.new(.42); x.color = (*lin('0b4f86'), 1); L(mr.outputs[0], r.inputs[0])
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .55; n.inputs['Detail'].default_value = 4; L(g.outputs['Position'], n.inputs['Vector']); k = N('ShaderNodeMath'); k.operation = 'GREATER_THAN'; k.inputs[1].default_value = .56; L(n.outputs[0], k.inputs[0]); fade = N('ShaderNodeMath'); fade.operation = 'MULTIPLY_ADD'; fade.inputs[1].default_value = -.16; fade.inputs[2].default_value = 1; L(k.outputs[0], fade.inputs[0])
    c = N('ShaderNodeVectorMath'); c.operation = 'SCALE'; L(r.outputs[0], c.inputs[0]); L(fade.outputs[0], c.inputs['Scale'])
    t = N('ShaderNodeBsdfToon'); t.inputs['Size'].default_value = .95; t.inputs['Smooth'].default_value = .02; h = N('ShaderNodeVectorMath'); h.operation = 'SCALE'; h.inputs['Scale'].default_value = .42; L(c.outputs[0], h.inputs[0]); L(h.outputs[0], t.inputs[0]); t.inputs['Normal'].default_value = (0, 0, 1)
    e = N('ShaderNodeEmission'); h2 = N('ShaderNodeVectorMath'); h2.operation = 'SCALE'; h2.inputs['Scale'].default_value = .58; L(c.outputs[0], h2.inputs[0]); L(h2.outputs[0], e.inputs[0]); a = N('ShaderNodeAddShader'); L(t.outputs[0], a.inputs[0]); L(e.outputs[0], a.inputs[1]); L(a.outputs[0], o.inputs[0]); up = N('ShaderNodeCombineXYZ'); up.inputs[2].default_value = 1; L(up.outputs[0], t.inputs['Normal']); return m

def ridge_map(path, cells=26, n=768, seed=1):
    """A tileable picture of cell edges. Two of them sliding over each other make moving light."""
    q = np.random.default_rng(seed); g = int(math.sqrt(cells)); pts = np.array([((i + q.uniform(.1, .9)) / g, (j + q.uniform(.1, .9)) / g) for i in range(g) for j in range(g)]); pts = np.concatenate([pts + [dx, dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    from scipy.spatial import cKDTree
    y, x = np.mgrid[0:n, 0:n] / n; w = .018; u, v = x + w * np.sin(2 * np.pi * (2 * y + .3)) + w * .6 * np.sin(2 * np.pi * (3 * x + 5 * y)), y + w * np.sin(2 * np.pi * (2 * x)) + w * .6 * np.sin(2 * np.pi * (4 * x - 3 * y)); d, _ = cKDTree(pts).query(np.stack([u, v], -1).reshape(-1, 2), k=2); e = ((d[:, 1] - d[:, 0]) * g).reshape(n, n)
    from PIL import Image
    Image.fromarray((np.clip(1 - e / .55, 0, 1) * 255).astype('uint8')).save(path)

def surface(size=160, line='e9fffb', width=.5, scale=.12, strength=.75, stretch=1., z=0., name='Surface', tint=None):
    """The skin of the water: nothing but drawn light lines, drifting. Move it with drift()."""
    fp = os.path.join(HERE, 'ridge.png')
    if not os.path.exists(fp): ridge_map(fp)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; o = N('ShaderNodeOutputMaterial'); g = N('ShaderNodeNewGeometry'); im = bpy.data.images.load(fp, check_existing=True); im.colorspace_settings.name = 'Non-Color'; T = []
    for k, (s, r) in enumerate(((1., .0), (1.37, .9))): mp = N('ShaderNodeMapping'); mp.name = f'MOVE{k}'; mp.inputs['Scale'].default_value = (scale * s, scale * s * stretch, 1); mp.inputs['Rotation'].default_value = (0, 0, r); L(g.outputs['Position'], mp.inputs[0]); t = N('ShaderNodeTexImage'); t.image = im; L(mp.outputs[0], t.inputs[0]); T.append(t.outputs[0])
    def M(op, a, b): n = N('ShaderNodeMath'); n.operation = op; [L(q, n.inputs[i]) if not isinstance(q, (int, float)) else setattr(n.inputs[i], 'default_value', q) for i, q in enumerate((a, b))]; return n.outputs[0]
    lp = N('ShaderNodeLightPath'); f = M('MULTIPLY', M('MULTIPLY', M('GREATER_THAN', M('ADD', T[0], T[1]), 2 - 2 * width), strength), M('SUBTRACT', 1, lp.outputs['Is Shadow Ray'])); t = N('ShaderNodeBsdfTransparent'); e = N('ShaderNodeEmission'); e.name = 'EMIT'; e.inputs[0].default_value = (*lin(line), 1); mx = N('ShaderNodeMixShader'); L(f, mx.inputs[0]); L(t.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    if tint: t.inputs[0].default_value = (*lin(tint), 1)
    s = size / 2; ob = mesh(name, [(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); ob.visible_shadow = False; return ob
def drift(o, t, wind=(.35, .15)):
    n = o.data.materials[0].node_tree.nodes; n['MOVE0'].inputs['Location'].default_value = (t * .05 * wind[0], t * .05 * wind[1], 0); n['MOVE1'].inputs['Location'].default_value = (.37 - t * .04 * wind[0], .11 + t * .05 * wind[1], 0)

def spline(x, Y, q):
    """Natural cubic spline through the control points."""
    n = len(x); h = np.diff(x); A = np.eye(n); R = np.zeros_like(Y)
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; R[i] = 6 * ((Y[i + 1] - Y[i]) / h[i] - (Y[i] - Y[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, R); i = np.clip(np.searchsorted(x, q) - 1, 0, n - 2); a = ((x[i + 1] - q) / h[i])[:, None]; b = 1 - a; H = h[i][:, None]
    return a * Y[i] + b * Y[i + 1] + ((a ** 3 - a) * M[i] + (b ** 3 - b) * M[i + 1]) * H * H / 6

class Tentacle:
    """One arm of the thing below: fat, tapering, rows of ringed suckers. bend(frame, points) reshapes it."""
    def __init__(s, name='Arm', skin='2f6f74', sucker='d9b9a8', hole='3a1626', R=1.3, n=70, seg=28, cups=26, line=.05, rim=.9, haze=1.):
        s.n, s.seg, s.R = n, seg, R; s.u = np.linspace(0, 1, n); s.rad = R * (1 - s.u) ** .72 + .02; s.m = cached(name + '_skin', skin, brush=.35, scale=.9, paint=.22, rim=rim, haze=haze); V, F = tube(np.stack([0 * s.u, 0 * s.u, s.u * 20], -1), s.rad, seg); s.o = mesh(name, V, F, s.m); s.o.data.attributes.new('d', 'FLOAT', 'POINT')
        if line: outline(s.o, line)
        a = np.linspace(0, 2 * np.pi, 16, endpoint=False); prof = [(1., -.05), (1.02, .16), (.78, .24), (.56, .14), (.50, .02)]; s.unit = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(16, z)], -1) for r, z in prof]); s.uf = grid_faces(5, 16, True); s.disc = np.concatenate([np.stack([.55 * np.cos(a), .55 * np.sin(a), np.full(16, .05)], -1)]); s.cups = [(t, sd) for t in 1 - (1 - np.linspace(.02, .93, cups)) for sd in (-1, 1)]
        s.ring = mesh(name + '_cups', *s._cup(np.stack([0 * s.u, 0 * s.u, s.u * 20], -1), s.unit, s.uf), cached(name + '_sucker', sucker, haze=haze, rim=rim * .4)); s.hole = mesh(name + '_holes', *s._cup(np.stack([0 * s.u, 0 * s.u, s.u * 20], -1), s.disc, [tuple(range(16))]), cached(name + '_hole', hole, haze=haze), smooth=False)
        if line: outline(s.ring, line * .45)
    def frames(s, P):
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; X = np.empty_like(P); x = np.cross([0, 1., 0], T[0]) if abs(T[0][1]) < .9 else np.array([1., 0, 0]); x /= np.linalg.norm(x)
        for i in range(len(P)): x = x - T[i] * x.dot(T[i]); x /= np.linalg.norm(x); X[i] = x
        return T, X, np.cross(T, X)
    def _cup(s, P, unit, faces, side=-1):
        T, X, Y = s.frames(P); V, F, k = [], [], 0
        for t, sd in s.cups:
            f = t * (s.n - 1); i = int(f); w = f - i; j = min(i + 1, s.n - 1); L = lambda A: A[i] * (1 - w) + A[j] * w; r = np.interp(t, s.u, s.rad); a = sd * .50; d = L(Y) * side * math.cos(a) + L(X) * math.sin(a); d /= np.linalg.norm(d); tx = np.cross(d, L(T)); tx /= np.linalg.norm(tx); ty = np.cross(d, tx); q = r * .40; V.append(L(P) + d * r * .93 + unit @ np.stack([tx * q, ty * q, d * q])); F += [tuple(c + k for c in p) for p in faces]; k += len(unit)
        return np.concatenate(V), F
    def bend(s, P, side=-1):
        """P: any number of control points, base to tip. Smoothly resampled."""
        P = np.asarray(P, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        Q = spline(d / d[-1], P, np.linspace(0, 1, 400)); e = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); Q = np.stack([np.interp(s.u * e[-1], e, Q[:, i]) for i in range(3)], -1); s.P = Q
        T, X, Y = s.frames(Q); a = np.linspace(0, 2 * np.pi, s.seg, endpoint=False); V = Q[:, None] + s.rad[:, None, None] * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None])
        for o, v in ((s.o, V.reshape(-1, 3)), (s.ring, s._cup(Q, s.unit, s.uf, side)[0]), (s.hole, s._cup(Q, s.disc, [tuple(range(16))], side)[0])): o.data.vertices.foreach_set('co', v.ravel()); o.data.update()

def log_raft(m, end, L=2.6, r=.24):
    u = np.linspace(-L / 2, L / 2, 14); o = mesh('Log', *tube(np.stack([u, .03 * np.sin(u * 3), 0 * u], -1), r * (1 + .06 * np.sin(u * 5)), 18), m); outline(o, .02); e = mesh('LogEnds', *join([blob((.02, r * .82, r * .82), (.3, 1), 6, 18, c=(s * (L / 2 + .005), .03 * math.sin(s * L * 1.5), 0)) for s in (-1, 1)]), end); e.parent = o
    for k, (x, a) in enumerate(((-.6, 60), (.75, 110))): b = mesh('Stub', *tube([(0, 0, 0), (0, 0, .34)], [.07, .055], 10), m); b.parent = o; put(b, (x, 0, r * .6), (a - 90, 0, 0)); outline(b, .016)
    return o

def paddle(m):
    o = mesh('Paddle', *join([tube([(0, 0, -.75), (0, 0, .55)], [.028, .028], 10), blob((.10, .025, .28), (.4, .4), 10, 16, c=(0, 0, -.92))]), m); outline(o, .013); return o

# ---------------------------------------------------------------- beach and cave
def palm(mt, ml, h=6., lean=1.6, seed=0):
    q = np.random.default_rng(seed); u = np.linspace(0, 1, 30); P = np.stack([lean * u ** 1.8, 0 * u, h * u], -1); R = .20 * (1 - .45 * u) * (1 + .10 * (np.arange(30) % 2)); a = mesh('Palm', *tube(P, R, 14), mt); L = []
    for i in range(11):
        n = 16; W = .62 * np.sin(np.pi * np.linspace(.08, .97, n)) ** .6; ang = .75 - np.linspace(0, 1, n) * q.uniform(1.5, 2.3); LL = q.uniform(2.0, 2.7); x, z = np.cumsum(np.cos(ang)) * LL / n, np.cumsum(np.sin(ang)) * LL / n; V, F = [], []
        for k in range(n - 1):
            for sd in (-1, 1): b = len(V); V += [(x[k], 0, z[k]), (x[k + 1] - .02, 0, z[k + 1]), (x[k + 1] + .10, sd * W[k], z[k + 1] - W[k] * .42)]; F.append((b, b + 1, b + 2))
        L.append((rotz(V, i * 2.4 + q.uniform(-.2, .2), 0, 1, P[-1]), F))
    b = mesh('Fronds', *join(L), ml, smooth=False); b.parent = a; return a

def wall_text(txt, m, at, size=.5, rot=(90, 0, 0), font=None, rough=0):
    t = bpy.data.curves.new('Txt', 'FONT'); t.body = txt; t.size = size; t.align_x = 'CENTER'; t.extrude = .01
    if font: t.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new('Txt', t); bpy.context.scene.collection.objects.link(o); t.materials.append(m); return put(o, at, rot)

def scratch(m, strokes, at, rot=(90, 0, 0), s=1., w=.012):
    """Hand-scratched lines on a wall: strokes is a list of point lists in a flat 2D space."""
    P = []; q = np.random.default_rng(5)
    for st in strokes: st = np.array(st, float); n = max(3, len(st) * 3); u = np.linspace(0, 1, n); x = np.interp(u, np.linspace(0, 1, len(st)), st[:, 0]) + q.normal(0, .004, n); y = np.interp(u, np.linspace(0, 1, len(st)), st[:, 1]) + q.normal(0, .004, n); P.append(tube(np.stack([x, y, 0 * x], -1), w * (1 + .3 * np.sin(u * 9)), 6))
    return put(mesh('Scratch', *join(P), m), at, rot, s)
def tally(n, cols=6):
    S = []
    for i in range(n): g = i // 5; k = i % 5; x0, y0 = (g % cols) * .34, -(g // cols) * .30; S.append([(x0 + k * .05, y0), (x0 + k * .05 + .008, y0 + .2)] if k < 4 else [(x0 - .03, y0 + .05), (x0 + .19, y0 + .15)])
    return S

class Crab:
    """Small sidekick with opinions."""
    def __init__(s, name='Crab', shell='ff5a3c', belly='ffd9b8', line=.012):
        s.root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(s.root); mb, mw, mk = cached(name, shell), cached(name + 'b', belly), cached('Black', '14101e'); W = cached('White', 'ffffff')
        def part(vf, m, par, at=(0, 0, 0), w=1.): o = mesh(name, *vf, m); o.parent = par; o.location = at; w and outline(o, line * w); return o
        def piv(par, at): e = bpy.data.objects.new('p', None); bpy.context.scene.collection.objects.link(e); e.parent = par; e.location = at; return e
        s.b = piv(s.root, (0, 0, .17)); part(blob((.21, .15, .11), (.8, .8), 12, 22), mb, s.b); s.eyes = []; s.arm = []
        for sx in (-1, 1):
            e = piv(s.b, (sx * .075, -.05, .08)); part(tube([(0, 0, 0), (0, 0, .10)], [.016, .016], 8), mb, e); part(blob((.045, .045, .05), (1, 1), 10, 14), W, e, (0, 0, .13), .8); s.eyes.append(part(blob((.018, .012, .022), (1, 1), 8, 10), mk, e, (0, -.042, .13), 0)); a = piv(s.b, (sx * .20, -.06, .0)); part(tube([(0, 0, 0), (sx * .08, -.02, .05)], [.025, .025], 8), mb, a); c = piv(a, (sx * .10, -.03, .07)); part(blob((.075, .045, .085), (.8, .8), 10, 14), mb, c, (0, 0, .05)); part(tube([(sx * -.02, 0, .10), (sx * -.045, 0, .16), (sx * -.02, 0, .20)], [.03, .022, .004], 8), mb, c); part(tube([(sx * .04, 0, .09), (sx * .055, 0, .15), (sx * .03, 0, .20)], [.03, .022, .004], 8), mb, c); s.arm.append((sx, a, c))
            for k in range(3): part(tube([(sx * .15, -.05 + .07 * k, -.02), (sx * .27, -.07 + .09 * k, .02), (sx * .31, -.08 + .10 * k, -.165)], [.022, .02, .008], 7), mb, s.b, w=.8)
    def pose(s, frame=None, at=(0, 0, 0), turn=0, scale=1., arms=0., look=(0, 0), hop=0.):
        s.root.location = (at[0], at[1], at[2] + hop); s.root.rotation_euler = (0, 0, math.radians(turn)); s.root.scale = (scale,) * 3; K = [(s.root, 'location'), (s.root, 'rotation_euler'), (s.root, 'scale')]
        for sx, a, c in s.arm: a.rotation_euler = (0, math.radians(-sx * (arms * 65)), 0); c.rotation_euler = (0, math.radians(sx * arms * 40), 0); K += [(a, 'rotation_euler'), (c, 'rotation_euler')]
        for e in s.eyes: e.location = (look[0] * .02, -.042 + abs(look[0]) * .008, .13 + look[1] * .02); K.append((e, 'location'))
        if frame is not None: [o.keyframe_insert(p, frame=frame) for o, p in K]
