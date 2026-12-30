"""Castaway Ink: three example scenes and the host.

    blender -b --python-exit-code 1 -P scenes.py -- stills  floor_wide 10,60        (test pictures)
    blender -b --python-exit-code 1 -P scenes.py -- draft   floor_wide              (small, every 2nd frame)
    blender -b --python-exit-code 1 -P scenes.py -- final   floor_wide              (1920 x 1080)
    blender -b --python-exit-code 1 -P scenes.py -- stages  floor_giant 78          (the look, peeled into 5 layers)
    blender -P scenes.py -- view floor_wide                                         (open it and scrub)

Each shot is a function that builds a set and returns update(t). Characters move on twos
(12 drawings a second), the camera moves on ones (24). That mix is half of the hand-made feeling.
"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, numpy as np
import ink, props as P
from ink import mat, glow, mesh, blob, tube, aim
from hero import Hero, reach, rot
FPS = 24; SHOTS = {}
def shot(sec, **k):
    def d(f): SHOTS[f.__name__] = dict(fn=f, sec=sec, **k); return f
    return d

# ---------------------------------------------------------------- timing helpers
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def out(x, p=3): return 1 - (1 - clamp(x)) ** p
def into(x, p=3): return clamp(x) ** p
def lerp(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * k
def keys(t, K, e=ease):
    """keys(t, [(0, a), (1.2, b)]) with easing between keys"""
    if t <= K[0][0]: return K[0][1]
    for (t0, a), (t1, b) in zip(K, K[1:]):
        if t < t1: return lerp(a, b, e((t - t0) / (t1 - t0)))
    return K[-1][1]
def settle(t, f=2.2, d=5.): return 0 if t < 0 else 1 - math.exp(-d * t) * math.cos(2 * math.pi * f * t)
def hand(t, a=.02, s=0): return (a * (math.sin(t * 1.7 + s) + .5 * math.sin(t * 3.1 + s * 2)), a * .4 * math.sin(t * 1.3 + s), a * (math.sin(t * 2.1 + 1 + s) + .4 * math.sin(t * 4.3 + s)))
def jolt(t, t0, a=.12, d=7.): k = t - t0; return (0, 0, 0) if k < 0 else tuple(a * math.exp(-d * k) * math.sin(k * w + p) for w, p in ((71, 0), (53, 1), (89, 2)))
def add(*v): return tuple(sum(c) for c in zip(*v))
def twos(t): return math.floor(t * 12 + 1e-6) / 12
class Faces:
    """Faces((0,'cool','grin'), (1.5,'wide','o')) then .at(hero, t)"""
    def __init__(s, *k): s.k = k
    def at(s, h, t):
        c = [q for q in s.k if q[0] <= t + 1e-6][-1]; h.face(None, c[1], c[2])

# ================================================================ 1. THE GLOWING FLOOR
def jungle(minis=230, clear=1.15, giant=False, hero=True, beads=2600, seed=4, avoid=()):
    ink.palette('night'); q = np.random.default_rng(seed); R = lambda a, b: q.uniform(a, b)
    P.ground(mat('soil', '3f6f74', brush=.4, scale=1.2, paint=.32), 70, 150, 6, .5)
    bark, moss = mat('bark', '5d6a86', brush=.55, scale=1.1, paint=.35), mat('bark2', '4a5f7a', brush=.5, scale=1.3, paint=.3)
    for i in range(26):
        a, d = R(0, 6.28), R(7, 26); x, y = d * math.cos(a), d * math.sin(a)
        if y < 0 and abs(x) < 5: continue
        P.put(P.trunk((bark, moss)[i % 2], R(.45, .95), 18, 4 + i % 3, i, R(-.03, .03)), (x, y, 0), (0, 0, R(0, 360)))
    L = {k: [P.plant(k, mat(f'{k}{i}', c), i) for i, c in enumerate(cs)] for k, cs in dict(banana=('4f9f86', '3f8a7e', '66b48c'), fern=('3f8f7c', '57a884'), grass=('4b9a86', '3a7f7a', '62b096')).items()}
    for k, n, lo, hi, s in (('banana', 42, 5.2, 17, (1., 1.9)), ('fern', 50, 3.4, 16, (.8, 1.5)), ('grass', 210, 1.7, 15, (.7, 1.3))):
        for i in range(n):
            a, d = R(0, 6.28), lo + (hi - lo) * R(0, 1) ** .8; x, y = d * math.cos(a), d * math.sin(a)
            if k != 'grass' and y < -1 and abs(x) < 4.2: continue
            P.copy(L[k][i % len(L[k])], (x, y, float(P.hills(x, y, 0, .5)) * clamp((d - 3) / 6, .06, 1)), (0, 0, R(0, 360)), R(*s))
    for v in L.values(): [P.hide(o) for o in v]
    s = P.Scorpion('Mini', line=.0, simple=True); base = []
    for c, cl, lf in ((1., .5, 0), (.75, .9, 0), (1.2, .2, .1)): s.pose(None, curl=c, claws=cl, lift=lf, tail_swing=8 * c); base.append(P.hide(s.bake_small('Swarm')))
    for o in s.col.objects: P.hide(o)
    out_ = []
    for i in range(minis):
        a, d = R(0, 6.28), clear + 8.5 * R(0, 1) ** 1.05; x, y = d * math.cos(a), d * math.sin(a)
        if any(math.hypot(x - ax, y - ay) < r for ax, ay, r in avoid): continue
        k = R(.13, .23); o = P.hide(P.copy(base[i % 3], (x, y, float(P.hills(x, y, 0, .5)) * clamp((d - 3) / 6, .06, 1) - .01), (0, 0, R(0, 360)), k), False); out_.append((o, R(0, 6), o.rotation_euler[2], k))
    a, d = q.uniform(0, 6.28, beads), 5 + 24 * q.uniform(0, 1, beads) ** .8; x, y = d * np.cos(a), d * np.sin(a); z = P.hills(x, y, 0, .5) * np.clip((d - 3) / 6, .06, 1) + q.uniform(.03, .30, beads)
    P.dots('Beads', np.stack([x, y, z], -1), q.uniform(.010, .030, beads), glow('bead', '4fd0ff', 1.5)); a, d = q.uniform(0, 6.28, 160), q.uniform(1, 12, 160); fl = P.dots('Fireflies', np.stack([d * np.cos(a), np.abs(d * np.sin(a)) - 1, q.uniform(.3, 4.5, 160)], -1), q.uniform(.005, .012, 160), glow('fly', 'bfefff', 1.6))
    sh = glow('shaft', '7fb8ff', .20, alpha='shaft')
    for x, y, w, t in ((-5, 7, 2.6, 20), (-1.2, 9, 1.6, 17), (3.4, 10, 3.0, 22), (7.5, 12, 2.2, 18), (-9, 12, 3.4, 21)): P.shaft(sh, (x, y, -.5), 17, w, t)
    ink.sky('16406e', '0f2a58', '0a1638', R=300); ink.sun((46, 0, -40), .85)
    for x, y, e in ((-1.6, -1.8, 26), (1.8, -1.4, 22), (0, 2.6, 22)): ink.lamp('Floor', (x, y, .35), '3fb4ff', e)
    def swarm(t):
        for o, ph, r0, k in out_: o.rotation_euler[2] = r0 + .10 * math.sin(t * 1.4 + ph); s_ = k * (1 + .05 * math.sin(t * 3.1 + ph)); o.scale = (k, k, s_)
        fl.location.z = .12 * math.sin(t * .8); fl.location.x = .1 * math.sin(t * .5)
    return swarm

def still(t, **k):
    """Standing dead still, but alive: breath, a tiny weight shift."""
    b = math.sin(t * 2.6); d = dict(Chest=(1.5 * b, 0, 0), Head=(-1.2 * b, 0, 0), L_Shoulder=(0, -7 - b, 0), R_Shoulder=(0, 7 + b, 0), L_Elbow=(8, 0, 0), R_Elbow=(8, 0, 0)); d.update(k); return d

@shot(5.0)
def floor_wide():
    sw = jungle(260, 1.3); h = Hero(rim=.8); h.pose(None, **still(0)); cam = ink.camera(30); F = Faces((0, 'flat', 'line'), (2.4, 'left', 'line'), (3.2, 'right', 'line'), (4.0, 'flat', 'line'))
    s = P.Scorpion('Near', line=.03); s.pose(None, at=(-1.55, -5.5, -.02), turn=168, scale=.42, curl=.95, claws=.6); s2 = P.Scorpion('Near2', line=.03)
    def up(t):
        d = twos(t); sw(d); h.pose(None, **still(d, Head=(0, 0, keys(d, [(2.3, 0), (2.5, 16), (3.1, 16), (3.3, -16), (3.9, -16), (4.1, 0)])))); F.at(h, d); s.pose(None, at=(-1.55 + .1 * d, -5.5 + .16 * d, -.02), turn=168, scale=.42, curl=.95 + .06 * math.sin(d * 2), claws=.6 + .2 * math.sin(d * 3), walk=d * .9); s2.pose(None, at=(1.75, -5.1 + .05 * d, 0), turn=200, scale=.36, curl=.9 + .07 * math.sin(d * 2.4 + 1), claws=.5 + .3 * math.sin(d * 2.1))
        k = t / 5; aim(cam, add(lerp((-.35, -9.2, .95), (.1, -6.9, 1.05), ease(k)), hand(t, .012)), lerp((0, 0, 1.75), (0, 0, 1.35), ease(k)), 0, 31)
    return up

@shot(3.2)
def floor_climb():
    sw = jungle(150, .9, seed=5); h = Hero(rim=.8); cam = ink.camera(60); s = P.Scorpion('Climber', line=.03); F = Faces((0, 'flat', 'line'), (.7, 'down', 'line'), (1.7, 'down', 'dot'), (2.3, 'flat', 'wobble'))
    def up(t):
        d = twos(t); sw(d); B = still(d, Head=(keys(d, [(.6, 0), (.8, 12), (2.2, 12), (2.4, 0)]), 0, keys(d, [(.6, 0), (.8, 14), (2.2, 14), (2.4, 0)]))); h.pose(None, **B); F.at(h, d)
        z = keys(d, [(0, .86), (.5, .95), (.6, .95), (1.1, 1.04), (1.3, 1.04), (1.9, 1.13), (3.2, 1.16)]); s.pose(None, at=(.13, -.20, z), turn=0, scale=.155, curl=.9 + .1 * math.sin(d * 4), claws=.5 + .4 * math.sin(d * 5), walk=d * 2.2); s.root.rotation_euler = (math.radians(-84), math.radians(14), math.radians(180))
        aim(cam, add((-.55 + .05 * t, -4.0 + .10 * t, 1.42), hand(t, .010)), (0.02, 0, 1.37), 0, 62)
    return up

GIANT = 3.1
@shot(3.6)
def floor_giant():
    sw = jungle(150, 1.2, seed=6, avoid=((0, 6.4, 4.0),)); h = Hero(rim=.8); cam = ink.camera(26); g = P.Scorpion('Giant', line=.014); F = Faces((0, 'flat', 'line'), (1.5, 'right', 'line'), (2.2, 'fear', 'wobble')); E = [bpy.data.materials['Giant_light'].node_tree.nodes['EMIT'], bpy.data.materials['Giant_hot'].node_tree.nodes['EMIT']]; ink.lamp('Eyes', (0, 2.0, 4.0), '3fb4ff', 90); hl = P.halo(glow('aura', '2f9fe0', .55, alpha='blob'), (0, 12, 3.6), 7)
    def up(t):
        d = twos(t); sw(d); h.pose(None, **still(d, Head=(0, 0, keys(d, [(1.4, 0), (1.55, -26), (2.1, -26), (2.25, 0)])), drop=keys(d, [(2.2, 0), (2.3, .03)]))); F.at(h, d); k = ease((d - .15) / 2.0); g.pose(None, at=(0, 6.2, lerp(-2.6, .15, k)), turn=0, scale=GIANT, curl=lerp(.35, 1.02, k) + .03 * math.sin(d * 2), claws=lerp(.1, 1., ease((d - 1.2) / 1.2)), rear=lerp(0, 14, k), lift=.35 * k, tail_swing=6 * math.sin(d * 1.6)); on = 0 if d < .5 else (.5 if d < .58 or .75 < d < .84 else 1); E[0].inputs[1].default_value = 1.5 * on; E[1].inputs[1].default_value = 2.6 * on; hl.scale = (7 * k + .01,) * 3
        aim(cam, add(lerp((.5, -4.6, .95), (.1, -5.9, .50), ease(t / 3.4)), hand(t, .012), jolt(t, 2.2, .03)), lerp((0, 0, 1.6), (0, 1, 2.75), ease(t / 2.6)), 0, lerp(27, 23, ease(t / 3)))
    return up

STRIKE = 1.5            # the moment the sting stops
@shot(5.4)
def floor_catch(hold=None):          # hold=.9 freezes the sting that far through its strike
    sw = jungle(150, 1.2, seed=8, avoid=((2.6, 0, 2.2), (-.2, 0, 1.2))); h = Hero(rim=.9); cam = ink.camera(30); g = P.Scorpion('Giant', line=.018); g.root.name = 'G'; F = Faces((0, 'lock', 'line'), (STRIKE - .1, 'mad', 'grit'), (STRIKE + .9, 'lock', 'line'), (STRIKE + 1.7, 'cool', 'smirk'), (STRIKE + 2.2, 'cool', 'grin'))
    s = 1.12; H = (-1.15, 0, 0); tgt = np.array([H[0] + .47, -.13, 1.36])
    def tip(at, **k):
        g.pose(None, at=at, turn=-90, scale=s, **k); bpy.context.view_layer.update(); return np.array(g.sting.matrix_world @ __import__('mathutils').Vector((0, .66, -.26)))
    land = tgt - tip((0, 0, 0), claws=1., rear=6, strike=1.); start = np.array([land[0] + .9, 0, 0]); print('LAND', land); ring = mesh('Ring', *tube(np.stack([np.cos(np.linspace(0, 6.2832, 64)), 0 * np.linspace(0, 1, 64), np.sin(np.linspace(0, 6.2832, 64))], -1), np.full(64, .014), 6, cap=False), glow('ring', '9fe8ff', 1.3)); ring.visible_shadow = False
    q = np.random.default_rng(2); D = q.normal(size=(46, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; sp = [mesh('Spark', *blob((.055, .010, .010), (1, 1), 6, 6), bpy.data.materials['ring']) for _ in D]; L = ink.lamp('Hit', tuple(tgt + [0, -.5, 0]), 'bff4ff', 0); hl = P.halo(glow('hitglow', '7fe4ff', .8, alpha='blob'), tuple(tgt), .01)
    def up(t):
        d = twos(t); sw(d); a = d - STRIKE; wind = ease((d - .35) / (STRIKE - .55)); 
        if a < -.084: at = tuple(start + np.array([.35 * wind, 0, 0])); cu, sk = lerp(1.0, .72, wind), 0
        elif a < -1e-6: at = tuple(lerp(tuple(start), tuple(land), .55)); cu, sk = 1., .55
        else: at = tuple(land + np.array([.015 * math.sin(a * 60), 0, 0]) * math.exp(-a * 3)); cu, sk = 1., 1.
        if hold: at, cu, sk = tuple(lerp(tuple(start), tuple(land), hold)), 1., hold
        g.pose(None, at=at, turn=-90, scale=s, curl=cu, strike=sk, claws=lerp(.5, 1., wind), rear=6)
        B = still(d, Chest=(keys(d, [(0, 0), (STRIKE - .1, 0), (STRIKE, -10), (STRIKE + .5, -4)]), 0, 0), drop=keys(d, [(STRIKE - .1, .0), (STRIKE, .10), (STRIKE + .9, .05)]))
        if a > -.1 and not hold:
            for sd, x in (('L', .16), ('R', -.16)): B.update(reach(B, sd, (x, (.22 if sd == 'L' else -.16), .10), pole=(0, -1, 0), legs=True))
            B.update(reach(B, 'R', (-.13, -.60, 1.44), pole=(-.8, .2, -1))); B['R_Wrist'] = (75, 0, 0)
        if a > 1.6: B['Head'] = (0, 0, lerp(0, -52, ease((a - 1.6) / .25)))
        h.pose(None, at=H, turn=90, **B); F.at(h, d); r = out(a / .5) if a >= 0 else 0; ring.scale = (.05 + 2.6 * r, 1, .05 + 2.6 * r); ring.location = tuple(tgt); P.hide(ring, not 0 <= a < .42); k = clamp(1 - a / .6) if a >= 0 else 0; L.data.energy = 90 * k; hl.scale = (.02 + 1.3 * k,) * 3
        for o, v in zip(sp, D): P.hide(o, not 0 <= a < .5); m = 1.7 * out(a / .5) * (.5 + abs(v[0])); o.location = tuple(tgt + v * [1, .4, 1] * m); o.rotation_euler = (0, -math.atan2(v[2], v[0]), 0); o.scale = (1.8 * (1 - clamp(a / .5)) + .05,) * 3
        z = ease((t - STRIKE - .9) / 1.4); aim(cam, add(lerp((.75, -7.0, 1.25), (-.55, -3.7, 1.45), z), hand(t, .012), jolt(t, STRIKE, .16, 6)), lerp((.75, 0, 1.65), (-.72, 0, 1.46), z), lerp(-4, 2, z), lerp(27, 40, z))
    return up

# ================================================================ 2. OVER THE DEEP
def sit(t, stroke=0., **k):
    """Straddling a log, paddle across the lap."""
    s = math.sin(t * 2.4) * stroke; B = dict(Hips=(4, 2.5 * math.sin(t * 1.3), 0), Chest=(8, 0, 16 * s), Head=(0, 0, -10 * s), drop=.02); B.update({k_: v for k_, v in k.items() if k_ in ('Hips', 'Chest', 'Head', 'drop')})
    for sd, x in (('L', 1), ('R', -1)): B[f'{sd}_Hip'] = (62, -30 * x, 0); B[f'{sd}_Knee'] = (-78, 0, 0)
    a = (.24 + .05 * s, -.34, 1.02 + .12 * s); b = (-.24 + .05 * s, -.34, 1.02 - .12 * s); B.update(reach(B, 'L', a, pole=(.8, .3, -1))); B.update(reach(B, 'R', b, pole=(-.8, .3, -1))); B.update(k); return B, a, b

def raft(h, t, at, turn, stroke, pad, log, **k):
    """Puts hero, log and paddle on the water together. The log runs along the hero's facing direction."""
    bob = .035 * math.sin(t * 1.9); B, a, b = sit(t, stroke, **k); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); h.pose(None, at=(at[0], at[1], at[2] + bob - .50), turn=turn, **B)
    log.location = (at[0], at[1], at[2] + bob); log.rotation_euler = (math.radians(2 * math.sin(t * 1.3)), math.radians(1.5 * math.sin(t * 1.1)), math.radians(turn + 90)); m = [(p + q) / 2 for p, q in zip(a, b)]; pad.location = (at[0] + m[0] * c - m[1] * s, at[1] + m[0] * s + m[1] * c, at[2] + bob - .50 + m[2] - .04); tilt = math.atan2(a[2] - b[2], a[0] - b[0]); pad.rotation_euler = (0, math.radians(90) - tilt, math.radians(turn))

