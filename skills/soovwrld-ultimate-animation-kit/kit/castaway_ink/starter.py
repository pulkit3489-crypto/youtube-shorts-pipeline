"""Castaway Ink starter: copy this file and make it yours.

A normal person (a pizza guy), a place nobody comes back from (a volcano), a number (5 years).

    blender -b --python-exit-code 1 -P starter.py -- stills volcano 1,60,110      test pictures
    blender -b --python-exit-code 1 -P starter.py -- draft  volcano               small, every 2nd frame
    blender -b --python-exit-code 1 -P starter.py -- final  volcano               1920 x 1080

The five things you change are marked 1 to 5.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import ink, props as P, scenes
from ink import mat, glow, mesh, blob, tube, aim, outline
from hero import Hero, reach
from scenes import shot, ease, lerp, keys, settle, twos, hand, add, still, clamp, Faces

# 1. THE COLOR FAMILY. sun and shade tint everything, haze is what far away turns into.
ink.PALETTES['lava'] = dict(key='b06a58', sun='ffb27a', shade='6a2440', haze='a8321e', near=6, far=34, amount=.86, ink='14060c', rim='ffc45e', face='ffeada')


def pizza_guy():
    """2. THE HERO. Colors are arguments. Anything else is one h.add(...) on a bone."""
    skin = 'f0bd94'
    h = Hero('Pizza', hoodie='159a94', lining='fff1d6', skin=skin, mask=skin, pants='3a3560', shoes='fff1d6', sole='ffd257',
             hair=((0, '2a1420'), (.2, '5b2f2a'), (.6, '7d4632'), (.85, 'b9754a')), logo=False, sleeves=False, cap=True, rim=.8)
    teal, cream = mat('cap', '159a94', rim=.8, key=1.), mat('cream', 'fff1d6', key=1.)
    v, f = blob((.42, .40, .27), (.85, .8), 16, 36, lat=(0, 90), c=(0, .01, 1.79)); h.add('cap', v, f, cream, 'Head', w=1.1)
    v, f = blob((.33, .24, .024), (.6, .9), 8, 28, c=(0, -.42, 1.80)); h.add('brim', v, f, teal, 'Head')
    return h


def slice_of_pizza():
    """A prop: a few shapes, two colors, one ink line."""
    crust, cheese, dot = mat('crust', 'd98a45', key=1.), mat('cheese', 'ffd257', key=1., light=.25), mat('pepperoni', 'c8322b', key=1.)
    tri = lambda k, z: [(-.17 * k, .0, z), (.17 * k, .0, z), (0, -.40 * k, z)]
    o = mesh('Slice', tri(1, 0) + tri(1, .03), [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], cheese, smooth=False); outline(o, .014)
    parts = [mesh('Crust', *tube([(-.18, .01, .018), (0, .035, .02), (.18, .01, .018)], [.034, .04, .034], 12), crust)]
    outline(parts[0], .014)
    parts += [mesh('Dot', *blob((.036, .036, .012), (.4, 1), 6, 14, c=c), dot) for c in ((-.06, -.08, .034), (.065, -.11, .034), (0, -.22, .034))]
    for p in parts: p.parent = o
    o.rotation_mode = 'XYZ'
    return o


def volcano_set():
    """3. THE PLACE. Big dark shapes, haze between them, one thing that glows."""
    ink.palette('lava')
    q = np.random.default_rng(3)
    wall, wall2, stone = mat('wall', '8a5a68', brush=.6, scale=.5, paint=.24), mat('wall2', '6d4560', brush=.6, scale=.6, paint=.24), mat('stone', '9a7480', brush=.5, scale=1.4, paint=.2)
    for i in range(16):                                                    # the crater wall, two rings deep
        a = math.radians(-20 + 220 * i / 15); d = 13 + 7 * (i % 2)
        P.put(P.rock((wall, wall2)[i % 2], (4.2, 3.4, q.uniform(7, 11)), i, (.8, .8), .18), (d * math.cos(a), d * math.sin(a), 1.5))
    for i, (x, y, s) in enumerate(((-3.6, 3.2, .8), (4.0, 4.4, 1.0), (-6.5, 7.5, 1.3), (2.2, 8.5, 1.1), (6.8, 1.2, .6), (-5.2, -.4, .5))):
        P.put(P.rock(stone, (s, s, .55 * s + .3), 30 + i, (.75, .75), .16), (x, y, -1.0))
    P.put(P.rock(stone, (1.35, 1.2, 1.1), 7, (.35, .8), .07, 30, 50), (0, 0, -1.12))   # the last safe rock
    mesh('Lava', [(-60, -60, -1.05), (60, -60, -1.05), (60, 60, -1.05), (-60, 60, -1.05)], [(0, 1, 2, 3)], glow('lava', 'ff5a1c', .95))
    lines = P.surface(120, line='ffd35a', width=.34, scale=.10, strength=.9, z=-1.03, name='LavaLines')
    ink.sky('ffb45a', 'e2492c', '5a1430', R=300)
    ink.sun((38, 8, -30), .9)
    ray = glow('ray', 'ff9a4a', .30, alpha='shaft')
    for i in range(4): P.shaft(ray, (-5 + 3.4 * i, 9 + i % 2 * 2, 8), 15, 2.4, 12)
    n = 90; P.dots('Embers', np.stack([q.uniform(-7, 7, n), q.uniform(-2, 10, n), q.uniform(0, 7, n)], -1), .016, glow('ember', 'ffe08a', 1.6))
    P.halo(glow('heat', 'ff7a2a', .5, alpha='blob'), (0, 11, .2), 9)
    return lines


@shot(5.0)
def volcano():
    """4. THE SHOT. Build once, then return update(t). People on twos, camera on ones."""
    cam = ink.camera(30); lines = volcano_set()
    h, pie = pizza_guy(), slice_of_pizza()
    # somebody else lives here
    dark, lid = mat('beast', '3a1628', brush=.5, scale=.6, paint=.2, rim=.9), glow('eye', 'ffe27a', 1.5)
    beast = P.put(P.rock(dark, (3.4, 2.4, 2.9), 77, (.8, .8), .12, 40, 60), (0, 8.2, -4)); outline(beast, .05)
    eyes = [mesh('Eye', *blob((.58, .16, .46), (1, 1), 14, 28), lid) for _ in 'LR']
    pup = [mesh('Pupil', *blob((.11, .06, .38), (1, 1), 12, 18), mat('pupil' + s, '16060c')) for s in 'LR']
    # 5. THE ACTING. (time, eyes, mouth): faces snap, they never slide.
    face = Faces((0, 'cool', 'smile'), (1.9, 'right', 'line'), (2.5, 'wide', 'o'), (3.1, 'left', 'wobble'), (3.6, 'raise', 'smirk'))

    def update(t):
        d = twos(t); P.drift(lines, t * 3)
        up = ease((d - 1.2) / .9); offer = settle(d - 3.5, 2.2, 6)
        beast.location[2] = lerp(-4.2, .75, up)
        blink = 1 if d > 1.75 else .02
        for e, p, x in zip(eyes, pup, (-1, 1)):
            e.location = (x * 1.62, 5.62, beast.location[2] + .95); e.scale = (1, 1, blink); p.location = (x * 1.62 + .10 * math.sin(d * 2), 5.46, beast.location[2] + .95); p.scale = (1, 1, blink)
        B = still(d, Head=(0, 0, keys(d, [(1.8, 0), (1.95, -24), (3.0, -24), (3.15, 0)])), drop=keys(d, [(2.4, 0), (2.5, .05), (3.4, .03)]))
        a = lerp((-.30, -.34, 1.02), (-.60, -.04, 1.70), offer)
        B.update(reach(B, 'R', a, pole=(-1, .3, -.6)))
        B.update(reach(B, 'L', (.30, -.12, .80), pole=(1, .5, 0)))
        h.pose(None, **B); face.at(h, d)
        pie.location = (a[0] + .02, a[1] - .06, a[2] + .02); pie.rotation_euler = (math.radians(lerp(8, 24, offer)), 0, math.radians(-10))
        z = ease(t / 4.6)
        aim(cam, add(lerp((.9, -9.5, 1.1), (.25, -4.9, 1.15), z), hand(t, .012)), lerp((0, 0, 1.9), (0, 0, 1.55), z), 0, 30)
    return update


if __name__ == '__main__': scenes.main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
