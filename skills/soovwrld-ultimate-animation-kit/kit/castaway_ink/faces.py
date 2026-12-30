"""Paints the expression sheets: 16 pairs of eyes and 16 mouths, mixed freely."""
import math, os
try: from PIL import Image, ImageDraw
except ImportError: pass          # Blender only needs the two name lists; the pictures are already painted
C = 512; K = 3; S = C * K
INK = (20, 14, 30, 255); WHITE = (250, 250, 255, 255); BLUE = (58, 160, 240, 255); PUP = (14, 12, 26, 255); RED = (200, 40, 80, 255)
def cell(): im = Image.new('RGBA', (S, S), (20, 14, 30, 0)); return im, ImageDraw.Draw(im)
def P(*a): return [tuple(v * K for v in p) for p in a]
def line(d, pts, w, c=INK):
    pts = P(*pts); d.line(pts, fill=c, width=int(w * K), joint='curve'); r = w * K / 2
    for x, y in (pts[0], pts[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=c)
def arc(cx, cy, rx, ry, a0, a1, n=28): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def eye(im, cx, cy, rx, ry, lid=0., slope=0., iris=.62, look=(0, 0), pup=.5, low=0.):
    """lid 0 open .. 1 shut; slope tilts the lid (angry +, sad -)"""
    e = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(e)
    box = lambda x, y, a, b: tuple(v * K for v in (x - a, y - b, x + a, y + b))
    d.ellipse(box(cx, cy, rx, ry), fill=WHITE)
    ix, iy = cx + look[0] * rx * .42, cy + look[1] * ry * .42; r = iris * rx
    d.ellipse(box(ix, iy, r, r * 1.12), fill=BLUE if iris > .3 else PUP); d.ellipse(box(ix, iy, r * pup, r * pup * 1.2), fill=PUP)
    if iris > .3: d.ellipse(box(ix - r * .34, iy - r * .42, r * .24, r * .24), fill=WHITE)
    m = Image.new('L', im.size, 0); md = ImageDraw.Draw(m); md.ellipse(box(cx, cy, rx, ry), fill=255)
    side = 1 if cx > C / 2 else -1
    y0 = cy - ry + 2 * ry * lid; yl, yr = y0 + slope * side * -1 * rx, y0 + slope * side * rx * 1
    yl, yr = y0 - slope * side * rx, y0 + slope * side * rx
    if lid > 0: md.polygon(P((cx - rx * 1.3, 0), (cx + rx * 1.3, 0), (cx + rx * 1.3, yr), (cx - rx * 1.3, yl)), fill=0)
    if low: md.rectangle(P((cx - rx * 1.3, cy + ry - 2 * ry * low), (cx + rx * 1.3, C))[0] + P((cx + rx * 1.3, C))[0], fill=0)
    im.paste(e, (0, 0), Image.composite(e.getchannel('A'), Image.new('L', im.size, 0), m))
    d = ImageDraw.Draw(im)
    if lid > 0: line(d, [(cx - rx * 1.16, yl), (cx + rx * 1.16, yr)], 15)
    else: line(d, arc(cx, cy, rx, ry, 180, 360), 13)
    d.arc(box(cx, cy, rx, ry), 20, 160, fill=INK, width=int(6 * K))
    return y0
X = (150, 362); Y = 285
def eyes(k):
    im, d = cell(); s = (-1, 1)
    def brow(dy=0, tilt=0, w=16, L=62):
        for sx, x in zip(s, X): line(d, [(x - L, Y - 118 + dy - tilt * sx * L / 60 * -1 * -1), (x, Y - 128 + dy), (x + L, Y - 118 + dy + tilt * sx * L / 60 * -1 * -1 * 1)], w) if not tilt else line(d, [(x - sx * L, Y - 118 + dy + tilt), (x + sx * L, Y - 118 + dy - tilt)], w)
    if k == 'cool':   [eye(im, x, Y, 66, 74, .42, .06, look=(.2, .1)) for x in X]; brow(38, 0)
    if k == 'flat':   [eye(im, x, Y, 66, 74, .5, 0, look=(0, .12)) for x in X]; brow(40, 0)
    if k == 'open':   [eye(im, x, Y, 64, 80, .1, 0) for x in X]; brow(0)
    if k == 'wide':   [eye(im, x, Y, 80, 96, 0, 0, iris=.2) for x in X]; brow(-40, -12)
    if k == 'fear':   [eye(im, x, Y + 6, 84, 100, 0, 0, iris=.14, look=(0, -.1)) for x in X]; brow(-34, -30)
    if k == 'mad':    [eye(im, x, Y, 70, 78, .36, -.42, look=(0, .1)) for x in X]; brow(48, 34, 20)
    if k == 'shut':   [line(d, arc(x, Y - 10, 62, 34, 15, 165), 14) for x in X]; brow(12)
    if k == 'joy':    [line(d, arc(x, Y + 32, 60, 56, 195, 345), 16) for x in X]; brow(-10)
    if k == 'squeeze':
        for sx, x in zip(s, X): line(d, [(x + sx * 56, Y - 48), (x - sx * 48, Y), (x + sx * 56, Y + 48)], 17)
        brow(40, 36, 20)
    if k == 'up':     [eye(im, x, Y, 72, 88, .02, 0, iris=.5, look=(0, -.9)) for x in X]; brow(-30, -6)
    if k == 'left':   [eye(im, x, Y, 66, 78, .3, 0, look=(-1., 0)) for x in X]; brow(16)
    if k == 'right':  [eye(im, x, Y, 66, 78, .3, 0, look=(1., 0)) for x in X]; brow(16)
    if k == 'down':   [eye(im, x, Y, 68, 80, .36, 0, look=(0, .8)) for x in X]; brow(22, -6)
    if k == 'tired':  [eye(im, x, Y, 66, 74, .58, .22, look=(0, .3)) for x in X]; brow(34, -20)
    if k == 'lock':   [eye(im, x, Y, 70, 72, .40, -.2, iris=.5, look=(0, .0)) for x in X]; brow(44, 16, 20)
    if k == 'raise':
        eye(im, X[0], Y, 66, 74, .5, 0); eye(im, X[1], Y, 68, 80, .16, 0); line(d, [(X[0] - 60, Y - 70), (X[0] + 60, Y - 70)], 16); line(d, arc(X[1], Y - 96, 66, 46, 200, 340), 16)
    return im
def mouth(k):
    im, d = cell(); c = C / 2; y = 256
    def fangs(w=112, h=66, n=5, open_=(20, 14, 30, 255)):
        top = [(c - w + 2 * w * i / 40, y - 34 + 26 * math.sin(math.pi * i / 40)) for i in range(41)]
        bot = [(c - w + 2 * w * i / 40, y - 34 + (h + 34) * math.sin(math.pi * i / 40) ** .8) for i in range(41)]
        d.polygon(P(*top, *bot[::-1]), fill=WHITE); q = []
        for i in range(2 * n + 1):
            t = i / (2 * n); a = top[int(t * 40)]; b = bot[int(t * 40)]; q.append(a if i % 2 == 0 else (b[0], b[1] - 5))
        line(d, q, 8); line(d, top, 11); line(d, bot, 11); line(d, [(c - w - 12, y - 44), (c - w + 8, y - 28)], 11); line(d, [(c + w + 12, y - 44), (c + w - 8, y - 28)], 11)
    def hole(w, h, dy=0):
        d.ellipse(tuple(v * K for v in (c - w, y - h + dy, c + w, y + h + dy)), fill=INK); d.ellipse(tuple(v * K for v in (c - w * .6, y + h * .25 + dy, c + w * .6, y + h * .85 + dy)), fill=RED)
    if k == 'grin': fangs()
    if k == 'big': fangs(136, 96, 6)
    if k == 'line': line(d, [(c - 52, y), (c + 52, y)], 12)
    if k == 'smirk': line(d, [(c - 60, y + 6), (c - 10, y + 12), (c + 44, y - 2), (c + 72, y - 26)], 12)
    if k == 'sad': line(d, arc(c, y + 46, 62, 44, 205, 335), 12)
    if k == 'o': hole(26, 32)
    if k == 'scream': hole(66, 80)
    if k == 'talk1': hole(50, 30)
    if k == 'talk2': hole(38, 46)
    if k == 'talk3': hole(62, 18)
    if k == 'wobble': line(d, [(c - 84 + 168 * i / 48, y + 14 * math.sin(i / 48 * math.pi * 6)) for i in range(49)], 12)
    if k == 'grit':
        d.rounded_rectangle(tuple(v * K for v in (c - 92, y - 36, c + 92, y + 36)), 24 * K, fill=WHITE, outline=INK, width=11 * K)
        line(d, [(c - 88, y), (c + 88, y)], 7); [line(d, [(c + q, y - 32), (c + q, y + 32)], 7) for q in (-56, -19, 19, 56)]
    if k == 'smile': line(d, arc(c, y - 34, 78, 54, 20, 160), 12)
    if k == 'dot': line(d, [(c - 14, y), (c + 14, y)], 13)
    if k == 'laugh':
        q = arc(c, y - 26, 84, 88, 0, 180); d.polygon(P(*q), fill=INK); d.ellipse(tuple(v * K for v in (c - 44, y + 14, c + 44, y + 56)), fill=RED); line(d, q + [q[0]], 11)
    return im
EYES = ['cool', 'flat', 'open', 'wide', 'fear', 'mad', 'shut', 'joy', 'squeeze', 'up', 'left', 'right', 'down', 'tired', 'lock', 'raise']
MOUTHS = ['grin', 'big', 'line', 'smirk', 'sad', 'o', 'scream', 'talk1', 'talk2', 'talk3', 'wobble', 'grit', 'smile', 'dot', 'laugh', 'none']
def sheets(folder):
    for name, L, f in (('eyes', EYES, eyes), ('mouths', MOUTHS, mouth)):
        W = Image.new('RGBA', (C * 4, C * 4), (20, 14, 30, 0))
        for i, k in enumerate(L): W.paste(f(k).resize((C, C), Image.LANCZOS), (i % 4 * C, i // 4 * C))
        W.save(os.path.join(folder, name + '.png'))
if __name__ == '__main__': sheets(os.path.dirname(os.path.abspath(__file__)))