def seabed(edge=0., wob=1.4, deep=-30, n=(420, 170), sx=70, sy=44):
    """Bright sand that ends in a cliff. x < edge is shallow."""
    u = np.linspace(-1, 1, n[0]); x = np.sign(u) * np.abs(u) ** 1.6 * sx + edge; y = np.linspace(-sy, sy, n[1]); X, Y = np.meshgrid(x, y, indexing='ij'); e = edge + wob * (np.sin(Y * .35) + .5 * np.sin(Y * .9 + 1) + .3 * np.sin(Y * 2.1)); d = X - e; Z = -1.7 + .10 * np.sin(X * 1.1) * np.cos(Y * 1.3) + .06 * np.sin(X * 2.7 + Y); Z = np.where(d < 0, Z - .5 * np.exp(d * 1.2), -2.2 - (1 - np.exp(-np.maximum(d, 0) * .55)) * (-2.2 - deep)); return mesh('Seabed', np.stack([X, Y, Z], -1).reshape(-1, 3), ink.grid_faces(*n), P.sea_mat())

@shot(8.0)
def deep_edge():
    ink.palette('day', haze='5fe0d8', amount=0); seabed(6.0); q = np.random.default_rng(3); rk = P.sea_mat('SeaRock', '3f9f9a', '1a7f90', '06264f')
    for i in range(46): x, y = q.uniform(-26, 5), q.uniform(-14, 14); P.put(P.rock(rk, (q.uniform(.2, .8), q.uniform(.2, .7), q.uniform(.2, .55)), i, nu=12, nv=18), (x, y, -1.75))
    fish = [mesh('Fish', *blob((.16, .05, .06), (1, 1), 6, 10), bpy.data.materials.get('fish') or glow('fish', '0d5f78', 1.)) for _ in range(26)]; fp = q.uniform(-1, 1, (26, 3))
    s1 = P.surface(150, width=.23, scale=.10, strength=.6, name='Lines', line='d8fff8'); h = Hero(); lg = P.log_raft(mat('log', 'a8743f', brush=.4, scale=3, paint=.3), mat('cut', 'f0cf98')); pd = P.paddle(mat('paddle', 'c99a5c')); ink.sun((24, 30, 0)); cam = ink.camera(34)
    wm = glow('wk', 'f4fffd', 1.); wake = [mesh('Wake', *P.ink.join([tube([(math.cos(a), math.sin(a), .015) for a in np.linspace(b, b + 1.75, 24)], .013 * np.sin(np.linspace(.05, 3.09, 24)) + .001, 5) for b in (.6, 2.7, 4.7)]), wm) for _ in (0, 1)]; [setattr(w, 'visible_shadow', False) for w in wake]; F = Faces((0, 'joy', 'smile'), (4.4, 'down', 'line'), (5.6, 'wide', 'o'), (6.6, 'fear', 'wobble'))
    def up(t):
        d = twos(t); x = -8.2 + 2.35 * d if d < 5.4 else -8.2 + 2.35 * 5.4 + 1.1 * (1 - math.exp(-(d - 5.4) * 2)); st = 1. if d < 5.0 else 0.; raft(h, d, (x, 0, .10), 90, st, pd, lg, **({} if d < 4.4 else dict(Head=(keys(d, [(4.4, 0), (4.7, 34)]), 0, 0)))); F.at(h, d); P.drift(s1, t); [(setattr(w, 'location', (x - .5 * k, 0, 0)), setattr(w, 'scale', (1.35 + 1.1 * k, .35 + 1.3 * k, 1 - .9 * k)), P.hide(w, d > 5.8)) for w, k in ((w, (d * .8 + p) % 1) for w, p in zip(wake, (0, .5)))]
        for o, p in zip(fish, fp): a = t * .9 + p[2]; o.location = (-4 + p[0] * 2.2 + 1.3 * t, 3.2 + p[1] * 1.6 + .5 * math.sin(a), -1.1 + .2 * p[2]); o.rotation_euler = (0, 0, .4 * math.cos(a))
        cx = x + keys(t, [(0, 1.0), (4.5, 1.2), (6.5, .6)]); z = keys(t, [(0, 7.2), (4.2, 10.5), (6.2, 14.5), (8, 17)]); aim(cam, (cx, -.02 - z * .16, z), (cx, 0, 0), 0, 34)
    return up

