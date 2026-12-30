"""Castaway Ink: the look.

Two flat tones, a bold ink line on whoever matters, painted backgrounds with no line,
one color family per scene, and haze that eats the distance.
Every material goes through ONE node group, so a palette change repaints the whole film.
"""
import bpy, math
import numpy as np

# ---------------------------------------------------------------- color
def lin(h):
    """'ff8800' -> linear rgb"""
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

# sun / shade multiply every color in the scene. haze is what distance turns into.
PALETTES = {
    'night':  dict(key='6f76b4', sun='86a4e6', shade='2b3672', haze='16406e', near=5,  far=30, amount=.86, ink='070a18', rim='5fd0ff', face='c9d3f4'),
    'storm':  dict(key='8a7268', sun='8fe0c8', shade='1f5a5c', haze='0f5a56', near=9,  far=60, amount=.90, ink='04110f', rim='9dffe0', face='c8efe4'),
    'day':    dict(sun='fffaf0', shade='8f8fcb', haze='a9dcf5', near=14, far=90, amount=.80, ink='191430', rim='ffffff', face='ffffff'),
    'rain':   dict(sun='b4c0dc', shade='585c90', haze='90a2bf', near=9,  far=60, amount=.75, ink='141226', rim='e6f0ff', face='dfe5f5'),
    'sunset': dict(sun='ffc48c', shade='7d4a86', haze='f08a62', near=9,  far=55, amount=.70, ink='1f0c26', rim='ffd9a0', face='fff0e2'),
    'deep':   dict(key='4a5a80', sun='9cc4ee', shade='2c4a86', haze='0a2f5c', near=8,  far=50, amount=.88, ink='050b1a', rim='7fd4ff', face='d5e4fb'),
}

SUN_ENERGY = 5.79          # makes a lit toon surface come out at exactly its own color