def deep_sea(col=('0d4f7c', '0a3a66'), lines='4fb6d8', haze='0a2f5c'):
    n = 170; g = np.linspace(-1, 1, n); g = np.sign(g) * np.abs(g) ** 1.7 * 120; X, Y = np.meshgrid(g, g, indexing='ij'); w = lambda t: .16 * np.sin(X * .7 + t * 1.3) * np.cos(Y * .5 + t * .7) + .08 * np.sin(X * 1.9 - t * 2 + Y * .8) + .04 * np.sin(Y * 3.1 + t * 2.4); o = mesh('Sea', np.stack([X, Y, w(0)], -1).reshape(-1, 3), ink.grid_faces(n, n), mat('sea', col[0], brush=.55, scale=.8, paint=.28)); s = P.surface(200, width=.24, scale=.09, strength=.5, z=.10, name='SeaLines', line=lines, stretch=1.7)
    def up(t): o.data.vertices.foreach_set('co', np.stack([X, Y, w(t)], -1).ravel()); o.data.update(); P.drift(s, t)
    return up

@shot(4.6)
def deep_shadow():
    """Straight down. The second shadow."""
    ink.palette('deep', amount=0); mesh('Floor', [(-90, -90, -30), (90, -90, -30), (90, 90, -30), (-90, 90, -30)], [(0, 1, 2, 3)], P.sea_mat(z0=2, z1=-24)); s1 = P.surface(150, width=.20, scale=.075, strength=.30, name='Lines', line='3fa6d0'); h = Hero(); lg = P.log_raft(mat('log', 'a8743f', brush=.4, scale=3, paint=.3), mat('cut', 'f0cf98')); pd = P.paddle(mat('paddle', 'c99a5c')); ink.sun((24, 30, 0)); cam = ink.camera(34)
    arm = P.Tentacle('Under', skin='051a3c', sucker='3a8fc4', hole='030f26', R=2.3, n=80, cups=26, line=0, rim=0); F = Faces((0, 'down', 'line'), (2.6, 'fear', 'wobble')); hl = P.halo(glow('dim', '2f8fc4', .22, alpha='blob'), (0, 0, -6), 9); u = np.linspace(0, 1, 9)
    def up(t):
        d = twos(t); raft(h, d, (0, 0, .10), 90, 0, pd, lg, Head=(30, 0, 14 * math.sin(d * 1.1))); F.at(h, d); P.drift(s1, t); s = keys(d, [(0, -30), (3.8, 3.5), (4.6, 5)]); arm.bend(np.stack([-24 + s + u * 30, 5.2 * np.sin(u * 3.2 - .5 + .25 * d) - 2.2, -6.5 - .8 * np.cos(u * 4)], -1), side=1); z = lerp(9.5, 19, ease(t / 3.6)); aim(cam, (.6, -.02 - z * .10, z), (.6, 0, 0), lerp(0, 9, ease(t / 4.6)), 34)
    return up

ARM_HIT = 3.55
@shot(4.3)
def deep_arm():
    """It rains on him from a clear sky. He looks up."""
    ink.palette('storm', near=7, far=46); sea = deep_sea(('1f7f80', '155f66'), '8fe8d0'); h = Hero(rim=.9); lg = P.log_raft(mat('log', 'a8743f', brush=.4, scale=3, paint=.3, rim=.6), mat('cut', 'f0cf98')); pd = P.paddle(mat('paddle', 'c99a5c')); ink.sky('8fd8b4', '1f7a74', '0a3038', ('155a5c', '0f474c'), cover=.50); ink.sun((52, 0, 158), 1.0); cam = ink.camera(24); hl = P.halo(glow('sunny', 'e8ffd0', .85, alpha='blob'), (1.0, 60, 17), 30)
    A = P.Tentacle('Arm', skin='3f8a86', sucker='e8c8b0', hole='3a1626', R=1.55, n=84, cups=28, line=.06, rim=1.); B2 = P.Tentacle('Arm2', skin='3f8a86', sucker='e8c8b0', hole='3a1626', R=1.1, n=50, cups=18, line=.05, rim=1.); q = np.random.default_rng(4); n = 300; rp = np.stack([q.uniform(-5, 5, n), q.uniform(-3.5, 6, n), q.uniform(0, 9, n)], -1); rain = mesh('Drops', *P.ink.join([blob((.010, .010, .11), (1, 1), 4, 5) for _ in range(n)]), glow('drop', 'dffff2', 1.)); RV = np.array([v.co for v in rain.data.vertices]).reshape(n, -1, 3); rain.visible_shadow = False
    fm = mat('foam', 'e6fff4', light=.55); foam = [mesh('Foam', *blob((1, 1, .62), (1, 1), 8, 12), fm) for _ in range(40)]; fo = q.uniform(0, 1, (40, 3)); F = Faces((0, 'down', 'line'), (.9, 'flat', 'line'), (1.5, 'raise', 'line'), (2.1, 'up', 'o'), (2.9, 'fear', 'scream'))
    def up(t):
        d = twos(t); sea(d); look = keys(d, [(0, 26), (.8, 26), (1.0, 0), (1.9, 0), (2.2, -34)]); raft(h, d, (0, 0, .12), 0, 0, pd, lg, Head=(look, 0, 8 * math.sin(d * 1.4) if d < 1.8 else 0)); F.at(h, d); r = out((d - .1) / 2.2, 2); H = lerp(1, 13.5, r); sway = .7 * math.sin(d * 1.3); hit = into((d - 3.0) / (ARM_HIT - 3.0), 2) if d > 3.0 else 0; bk = ease((d - 2.5) / .5) * (1 - hit) if d > 2.5 else 0; tip = lerp((1.4 + sway, 3.6, H), (0, -1.2, .3), hit); mid = lerp((2.4, 6.6 + 1.6 * bk, H * .80), (1.0, 3.4, 6.5), hit)
        A.bend([(2.0, 7.4, -7), (2.0, 7.4, -1), (2.6, 7.4, H * .38), mid, add(lerp((2.0 + .5 * sway, 5.4, H * .97), (.3, .8, 3.8), hit), (0, 1.8 * bk, .6 * bk)), add(tip, (0, 1.2 * bk, -1.6 * (1 - hit)))]); H2 = 7.5 * out((d - 1.3) / 1.8, 2); B2.bend([(-7, 13, -5), (-7, 13, 0), (-7.6, 13, H2 * .6), (-6.6 + .4 * sway, 12.4, H2), (-5.2 + .6 * sway, 12, H2 * .86)])
        z = (rp[:, 2] - d * 9) % 9; o = np.stack([rp[:, 0], rp[:, 1], z], -1); v = RV + np.where(d > .9, 1, 0) * 0; rain.data.vertices.foreach_set('co', (RV + o[:, None]).ravel()); rain.data.update(); P.hide(rain, d < .85)
        for i, (o, w) in enumerate(zip(foam, fo)): k = (w[2] + d * 1.1) % 1; a = w[0] * 6.28; bx, by, rr = ((2.0, 7.4, 1.7) if i < 28 else (-7, 13, 1.3)); o.location = (bx + (rr + .9 * k) * math.cos(a), by + (rr + .9 * k) * math.sin(a), .1 + 1.0 * math.sin(k * 3.14) * w[1]); o.scale = (.62 * (1 - k) * (.4 + w[1]) + .02,) * 3
        aim(cam, add(lerp((-1.0, -5.0, .75), (-.55, -5.9, .55), ease(t / 3)), hand(t, .02), jolt(t, ARM_HIT, .3, 6)), lerp((.1, 0, 1.0), (.55, 2, 3.9), ease((t - .7) / 2.0)), lerp(-2, 5, ease(t / 4)), lerp(30, 21, ease((t - .6) / 2.0)))
    return up