def _n(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        if k in ('op',): n.operation = v
        elif isinstance(k, str) and hasattr(n, k): setattr(n, k, v)
    return n

def group():
    """The INK node group. Built once, shared by every material."""
    g = bpy.data.node_groups.get('INK')
    if g: return g
    g = bpy.data.node_groups.new('INK', 'ShaderNodeTree')
    I = g.interface
    def inp(name, kind, d):
        s = I.new_socket(name, in_out='INPUT', socket_type=kind); s.default_value = d
    inp('Color', 'NodeSocketColor', (.8, .8, .8, 1))
    inp('Brush', 'NodeSocketFloat', 0.)
    inp('Brush Scale', 'NodeSocketFloat', 2.)
    inp('Paint', 'NodeSocketFloat', 0.)
    inp('Rim', 'NodeSocketFloat', 0.)
    inp('Haze', 'NodeSocketFloat', 1.)
    inp('Self Light', 'NodeSocketFloat', 0.)
    inp('Key', 'NodeSocketFloat', 0.)
    I.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    L = g.links.new
    gi, go = _n(g, 'NodeGroupInput'), _n(g, 'NodeGroupOutput')
    def rgb(name):
        n = _n(g, 'ShaderNodeRGB'); n.name = n.label = name; return n.outputs[0]
    def val(name, d=0.):
        n = _n(g, 'ShaderNodeValue'); n.name = n.label = name; n.outputs[0].default_value = d; return n.outputs[0]
    def m(op, a, b=None, c=None, clamp=False):
        n = _n(g, 'ShaderNodeMath', op=op); n.use_clamp = clamp
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    def vm(op, a, b=None):
        n = _n(g, 'ShaderNodeVectorMath', op=op)
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, tuple): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n
    def mul(a, b):
        n = _n(g, 'ShaderNodeVectorMath', op='MULTIPLY'); L(a, n.inputs[0]); L(b, n.inputs[1]); return n.outputs[0]
    sun, shade, haze, rim = rgb('SUN'), rgb('SHADE'), rgb('HAZE'), rgb('RIM')
    near, far, amt = val('NEAR', 5), val('FAR', 40), val('AMOUNT', .8)
    clay = val('CLAY'); tones = val('TONES', 1.)
    tc = _n(g, 'ShaderNodeTexCoord').outputs['Object']
    # brush: wobble the normal so the light/shadow border looks painted
    nz = _n(g, 'ShaderNodeTexNoise'); nz.inputs['Detail'].default_value = 2.5
    L(tc, nz.inputs['Vector']); L(gi.outputs['Brush Scale'], nz.inputs['Scale'])
    off = vm('SUBTRACT', nz.outputs['Color'], (.5, .5, .5)).outputs[0]
    sc = _n(g, 'ShaderNodeVectorMath', op='SCALE'); L(off, sc.inputs[0]); L(gi.outputs['Brush'], sc.inputs['Scale'])
    geo = _n(g, 'ShaderNodeNewGeometry')
    nor = vm('NORMALIZE', vm('ADD', geo.outputs['Normal'], sc.outputs[0]).outputs[0]).outputs[0]
    # paint: a second, darker patchwork inside each flat color
    n2 = _n(g, 'ShaderNodeTexNoise'); n2.inputs['Detail'].default_value = 3.; n2.inputs['Distortion'].default_value = .6
    L(tc, n2.inputs['Vector']); L(m('MULTIPLY', gi.outputs['Brush Scale'], .8), n2.inputs['Scale'])
    patch = m('SMOOTH_MIN', 1., m('MULTIPLY', m('SUBTRACT', n2.outputs['Fac'], .50), 14., clamp=True), 0.)
    dark = m('SUBTRACT', 1., m('MULTIPLY', m('MULTIPLY', patch, gi.outputs['Paint']), 1.))
    cm = _n(g, 'ShaderNodeVectorMath', op='SCALE'); L(gi.outputs['Color'], cm.inputs[0]); L(dark, cm.inputs['Scale'])
    mc = _n(g, 'ShaderNodeMix'); mc.data_type = 'RGBA'; L(clay, mc.inputs['Factor']); L(cm.outputs[0], mc.inputs['A']); mc.inputs['B'].default_value = (.36, .36, .38, 1)
    col = mc.outputs['Result']
    gain = _n(g, 'ShaderNodeVectorMath', op='SUBTRACT'); L(sun, gain.inputs[0]); L(shade, gain.inputs[1]); sun = vm('MAXIMUM', gain.outputs[0], (0., 0., 0.)).outputs[0]
    toon = _n(g, 'ShaderNodeBsdfToon'); toon.component = 'DIFFUSE'
    toon.inputs['Size'].default_value = .90; toon.inputs['Smooth'].default_value = .02
    L(mul(col, sun), toon.inputs['Color']); L(nor, toon.inputs['Normal'])
    diff = _n(g, 'ShaderNodeBsdfDiffuse'); L(mul(col, sun), diff.inputs['Color'])
    lit = _n(g, 'ShaderNodeMixShader'); L(tones, lit.inputs[0]); L(diff.outputs[0], lit.inputs[1]); L(toon.outputs[0], lit.inputs[2])
    # rim: a thin bright edge facing up and away
    lw = _n(g, 'ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    edge = m('GREATER_THAN', lw.outputs['Facing'], .74)
    up = m('GREATER_THAN', vm('DOT_PRODUCT', geo.outputs['Normal'], (.55, .25, .8)).outputs['Value'], .15)
    rimf = m('MULTIPLY', m('MULTIPLY', edge, up), gi.outputs['Rim'])
    key = _n(g, 'ShaderNodeVectorMath', op='SCALE'); L(rgb('KEY'), key.inputs[0]); L(gi.outputs['Key'], key.inputs['Scale'])
    sh = _n(g, 'ShaderNodeEmission'); L(mul(col, vm('ADD', shade, key.outputs[0]).outputs[0]), sh.inputs['Color'])
    rm = _n(g, 'ShaderNodeEmission'); L(rim, rm.inputs['Color']); L(rimf, rm.inputs['Strength'])
    sl = _n(g, 'ShaderNodeEmission'); L(gi.outputs['Color'], sl.inputs['Color']); L(gi.outputs['Self Light'], sl.inputs['Strength'])
    def add(a, b):
        n = _n(g, 'ShaderNodeAddShader'); L(a, n.inputs[0]); L(b, n.inputs[1]); return n.outputs[0]
    body = add(add(lit.outputs[0], sh.outputs[0]), add(rm.outputs[0], sl.outputs[0]))
    cd = _n(g, 'ShaderNodeCameraData')
    f = m('DIVIDE', m('SUBTRACT', cd.outputs['View Distance'], near), m('SUBTRACT', far, near), clamp=True)
    f = m('MULTIPLY', m('MULTIPLY', m('POWER', f, .7), amt), gi.outputs['Haze'])
    he = _n(g, 'ShaderNodeEmission'); L(haze, he.inputs['Color'])
    mx = _n(g, 'ShaderNodeMixShader'); L(f, mx.inputs[0]); L(body, mx.inputs[1]); L(he.outputs[0], mx.inputs[2])
    L(mx.outputs[0], go.inputs[0])
    return g

def palette(name, **over):
    """Repaint everything. palette('night'), or palette('night', haze='402060')."""
    p = dict(PALETTES[name]); p.update(over); g = group(); N = g.nodes
    p.setdefault('key', '000000')
    for k in ('sun', 'shade', 'haze', 'rim', 'key'):
        N[k.upper()].outputs[0].default_value = (*lin(p[k]), 1)
    N['NEAR'].outputs[0].default_value = p['near']; N['FAR'].outputs[0].default_value = p['far']; N['AMOUNT'].outputs[0].default_value = p['amount']
    ink_mat().node_tree.nodes['INKCOL'].inputs[0].default_value = (*lin(p['ink']), 1)
    for m in bpy.data.materials:
        if m.get('face'): m.node_tree.nodes['TINT'].inputs[1].default_value = lin(p['face'])
    bpy.context.scene['palette'] = name
    return p

def stage(clay=False, tones=True, ink=True, haze=True):
    """Peel the look apart, for teaching: clay, flat tones, ink line, haze."""
    N = group().nodes
    N['CLAY'].outputs[0].default_value = float(clay); N['TONES'].outputs[0].default_value = float(tones)
    if not haze: N['AMOUNT'].outputs[0].default_value = 0
    for o in bpy.data.objects:
        for md in o.modifiers:
            if md.name == 'INK': md.show_render = ink

# ---------------------------------------------------------------- materials
def mat(name, color, brush=0., scale=2., paint=0., rim=0., haze=1., light=0., key=0., attr=None, ramp=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); g = nt.nodes.new('ShaderNodeGroup'); g.node_tree = group(); g.name = 'INK'
    nt.links.new(g.outputs[0], o.inputs[0])
    if ramp:                       # flat bands of color along a vertex attribute
        a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = attr
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'
        while len(r.color_ramp.elements) < len(ramp): r.color_ramp.elements.new(.5)
        for e, (p, c) in zip(r.color_ramp.elements, ramp): e.position = p; e.color = (*lin(c), 1)
        nt.links.new(a.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], g.inputs['Color'])
    else: g.inputs['Color'].default_value = (*lin(color), 1)
    for k, v in (('Brush', brush), ('Brush Scale', scale), ('Paint', paint), ('Rim', rim), ('Haze', haze), ('Self Light', light), ('Key', key)):
        g.inputs[k].default_value = v
    return m