# ================================================================ 3. THE STONE
def cave(days=5, pal='day', text=None, wet=False):
    p = dict(near=11, far=70); ink.palette(pal, **p); q = np.random.default_rng(9); sand, rk, rk2 = mat('sand', 'f3cf94', brush=.25, scale=.7, paint=.10), mat('cliff', 'e0865a', brush=.6, scale=.8, paint=.20), mat('cliff2', 'c96a50', brush=.55, scale=.9, paint=.22); P.ground(sand, 80, 130, 9, .35, 2)
    for i, (x, y, z, sx, sy, sz, e) in enumerate(((-3.6, 4.8, .8, 2.3, 2.0, 2.0, .6), (3.7, 5.0, .7, 2.4, 2.0, 1.9, .6), (0, 5.9, 2.7, 3.5, 2.2, 1.0, .6), (-8.0, 7.2, .5, 3.0, 2.2, 1.7, .7), (8.2, 7.4, .6, 3.0, 2.2, 1.9, .7), (-5.6, 2.2, .2, .9, .8, .7, .8), (5.6, 2.1, .2, 1.1, .8, .65, .8), (1.6, 7.5, 3.6, 1.9, 1.5, .8, .7))): P.put(P.rock((rk, rk2)[i in (3, 4, 7)], (sx, sy, sz), i, (e, e), .13), (x, y, z))
    P.put(mesh('Mouth', *blob((1.75, 1.3, 1.9), (.85, .85), 18, 30), mat('mouth', '4a2340', brush=.3, paint=.1)), (0, 4.6, .55)); pt, pl = mat('palm', 'b07f58', brush=.35, scale=3), mat('frond', '58b45c'); [P.put(P.palm(pt, pl, h, l, i), (x, y, 0), (0, 0, r)) for i, (x, y, h, l, r) in enumerate(((-6.4, 3.0, 4.4, 1.3, 20), (6.6, 2.4, 4.8, -1.3, -10), (-10.5, 9, 6.5, 1.2, 60), (11, 9, 6, 1.4, 150), (4.6, 9, 6.4, .8, 200)))]
    L = {k: P.hide(P.plant(k, mat('b' + k, c), 3)) for k, c in dict(banana='4fae62', fern='3f9a5a', grass='86b84f', flower='ff4f8a').items()}
    for i in range(70): k = ('grass', 'grass', 'fern', 'banana', 'flower')[i % 5]; a = q.uniform(0, 1); x = (-1 if i % 2 else 1) * (1.9 + 7 * a); y = q.uniform(2.0, 2.9) if abs(x) < 6 else q.uniform(1, 4); P.hide(P.copy(L[k], (x, y, 0), (0, 0, q.uniform(0, 360)), q.uniform(.6, 1.1)), False)
    for i in range(16): P.put(P.rock(rk2, (q.uniform(.05, .16),) * 3, 20 + i, nu=10, nv=14), (q.uniform(-4, 4), q.uniform(-1.2, 2.5), .02))
    sc = P.scratch(mat('chalk', 'fff2dc', light=.5), P.tally(days, 7), (-4.9, 2.55, 1.9), (76, 0, 8), 1.0, .018); st = P.put(P.rock(mat('stone', 'a49cb8', brush=.45, scale=2.2, paint=.28), (.62, .56, .55), 41, (.82, .82), .09), yaw(0, -.62, .52)); ink.outline(st, .02); sc.visible_shadow = False; return st

YAW = 50
def yaw(x, y, z, a=YAW): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return (x * c - y * s, x * s + y * c, z)
SKIES = dict(day=('d8f2ff', '8ed4f7', '2a86e0', ('ffffff', 'eaf4ff')), storm=('b9c6d6', '8596b0', '4c5a7c', ('9fb0c6', '8d9db6')), sunset=('ffd08a', 'ff8f6a', '7a4aa0', ('ffb08a', 'e07a80')))
def squat(d, hands, drop, lean, **k):
    B = dict(Hips=(lean * .45, 0, 0), Chest=(lean * .55, 0, 0), Head=(-lean * .5, 0, 0), drop=(0, .16 * clamp(lean / 50), -drop)); B.update({a: b for a, b in k.items() if a in ('Head', 'Chest', 'Hips')})
    for sd, x in (('L', 1), ('R', -1)): B.update(reach(B, sd, (x * .20, .02, .10), pole=(x * .35, -1, 0), legs=True)); B.update(reach(B, sd, (x * hands[0], hands[1], hands[2]), pole=(x, .35, -.6)))
    B.update(k); return B

@shot(3.4)
def stone_day1():
    st = cave(1); h = Hero(); c = P.Crab(); ink.sky(*SKIES['day']); ink.sun((46, 0, -42)); cam = ink.camera(34); F = Faces((0, 'cool', 'smirk'), (.75, 'mad', 'grit'), (1.5, 'squeeze', 'grit'), (2.5, 'tired', 'sad'))
    def up(t):
        d = twos(t); k = ease((d - .3) / .4); e = 1 if .75 < d < 2.4 else 0; j = e * .012 * math.sin(d * 60); slip = ease((d - 2.4) / .3); h.pose(None, at=(j, 0, 0), turn=YAW, **squat(d, (lerp(.30, .50, k), lerp(-.1, -.52, k), lerp(.75, .40, k) + .02 * e), .24 * k * (1 - .3 * slip), 46 * k * (1 - .3 * slip))); F.at(h, d); c.pose(None, at=(2.0, -.4, 0), turn=-40, scale=1.5, arms=.1 + .1 * math.sin(d * 3), look=(-.8, .2)); aim(cam, add((-.4 + .12 * t, -6.8, 1.45), hand(t, .012)), (.55, 0, 1.45), 0, 34)
    return up

@shot(3.4)
def stone_day40():
    st = cave(40, 'rain'); h = Hero(rim=.5); c = P.Crab(); ink.sky(*SKIES['storm']); ink.sun((40, 10, -42), .9); cam = ink.camera(34); F = Faces((0, 'mad', 'grit'), (1.0, 'squeeze', 'grit'), (2.2, 'wide', 'laugh'), (2.6, 'fear', 'o')); q = np.random.default_rng(1); n = 420; rp = np.stack([q.uniform(-9, 9, n), q.uniform(-4.5, 8, n), q.uniform(0, 9, n)], -1); rain = mesh('Rain', *P.ink.join([blob((.007, .007, .22), (1, 1), 4, 4) for _ in range(n)]), glow('rain', 'e4fff6', .9)); RV = np.array([v.co for v in rain.data.vertices]).reshape(n, -1, 3); rain.visible_shadow = False
    def up(t):
        d = twos(t); g = keys(d, [(0, 0), (.9, 0), (2.1, .20), (2.5, .22), (2.62, 0)], lambda x: x); s = .012 * math.sin(d * 60) * (d < 2.5); st.location = yaw(s, -.62, .52 + g); st.rotation_euler[0] = -.25 * g; f = ease((d - 2.6) / .2); h.pose(None, at=yaw(s, .25 * f, 0), turn=YAW, **squat(d, (.50, -.52, .40 + g), .24 - g * .7, 44 - 30 * g)); F.at(h, d); c.pose(None, at=(2.0, -.4, 0), turn=-40, scale=1.5, arms=.3 + .6 * (2.0 < d < 2.6), look=(-.8, .3)); z = (rp[:, 2] - d * 13) % 9; rain.data.vertices.foreach_set('co', (RV + np.stack([rp[:, 0] + .1 * z, rp[:, 1], z], -1)[:, None]).ravel()); rain.data.update(); aim(cam, add((-.4 + .12 * t, -6.8, 1.45), hand(t, .012), jolt(t, 2.62, .10)), (.55, 0, 1.45), 0, 34)
    return up