def glow(name, color, strength=1., alpha=None, soft=None):
    """Light you can see: emission. alpha='edge' fades a card out with its UV."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.name = 'EMIT'
    e.inputs[0].default_value = (*lin(color), 1); e.inputs[1].default_value = strength
    if alpha is None: L(e.outputs[0], o.inputs[0]); return m
    t = nt.nodes.new('ShaderNodeBsdfTransparent'); a = nt.nodes.new('ShaderNodeAddShader')
    uv = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(uv.outputs['UV'], s.inputs[0])
    def M(op, x, y=None, clamp=False):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, q in enumerate((x, y)):
            if q is None: continue
            if isinstance(q, (int, float)): n.inputs[i].default_value = q
            else: L(q, n.inputs[i])
        return n.outputs[0]
    if alpha == 'shaft':           # soft sides, fades to the bottom
        side = M('SUBTRACT', 1., M('POWER', M('ABSOLUTE', M('MULTIPLY', M('SUBTRACT', s.outputs[0], .5), 2.)), 2.))
        f = M('MULTIPLY', side, M('POWER', s.outputs[1], 1.3))
    elif alpha == 'blob':          # round soft glow
        dx, dy = M('SUBTRACT', s.outputs[0], .5), M('SUBTRACT', s.outputs[1], .5)
        r = M('SQRT', M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', dy, dy)))
        f = M('POWER', M('SUBTRACT', 1., M('MULTIPLY', r, 2.), clamp=True), 2.2)
    L(M('MULTIPLY', f, strength), e.inputs[1]); L(t.outputs[0], a.inputs[0]); L(e.outputs[0], a.inputs[1]); L(a.outputs[0], o.inputs[0])
    return m

def ink_mat():
    m = bpy.data.materials.get('INKLINE')
    if m: return m
    m = bpy.data.materials.new('INKLINE'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.name = 'INKCOL'
    t = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader')
    g = nt.nodes.new('ShaderNodeNewGeometry'); lp = nt.nodes.new('ShaderNodeLightPath')
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L(g.outputs['Backfacing'], mx.inputs[0]); L(lp.outputs['Is Shadow Ray'], mx.inputs[1])
    L(mx.outputs[0], x.inputs[0]); L(e.outputs[0], x.inputs[1]); L(t.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0])
    return m

def outline(o, width=.016):
    """The ink line: a slightly bigger, inside-out copy of the object."""
    me = o.data; me.materials.append(ink_mat())
    s = o.modifiers.new('INK', 'SOLIDIFY'); s.thickness = width; s.offset = 1; s.use_flip_normals = True; s.use_rim = False
    s.material_offset = len(me.materials) - 1; s.use_quality_normals = False
    return o

# ---------------------------------------------------------------- mesh helpers
def quiet():
    """Call once before rendering. Glowing paint must not light its neighbours by accident:
    that is where grain comes from, and why flat color can render at 8 samples."""
    for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'
    for o in bpy.data.objects:
        if o.type != 'LIGHT': o.visible_diffuse = o.visible_glossy = False

def mesh(name, V, F, m=None, smooth=True, uv=None, attr=None, col=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if uv is not None:
        lay = me.uv_layers.new(name='UVMap'); idx = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', idx)
        lay.data.foreach_set('uv', np.asarray(uv, float)[idx].ravel())
    if attr is not None:
        a = me.attributes.new('t', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(attr, float))
    ob = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(ob)
    if m: me.materials.append(m)
    return ob

def grid_faces(nu, nv, wrap=False):
    F = []
    for i in range(nu - 1):
        for j in range(nv if wrap else nv - 1):
            k = (j + 1) % nv
            F.append((i * nv + j, i * nv + k, (i + 1) * nv + k, (i + 1) * nv + j))
    return F

def spow(x, p): return np.sign(x) * np.abs(x) ** p

def blob(r, e=(.6, .6), nu=22, nv=36, lat=(-90, 90), c=(0, 0, 0)):
    """Rounded box (superellipsoid). e near 1 is a ball, near .3 a box."""
    u = np.radians(np.linspace(lat[0], lat[1], nu)); v = np.linspace(0, 2 * np.pi, nv, endpoint=False)
    U, W = np.meshgrid(u, v, indexing='ij')
    x = r[0] * spow(np.cos(U), e[0]) * spow(np.cos(W), e[1]); y = r[1] * spow(np.cos(U), e[0]) * spow(np.sin(W), e[1]); z = r[2] * spow(np.sin(U), e[0])
    return np.stack([x, y, z], -1).reshape(-1, 3) + np.array(c), grid_faces(nu, nv, True)

def tube(P, R, seg=14, cap=True, flat=1.):
    """Tube through points P with radius R at each point."""
    P = np.asarray(P, float); n = len(P); R = np.broadcast_to(R, n)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    up = np.array([0, 1., 0]) if abs(T[0][1]) < .9 else np.array([1., 0, 0])
    V = []; a = np.linspace(0, 2 * np.pi, seg, endpoint=False); X = np.cross(up, T[0]); X /= np.linalg.norm(X)
    for i in range(n):
        X = X - T[i] * X.dot(T[i]); X /= np.linalg.norm(X) + 1e-9; Y = np.cross(T[i], X)
        V.append(P[i] + R[i] * (np.cos(a)[:, None] * X + flat * np.sin(a)[:, None] * Y))
    V = np.concatenate(V); F = grid_faces(n, seg, True)
    if cap: F += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    return V, F

def join(parts):
    V, F, k = [], [], 0
    for v, f in parts:
        V.append(np.asarray(v)); F += [tuple(i + k for i in q) for q in f]; k += len(v)
    return np.concatenate(V), F

# ---------------------------------------------------------------- scene
def scene(w=1920, h=1080, samples=12, fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; group(); ink_mat()
    r = S.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = w, h; r.fps = fps; r.use_persistent_data = True
    c = S.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.adaptive_min_samples = 4; c.use_denoising = False
    c.max_bounces = 0; c.diffuse_bounces = 0; c.glossy_bounces = 0; c.transmission_bounces = 0; c.transparent_max_bounces = 24
    c.caustics_reflective = c.caustics_refractive = False; c.pixel_filter_type = 'BLACKMAN_HARRIS'; c.filter_width = 1.4
    S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'
    W = bpy.data.worlds.new('W'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); W.cycles.sampling_method = 'NONE'
    r.image_settings.file_format = 'PNG'
    return S

def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices(); on = [d for d in p.devices if d.type == kind]
        if on:
            for d in p.devices: d.use = d.type == kind
            bpy.context.scene.cycles.device = 'GPU'; print('RENDER DEVICE', kind, [d.name for d in on]); return
    print('RENDER DEVICE CPU')

def sun(rot=(50, 0, 30), energy=1.):
    L = bpy.data.lights.new('Sun', 'SUN'); L.angle = 0; L.energy = SUN_ENERGY * energy
    o = bpy.data.objects.new('Sun', L); o.rotation_euler = [math.radians(a) for a in rot]; bpy.context.scene.collection.objects.link(o); return o

def lamp(name, loc, color, energy):
    L = bpy.data.lights.new(name, 'POINT'); L.shadow_soft_size = 0; L.energy = energy; L.color = lin(color)
    o = bpy.data.objects.new(name, L); o.location = loc; bpy.context.scene.collection.objects.link(o); return o

def camera(lens=35):
    c = bpy.data.cameras.new('Cam'); c.lens = lens; c.clip_end = 2000; o = bpy.data.objects.new('Cam', c)
    bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; return o

def aim(cam, at, to, roll=0, lens=None, frame=None):
    from mathutils import Vector, Matrix
    d = Vector(to) - Vector(at); M = d.to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z')
    cam.location = at; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = M.to_quaternion()
    if lens: cam.data.lens = lens
    if frame is not None:
        cam.keyframe_insert('location', frame=frame); cam.keyframe_insert('rotation_quaternion', frame=frame); cam.data.keyframe_insert('lens', frame=frame)

def sky(low, mid, high, cloud=None, cover=.55, stars=0, R=600, scale=2.2):
    """Painted dome: three-band gradient, flat torn clouds, optional stars."""
    V, F = blob((R, R, R), (1, 1), 40, 64); m = bpy.data.materials.new('Sky'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    N = nt.nodes.new; o = N('ShaderNodeOutputMaterial'); e = N('ShaderNodeEmission'); L(e.outputs[0], o.inputs[0])
    tc = N('ShaderNodeTexCoord'); nr = N('ShaderNodeVectorMath'); nr.operation = 'NORMALIZE'; L(tc.outputs['Object'], nr.inputs[0])
    s = N('ShaderNodeSeparateXYZ'); L(nr.outputs[0], s.inputs[0]); r = N('ShaderNodeValToRGB'); E = r.color_ramp.elements
    E[0].position = 0; E[0].color = (*lin(low), 1); E[1].position = .75; E[1].color = (*lin(high), 1); x = E.new(.22); x.color = (*lin(mid), 1)
    L(s.outputs[2], r.inputs[0]); c = r.outputs[0]
    if cloud:
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6); L(nr.outputs[0], mp.inputs[0])
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 5; nz.inputs['Roughness'].default_value = .52; L(mp.outputs[0], nz.inputs['Vector'])
        for k, (thr, cc) in enumerate(((cover, cloud[0]), (cover + .055, cloud[1]))):
            g = N('ShaderNodeMath'); g.operation = 'MULTIPLY_ADD'; g.use_clamp = True; g.inputs[1].default_value = 60; g.inputs[2].default_value = -60 * thr; L(nz.outputs['Fac'], g.inputs[0])
            mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(g.outputs[0], mx.inputs['Factor']); L(c, mx.inputs['A']); mx.inputs['B'].default_value = (*lin(cc), 1); c = mx.outputs['Result']
    if stars:
        v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 70; L(nr.outputs[0], v.inputs['Vector'])
        g = N('ShaderNodeMath'); g.operation = 'LESS_THAN'; g.inputs[1].default_value = .045; L(v.outputs['Distance'], g.inputs[0])
        g2 = N('ShaderNodeMath'); g2.operation = 'MULTIPLY'; g2.inputs[1].default_value = stars; L(g.outputs[0], g2.inputs[0])
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; L(g2.outputs[0], mx.inputs['Factor']); L(c, mx.inputs['A']); mx.inputs['B'].default_value = (.7, .85, 1, 1); c = mx.outputs['Result']
    L(c, e.inputs[0]); ob = mesh('Sky', V, F, m); ob.visible_shadow = False; return ob