LIFT = 2.6
@shot(6.0)
def stone_lift():
    st = cave(66, 'sunset'); h = Hero(sleeves=False, rim=.8); c = P.Crab(); ink.sky(*SKIES['sunset']); ink.sun((62, 0, -58)); cam = ink.camera(34); F = Faces((0, 'shut', 'line'), (.6, 'lock', 'line'), (1.0, 'mad', 'grit'), (LIFT + .9, 'lock', 'line'), (LIFT + 1.7, 'cool', 'grin')); hl = P.halo(glow('low', 'ffd890', .55, alpha='blob'), (-16, 40, 7), 22); dm = mat('dust', 'ffe2b8', light=.15); q = np.random.default_rng(6); dust = [mesh('Dust', *blob((1, 1, .7), (1, 1), 8, 12), dm) for _ in range(34)]; dq = q.uniform(0, 1, (34, 3)); ck = P.scratch(mat('crack', '6a3a48'), [[(0, 0), (.5, .18), (.8, .05), (1.4, .3)], [(0, 0), (-.5, .2), (-.9, .1), (-1.5, .35)], [(0, 0), (.3, -.35), (.8, -.45), (1.1, -.8)], [(0, 0), (-.35, -.3), (-.7, -.55), (-1.2, -.6)], [(0, 0), (.05, -.5), (-.1, -.9)]], (0, -.1, .012), (0, 0, 0), 1., .016)
    top = 2.12 + .55
    def up(t):
        d = twos(t); a = d - LIFT; g = keys(d, [(0, 0), (1.0, 0), (1.9, .34), (2.3, .40), (LIFT - .085, .30)]) if a < -1e-6 else 0; s = .010 * math.sin(d * 60) * (1.0 < d < LIFT + 1.1)
        tn = YAW if a < -1e-6 else lerp(YAW, 8, out(a * 5))
        if a < -1e-6: st.location = yaw(s, -.62, .52 + g); B = squat(d, (.50, -.52, .40 + g), .24 - g * .45, 44 - 40 * g)
        else:
            k = 1 + .05 * (settle(a, 2.4, 5) - 1); z = top * k; st.location = (s, -.02, z); b = .10 * math.exp(-a * 5) + .012 * math.sin(d * 2.6); B = squat(d, (.66, -.24, z - .26), b, 0, Head=(-6 + 5 * math.exp(-a * 3), 0, 0))
        h.pose(None, at=(s, 0, 0), turn=tn, **B); F.at(h, d); c.pose(None, at=(2.0, -.4, 0), turn=-40, scale=1.5, arms=clamp(a * 6) if a > .3 else .15, look=(-.8, .9 if a > 0 else .2), hop=.22 * abs(math.sin((d - LIFT) * 9)) if .5 < a < 1.9 else 0); P.hide(ck, a < 0)
        for i, (o, w) in enumerate(zip(dust, dq)): k = clamp(a / (.7 + .5 * w[2])) if a >= 0 else 0; an = w[0] * 6.28; r = .4 + 2.4 * out(k); o.location = (r * math.cos(an), -.1 + r * .6 * math.sin(an), .08 + .35 * w[1] * out(k)); o.scale = (.34 * (1 - k) * (.4 + w[1]) + .001,) * 3; P.hide(o, a < 0 or k >= 1)
        z = ease((t - LIFT - .1) / .5); y = ease((t - LIFT - 1.2) / 1.6); aim(cam, add(lerp(lerp((-.4, -6.8, 1.45), (-.7, -7.4, .85), z), (-.45, -5.4, 1.35), y), hand(t, .012), jolt(t, LIFT, .20, 5)), lerp(lerp((.55, 0, 1.45), (.35, 0, 1.85), z), (.0, 0, 2.05), y), lerp(0, -3, z), 34)
    return up

# ================================================================ HOST (transparent, to lay over anything)
def host_set(lens=78):
    ink.palette('day', amount=0); bpy.context.scene.render.film_transparent = True; ink.sun((46, 0, -38)); cam = ink.camera(lens); aim(cam, (0, -6.4, 1.35), (0, 0, 1.13), 0, lens); return Hero(), cam
TALK = ['talk1', 'line', 'talk2', 'talk3', 'smile', 'talk1', 'talk2', 'line', 'talk3', 'talk1', 'smirk', 'talk2']
def gab(d, on=True): return TALK[int(d * 12) * 7 % 12] if on else 'grin'
def nod(d): return dict(Head=(4 * math.sin(d * 5.1) + 2 * math.sin(d * 8.3), 3 * math.sin(d * 2.7), 7 * math.sin(d * 1.9)), Chest=(2 * math.sin(d * 2.6), 1.5 * math.sin(d * 1.6), 3 * math.sin(d * 1.9)))

@shot(4.0, alpha=True, res=(1080, 1080))
def host_talk():
    h, cam = host_set()
    def up(t):
        d = twos(t); B = nod(d); a, b = .5 + .5 * math.sin(d * 3.3), .5 + .5 * math.sin(d * 2.7 + 2); B.update(reach(B, 'L', (.34 + .08 * a, -.30, .92 + .22 * a), pole=(1, .3, -1))); B.update(reach(B, 'R', (-.34 - .08 * b, -.30, .92 + .20 * b), pole=(-1, .3, -1))); B['L_Wrist'] = (20, -30, 0); B['R_Wrist'] = (20, 30, 0); h.pose(None, **B); h.face(None, 'shut' if (d % 2.2) < .09 else ('open' if 1 < d < 2.2 else 'cool'), gab(d))
    return up
@shot(3.0, alpha=True, res=(1080, 1080))
def host_point():
    h, cam = host_set()
    def up(t):
        d = twos(t); B = nod(d); k = settle(d, 2., 7); B['Head'] = add(B['Head'], (0, 0, -22 * k)); B.update(reach(B, 'R', (-.62 * k - .1, -.30, 1.22 + .02 * math.sin(d * 6)), pole=(-.3, .3, -1))); B.update(reach(B, 'L', (.27, -.10, .80), pole=(1, .6, 0))); B['R_Wrist'] = (0, 80, 0); h.pose(None, **B); h.face(None, 'left' if d < 1.4 else 'cool', gab(d))
    return up
@shot(2.4, alpha=True, res=(1080, 1080))
def host_shrug():
    h, cam = host_set()
    def up(t):
        d = twos(t); k = settle(d - .1, 2., 6) * (1 - ease((d - 1.7) / .4)); B = nod(d * .5); B['Head'] = (0, 12 * k, 0)
        for sd, x in (('L', 1), ('R', -1)): B.update(reach(B, sd, (x * lerp(.30, .58, k), lerp(-.05, -.28, k), lerp(.66, 1.06, k)), pole=(x * .5, .4, -1))); B[f'{sd}_Wrist'] = (30 * k, -x * 70 * k, 0)
        h.pose(None, **B); h.face(None, 'raise', 'line' if d < 1.5 else 'smirk')
    return up
@shot(3.0, alpha=True, res=(1080, 1080))
def host_shock():
    h, cam = host_set()
    def up(t):
        d = twos(t); k = settle(d - .15, 3, 6) if d > .15 else 0; B = nod(d * .3); B['drop'] = -.05 * k
        for sd, x in (('L', 1), ('R', -1)): B.update(reach(B, sd, (x * lerp(.29, .42, k), lerp(-.05, -.26, k), lerp(.66, 1.36, k)), pole=(x, .3, -1)))
        h.pose(None, **B); h.face(None, 'cool' if d < .15 else ('wide' if d < 1.6 else 'joy'), 'line' if d < .15 else ('scream' if d < 1.6 else 'laugh'))
    return up
@shot(2.0, alpha=True, res=(1080, 1080))
def host_cool():
    h, cam = host_set()
    def up(t):
        d = twos(t); B = nod(d * .6); B.update(reach(B, 'L', (-.13, -.24, .98), pole=(1, .1, -.6))); B.update(reach(B, 'R', (.13, -.29, 1.03), pole=(-1, .1, -.6))); h.pose(None, **B); h.face(None, 'shut' if .9 < d < 1. else 'cool', 'grin')
    return up

# ================================================================ render
def build(name, w=1920, h=1080, samples=10):
    s = SHOTS[name]; w0, h0 = s.get('res', (1920, 1080)); S = ink.scene(int(w0 * w / 1920), int(h0 * h / 1080), samples, FPS); up = s['fn'](); ink.quiet(); S.frame_start = 1; S.frame_end = round(s['sec'] * FPS); return S, up, s

def peel(k, pal):
    """The look, one layer at a time: 0 clay, 1 two tones, 2 ink line, 3 one color family + haze, 4 the glow."""
    neutral = dict(sun='ffffff', shade='8f8fae', key='000000', rim='000000', amount=0)
    if k == 0: ink.palette('day', **dict(neutral, shade='4c4c52', sun='d6d6da'))
    elif k < 3: ink.palette('day', **neutral)
    else: ink.palette(pal)
    ink.stage(clay=k == 0, tones=k > 0, ink=k > 1); lamp = {}
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'POINT': o.hide_render = k < 4
        if o.type != 'MESH' or not o.data.materials: continue
        ms = [m for m in o.data.materials if m]; g = [m for m in ms if 'EMIT' in m.node_tree.nodes]
        if g and len(g) == len(ms) and o.name.split('.')[0] in ('Beads', 'Fireflies', 'Shaft', 'Halo', 'Ring', 'Spark', 'Drops', 'Rain'): o.hide_render = k < 4
        if o.name == 'Sky' and k < 3:
            m = ink.glow('flat_sky', 'b9b9c0' if k == 0 else 'dfe3f2'); o.data.materials.clear(); o.data.materials.append(m)
    for m in bpy.data.materials:
        e = m.node_tree and m.node_tree.nodes.get('EMIT')
        if e and k < 4 and m.name.split('_')[-1] in ('light', 'hot'): e.inputs[1].default_value = .55 if k else .3; k or setattr(e.inputs[0], 'default_value', (.36, .36, .38, 1))

def main(a):
    mode, names = a[0], a[1].split(',') if a[1] != 'all' else list(SHOTS); outd = os.environ.get('OUT', os.path.join(os.getcwd(), 'render')); part = [int(x) for x in os.environ.get('PART', '0/1').split('/')]
    W, H, N, step = dict(stills=(960, 540, 6, 1), draft=(640, 360, 4, 2), final=(1920, 1080, 12, 1), view=(1920, 1080, 8, 1), twos=(1920, 1080, 12, 2), stages=(1920, 1080, 12, 1))[mode]
    N = int(os.environ.get('SAMPLES', N))
    if os.environ.get('SIZE'): W, H = [int(x) for x in os.environ['SIZE'].split('x')]
    if mode == 'stages':
        n, f = names[0], int(a[2])
        for k in range(5):
            S, up, s = build(n, W, H, N); pal = S['palette']; ink.gpu(); S.frame_set(f); up((f - 1) / FPS); peel(k, pal); ink.quiet(); d = os.path.join(outd, 'stages', n); os.makedirs(d, exist_ok=True); S.render.filepath = os.path.join(d, f'{k}.png'); bpy.ops.render.render(write_still=True)
        return
    for n in names:
        S, up, s = build(n, W, H, N)
        if mode == 'view':
            bpy.app.handlers.frame_change_pre.append(lambda sc, *_: up((sc.frame_current - 1) / FPS)); S.frame_set(1); return
        ink.gpu(); fr = [int(x) for x in a[2].split(',')] if len(a) > 2 else list(range(1, S.frame_end + 1, step)); fr = fr[part[0]::part[1]]; d = os.path.join(outd, mode, n); os.makedirs(d, exist_ok=True); t0 = time.time(); k = 0
        for f in fr:
            fp = os.path.join(d, f'{f:04d}.png')
            if os.path.exists(fp) and mode != 'stills': continue
            S.frame_set(f); up((f - 1) / FPS); S.render.image_settings.color_mode = 'RGBA' if s.get('alpha') else 'RGB'; S.render.filepath = fp; bpy.ops.render.render(write_still=True); k += 1
        print(f'DONE {n}: {k} frames, {(time.time() - t0) / max(k, 1):.2f} s each', flush=True)
if __name__ == '__main__': main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
