"""The way to the shops as one walkable place: the covered walkway along both streets, the shops' own staircase between shops 12 and 13, the 3 m passage on the first floor, and 36 numbered gates.
Everything is written in site coordinates (see estate.py) and moved by OX, OY. Level 0 is the street, level 1 the passage."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, flats, bpy
from kit import *
from shopfit import Fit
import shops
OX, OY = 24.0, 41.5; CZ = 2.945; FS, FE = 10.0, 14.65; Px, Py = shops.Px, shops.Py       # shop fronts on the ground; edges of the passage
SX0, SX1, LX, SY0, SYM, SY1 = 6.30, 11.55, 8.35, -6.99, -5.445, -3.90                   # stairwell: back, top step, landing edge; far side, middle, near side
for n in shops.SHOPS: MATS[f"pic{n}"] = (None, "#8d8174", .9, 0, 1, 0)
GLYPH = {}
def glyphs(t):
    """A word as flat faces, one unit high, centred, from Blender's own lettering."""
    if t not in GLYPH:
        c = bpy.data.curves.new("t", "FONT"); c.body = t; c.align_x = "CENTER"; c.align_y = "CENTER"; c.resolution_u = 2; c.extrude = .02; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); GLYPH[t] = [[tuple(m.vertices[i].co) for i in p.vertices] for p in m.polygons if p.normal.z > -.5]; bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    return GLYPH[t]
class Mall(Fit, flats.Flat):
    def __init__(s, lv):
        super().__init__(f"M{lv}"); s.lv = lv; s.spots = []; s.blocks = []; s.zones = []; s.gates = []; s.holes = []; s.free = []; s.ceil = []; s.size = (42.6, 56.2); s.level0 = lv
    L = staticmethod(lambda x, y: (x + OX, y + OY))
    def bx(s, M, x0, y0, x1, y1, z0, z1, m, e=.004): M.home(); a, b = sorted((x0, x1)); c, d = sorted((y0, y1)); M.cbox(a + OX, c + OY, b + OX, d + OY, z0, z1, m, "a", e)
    def flr(s, x0, y0, x1, y1, m): s.floor(x0 + OX, y0 + OY, x1 + OX, y1 + OY, m)
    def wl(s, x0, y0, x1, y1, m="beige", z0=0, z1=3.2, plan=True): s.int.home(); r = (min(x0, x1) + OX, min(y0, y1) + OY, max(x0, x1) + OX, max(y0, y1) + OY); s.int.box(*r, z0, z1, m, "b"); s.p.walls.append([round(q, 3) for q in r]) if plan else None
    def at(s, name, x, y, rot=0, *a, **k): getattr(s, name)(x + OX, y + OY, *(() if name == "plant" else (rot,)), *a, **k)
    def text(s, t, x, y, rot, z, size, m="brass", off=.004):
        """Raised letters on a wall; rot as for furniture (0 looks towards +y of the plan)."""
        F = s.furn.at(x + OX, y + OY, rot); [F.face([(p[0]*size, -off - p[2]*size*.6, z + p[1]*size) for p in f], m) for f in glyphs(t)]; F.home()
    def ceiling(s, x0, y0, x1, y1): s.ceil.append((x0 + OX, y0 + OY, x1 + OX, y1 + OY))
    def lamp(s, x, y, p=.8): s.spots.append((x + OX, y + OY, p))
    # ---- one shop front with its gate
    def front(s, n, side, c, a, b, stub=1.3):
        """n: shop number; the front runs from a to b on the line c and faces +y ('s') or +x ('e')."""
        q = (lambda p0, w0, p1, w1: (p0, c + w0, p1, c + w1)) if side == "s" else (lambda p0, w0, p1, w1: (c + w0, p0, c + w1, p1)); rot = 0 if side == "s" else 90; W = b - a; E = s.ext; pt = lambda p, w: (p, c + w) if side == "s" else (c + w, p)
        bar = lambda p0, p1, z0, z1, t=.035, m="frame", w=0: s.bx(E, *q(p0, w - t, p1, w + t), z0, z1, m, .003)
        T = 3.07 if not s.lv else 3.2
        for p0, p1 in ((a + .001, a + .16), (b - .16, b - .001)): s.wl(*q(p0, -.06, p1, .08), z1=T)
        s.wl(*q(a + .16, -.06, b - .16, .06), z0=2.72, z1=T, plan=False); s.bx(E, *q(a + .10, .06, b - .10, .11), 2.73, 3.0, "black"); m = (a + b)/2; X, Y = pt(m, .11); s.text(str(n), X, Y, rot, 2.836, .135, "paper")
        r = q(a + .16, -.05, b - .16, .05); s.p.win.append([round(v, 2) for v in (r[0] + OX, r[1] + OY, r[2] + OX, r[3] + OY)] + ["shop"]); a, b = a + .16, b - .16
        bar(a, b, 2.67, 2.72, .045); bar(a, a + .05, 0, 2.72, .045); bar(b - .05, b, 0, 2.72, .045); d = min(1.7 if W > 3.6 else 1.0, b - a - .3); d0, d1 = m - d/2, m + d/2; bar(a, d0, 0, .09, .045); bar(d1, b, 0, .09, .045); bar(a, b, 2.20, 2.25, .035); [bar(x - .03, x + .03, 0, 2.72, .045) for x in (d0, d1)]
        s.glass.home(); G = lambda p0, p1, z0, z1: s.glass.face([(x + OX, -(y + OY), z) for (x, y), z in ((pt(p0, 0), z0), (pt(p1, 0), z0), (pt(p1, 0), z1), (pt(p0, 0), z1))], "glass")
        for p, t in ((a, d0), (d1, b)):
            if t - p > .1: k = max(1, round((t - p)/1.3)); [bar(p + (t - p)*i/k - .02, p + (t - p)*i/k + .02, 0, 2.72) for i in range(1, k)]; G(p, t, .09, 2.20)
        G(a, b, 2.25, 2.67); leaves = 2 if d > 1.3 else 1
        for i in range(leaves):
            l0, l1 = d0 + .035 + (d - .07)*i/leaves, d0 + .035 + (d - .07)*(i + 1)/leaves; [bar(x0, x1, .02, 2.18, .018) for x0, x1 in ((l0, l0 + .05), (l1 - .05, l1))]; [bar(l0, l1, z0, z1, .018) for z0, z1 in ((.02, .12), (2.12, 2.18))]; G(l0 + .05, l1 - .05, .12, 2.12); h = l1 - .09 if i == 0 else l0 + .09
            for w in (.05,): P = lambda z, w: Vector((pt(h, w)[0] + OX, -(pt(h, w)[1] + OY), z)); s.hw.home(); s.hw.limb([P(.85, w), P(1.50, w)], .012, "steel", 14); [s.hw.limb([P(z, .018), P(z, w)], .008, "steel", 8) for z in (.93, 1.42)]
        # number plate on the pier, and a small sign standing out so it reads along the passage
        k = b + .075; s.bx(E, *q(k - .07, .075, k + .07, .095), 1.53, 1.67, "black"); X, Y = pt(k, .095); s.text(str(n), X, Y, rot, 1.60, .075, "paper")
        s.bx(E, *q(k - .012, .08, k + .012, .46), 2.24, 2.52, "black"); [s.text(str(n), *pt(k + sg*.012, .27), rot + (90 if (sg > 0) == (side == "s") else -90), 2.38, .155, "paper") for sg in (1, -1)]
        # a shallow room behind the glass with the shop's own picture at the back
        st = stub; I = s.int; I.home(); f = lambda P, mt, uv=None: I.face([(x + OX, -(y + OY), z) for (x, y), z in P], mt, uv); a2, b2 = a - .14, b + .14; A, B, C, D_ = pt(a2, -.05), pt(b2, -.05), pt(b2, -st), pt(a2, -st)
        fl_ = [(A, .012), (B, .012), (C, .012), (D_, .012)]; f(fl_ if side == "s" else fl_[::-1], "vitrified"); ce = [(p, CZ) for p, _ in fl_]; f(ce[::-1] if side == "s" else ce, "ceil")
        for P in ([(A, 0), (D_, 0), (D_, CZ), (A, CZ)], [(C, 0), (B, 0), (B, CZ), (C, CZ)]): f(P if side == "s" else P[::-1], "white")
        w = min(1, (b2 - a2)/2.94/1.6); h = min(1, 2.94*1.6/(b2 - a2)) if (b2 - a2)/2.94 > 1.6 else 1; u0, u1, v0, v1 = .5 - w/2, .5 + w/2, .5 - h/2, .5 + h/2; P = [(D_, 0), (C, 0), (C, 2.94), (D_, 2.94)]; uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; uv = uv if side == "s" else [(1 - x, y) for x, y in uv]; f(P if side == "s" else P[::-1], f"pic{n}", uv if side == "s" else uv[::-1])
        s.lamp(*pt(m, -.65), .8); r = q(a - .2, -st, b + .2, .10); s.blocks.append((r[0] + OX, r[1] + OY, r[2] + OX, r[3] + OY)); g0, g1 = pt(m, 1.45), pt(m, -1); s.gates.append({"n": n, "lv": s.lv, "x": round(g0[0] + OX, 2), "y": round(g0[1] + OY, 2), "lx": round(g1[0] + OX, 2), "ly": round(g1[1] + OY, 2)})
    def zone(s, name, x0, y0, x1, y1, at, to, box=None):
        r = [x0 + OX, y0 + OY, x1 + OX, y1 + OY]; b = box or (x0, y0, x1, y1); s.zones.append({"name": name, "dim": "", "x": (r[0] + r[2])/2, "y": (r[1] + r[3])/2, "r": [round(q, 2) for q in r], "key": None, "v": [round(q, 2) for q in (at[0] + OX, at[1] + OY, to[0] + OX, to[1] + OY)], "box": [round(b[0] + OX, 2), round(b[1] + OY, 2), round(b[2] + OX, 2), round(b[3] + OY, 2)]})
def split(R, axis):
    """Shop outlines from shops.RECT as runs along a front."""
    return [(n, R[n][2][0] - .06, R[n][2][2] + .06) if axis == "s" else (n, R[n][2][1] - .06, R[n][2][3] + .06) for n in R]
def street():
    s = Mall(0); R = shops.RECT; X0, X1, Y1, Y0 = shops.X0, shops.X1, shops.Y1, shops.Y0; O = Y1 + 2.15; Oe = X1 + 2.15; I, E = s.int, s.ext
    s.flr(X0 - .3, FS + .06, Oe, O, "terrazzo"); s.flr(FE + .06, Y0 - .3, Oe, FS + .06, "terrazzo"); s.flr(SX1, SY0, FE + .06, SY1, "terrazzo")
    for k, (w, z) in enumerate(((.30, -.15), (.62, -.30))): s.bx(E, X0 - .3, O - .02, Oe + w, O + w, z - .15, z, "sill"); s.bx(E, Oe - .02, Y0 - .3, Oe + w, O + w, z - .15, z, "sill")
    s.bx(E, X0 - .3, O - .04, Oe + .02, O + .02, -.45, .010, "sill"); s.bx(E, Oe - .04, Y0 - .3, Oe + .02, O + .02, -.45, .010, "sill"); s.bx(E, X0 - 1, O + .5, Oe + 7, O + 7, -.50, -.45, "pavers"); s.bx(E, Oe + .5, Y0 - 1, Oe + 7, O + .5, -.50, -.45, "pavers")
    for n in range(1, 11): x0, _, x1, _ = R[n][2]; s.front(n, "s", FS, x0 - .06, x1 + (.06 if n < 10 else -.30))
    for n in range(11, 22): _, y0, _, y1 = R[n][2]; s.front(n, "e", FE, y0 - (.06 if n < 21 else .0), y1 + .06)
    s.wl(X0 - .1, FS - .06, X0 - .002, FS + .08, z1=3.07); s.wl(FE - .06, 2.2, FE + .08, FS - .2, z1=3.07); s.wl(FE - .05, FS - .2, FE + .28, FS + .06, z1=3.07)       # shop 10 has a solid side
    s.at("slatwall", FE + .08, 6.1, 90, 6.0, 2.9, 0, "oak"); s.at("bench2", FE + .60, 6.1, 90, 1.8); s.at("plant", FE + .5, 3.0, 0, 1.6, .36, 31); s.at("plant", FE + .5, 9.0, 0, 1.6, .36, 32); s.text("AMBERLANE", FE + .114, 6.1, 90, 2.25, .34)
    # portal fins and beams, as on the facade
    bays = [(-22.8, -15.35), (-15.35, -7.65), (-7.65, 0), (0, 7.75), (7.75, 13.9)]; by = [9.2, 2.6, -4.5, -11.6, -18.7, -25.8, -32.9, -39.5]
    for a, b in bays: [s.bx(E, x, FS + .1, x + .3, Y1 + .69, 0, 3.05, "bronze") for x in (a, b - .3)]; s.bx(E, a + .3, Y1 + .05, b - .3, Y1 + .35, 2.72, 3.06, "terracotta")
    for a, b in zip(by, by[1:]): [s.bx(E, FE + .1, y - .3, X1 + .69, y, 0, 3.05, "bronze") for y in (a, b + .3) if not (SY0 - .1 < y - .15 < SY1 + .1)]; s.bx(E, X1 + .05, b + .3, X1 + .35, a - .3, 2.72, 3.06, "terracotta")
    s.bx(I, X0 - .3, FS - .06, X1 + .7, Y1 + .7, 2.95, 3.08, "slab"); s.bx(I, FE - .06, Y0 - .3, X1 + .7, FS - .001, 2.95, 3.08, "slab"); s.ceiling(SX1, SY0, FE + .06, SY1)
    [s.lamp(x, Y1 + .10, .7) for x in [X0 + 1.9 + 3.72*i for i in range(10)]]; [s.lamp(X1 + .10, y, .7) for y in [8.0 - 3.6*i for i in range(14)]]; [s.lamp(x, -5.44, .8) for x in (12.6, 14.0)]
    # the staircase
    s.wl(SX0 - .12, SY0 - .12, FE - .07, SY0, "white", z1=3.1); s.wl(SX0 - .12, SY1, FE - .07, SY1 + .12, "white", z1=3.1); s.wl(SX0 - .12, SY0, SX0, SY1, "accent", z1=3.1); n = 10; H2 = kit.H/2; t = (SX1 - LX)/n
    s.bx(I, SX0, SY0, LX, SY1, H2 - .18, H2, "terrazzo"); [s.at("art", SX0, -5.45, 90, 1.5, 1.15, H2 + .85, "art")]
    for i in range(n):
        h = H2*(i + 1)/n; x1 = SX1 - t*i; s.bx(I, x1 - t, SYM + .06, x1, SY1, max(0, h - .34), h, "terrazzo"); s.bx(E, x1 - .012, SYM + .06, x1 + .012, SY1, h - .03, h + .001, "sill", .002); x0 = LX + t*i; h2 = H2 + H2*(i + 1)/n; s.bx(I, x0, SY0, x0 + t, SYM - .06, h2 - .34, h2, "terrazzo"); s.bx(E, x0 - .012, SY0, x0 + .012, SYM - .06, h2 - .03, h2 + .001, "sill", .002)
    s.wl(LX, SYM - .06, SX1, SYM + .06, "white", z1=3.1); s.wl(SX1 - .10, SY0, SX1 - .004, SYM - .06, "white", z1=3.08, plan=False); s.bx(I, SX1 - .03, SY0 + .002, SX1 + .02, SYM + .058, 2.66, 3.07, "white"); k = SX1; s.at("panel", k, (SY0 + SYM)/2, 90, 1.35, 2.3, .35, "navy"); s.text("First floor", k + .010, (SY0 + SYM)/2, 90, 1.98, .15, "brass"); s.text("Shops 101 to 115", k + .010, (SY0 + SYM)/2, 90, 1.70, .115, "paper"); s.text("Stairs on your left", k + .010, (SY0 + SYM)/2, 90, 1.42, .095, "paper")
    F = s.furn; F.home(); P = lambda x, y, z: Vector((x + OX, -(y + OY), z)); [F.limb([P(SX1 + .1, y, .92), P(LX, y, H2 + .92)], .021, "steel", 14) for y in (SY1 - .07, SYM + .13)]; [F.limb([P(LX, y, H2 + .92), P(SX1 + .1, y, kit.H + .92)], .021, "steel", 14) for y in (SY0 + .07, SYM - .13)]
    s.free = [(SX0 + OX, SY0 + OY, SX1 + .06 + OX, SY1 + OY)]; s.blocks += [(LX - .02 + OX, SYM - .07 + OY, SX1 + OX, SYM + .07 + OY)]; s.under = True  # the page itself refuses the space under the upper flight
    for x, y in ((-19.4, O - .35), (-11.5, O - .35), (-3.8, O - .35), (3.9, O - .35), (Oe - .35, -8.2), (Oe - .35, -15.2), (Oe - .35, -22.3), (Oe - .35, -29.4)): s.at("planterbox", x, y, 0 if y > 5 else 90, 1.5)
    s.stair_meta = {"swap": True, "x0": SY0 + OY, "x1": SY1 + OY, "y0": SX0 + OX, "y1": SX1 + OX, "land": LX + OX, "inL": SYM - .06 + OY, "inR": SYM + .06 + OY, "run": SX1 - LX, "H": kit.H, "line": SX1 + .06 + OX}
    B = lambda x0, y0, x1, y1: (x0, y0, x1, y1); z = s.zone; z("Stairs to the shops", SX0, SY0 - .1, FE - .1, SY1 + .1, (14.0, -4.65), (8.0, -4.6)); z("Street entrance", FE - .1, -10.2, Oe, -.9, (Oe - .35, -1.9), (12.6, -5.6)); z("Shops 11 and 12", FE, -.9, Oe, 2.6, (Oe - .5, 4.2), (14.3, .4)); z("The corner", FE, 2.6, Oe, O, (Oe - .45, O - .5), (14.6, 5.0))
    z("Shops 6 to 10", -3.9, FS, FE, O, (9.2, O - .45), (3.0, 9.6)); z("Shops 1 to 5", X0 - .3, FS, -3.9, O, (-8.6, O - .45), (-14.6, 9.6)); z("Shops 13 to 17", FE, -23.9, Oe, -10.2, (Oe - .45, -12.4), (14.2, -18.2)); z("Shops 18 to 21", FE, Y0, Oe, -23.9, (Oe - .45, -26.4), (14.2, -32.6)); return s
def passage():
    s = Mall(1); R = shops.RECT; X1, Y1, Y0 = shops.X1, shops.Y1, shops.Y0; I, E = s.int, s.ext; xa = -3.95; yb = -31.9
    s.flr(xa, Py + .03, X1 - .06, Y1 - .06, "terrazzo"); s.flr(Px + .03, yb, X1 - .06, Py + .03, "terrazzo"); s.flr(SX1, SY0, Px + .03, SYM - .06, "terrazzo")
    s.front(101, "e", xa, Py + .06, Y1 - .50); s.front(115, "s", yb, Px + .06, X1 - .50)
    for n in (102, 103, 104, 105): x0, _, x1, _ = R[n][2]; s.front(n, "s", Py, x0 - .06, x1 + .06 - (.06 if n == 105 else 0))
    for n in (106, 107, 108, 109, 110, 111, 112, 113, 114): _, y0, _, y1 = R[n][2]; s.front(n, "e", Px, y0 - .06, y1 + .06)
    s.wl(Px - .12, 2.2, Px + .06, Py + .06); s.at("slatwall", Px + .06, 4.85, 90, 4.6, 2.9, 0, "oak"); s.at("bench2", Px + .55, 4.85, 90, 1.7); s.at("plant", Px + .45, 2.75, 0, 1.5, .34, 41); s.at("plant", Px + .45, 6.9, 0, 1.5, .34, 42); s.text("Shops 101 to 105", Px + .096, 4.85, 90, 2.15, .15); s.text("round the corner", Px + .096, 4.85, 90, 1.90, .10, "paper")
    # outer edge: glass rail, piers, beam
    s.rail(xa + .1 + OX, Y1 - .12 + OY, X1 - 1.2 + OX, Y1 - .12 + OY); s.rail(X1 - .12 + OX, yb + .1 + OY, X1 - .12 + OX, Y1 - 1.2 + OY); s.bx(E, X1 - 1.25, Y1 - .30, X1 - .05, Y1 - .05, 0, 1.05, "beige"); s.bx(E, X1 - .30, Y1 - 1.25, X1 - .05, Y1 - .05, 0, 1.05, "beige")
    for x in (0.0, 7.75): s.bx(E, x + 1.8, Y1 - .45, x + 2.4, Y1 - .10, 0, 3.2, "beige")
    for a, b in zip((9.2, 2.6, -4.5, -11.6, -18.7, -25.8), (2.6, -4.5, -11.6, -18.7, -25.8, -32.9)): m = (a + b)/2; s.bx(E, X1 - .45, m - .25, X1 - .10, m + .25, 0, 3.2, "beige") if not SY0 < m < SY1 else None
    s.bx(E, xa - .1, Y1 - .2, X1 + .2, Y1 + .2, 2.62, 3.18, "terracotta"); s.bx(E, X1 - .2, yb - .1, X1 + .2, Y1 - .21, 2.62, 3.17, "terracotta"); s.bx(E, xa - .1, Y1 - .06, X1 + .1, Y1 + .10, -.3, .012, "bronze"); s.bx(E, X1 - .06, yb - .1, X1 + .10, Y1, -.3, .012, "bronze"); s.wl(X1 - .50, yb - .06, X1 + .1, yb + .06); s.wl(xa - .06, Y1 - .50, xa + .06, Y1 + .1)
    s.ceiling(xa, Py, X1, Y1); s.ceiling(Px, yb, X1, Py); s.ceiling(SX0, SY0, Px, SY1)
    # stair head: walls, and a rail over the lower flight
    s.wl(SX0 - .12, SY0 - .12, Px - .07, SY0, "white"); s.wl(SX0 - .12, SY1, Px - .07, SY1 + .12, "white"); s.wl(SX0 - .12, SY0, SX0, SY1, "accent"); s.wl(LX, SYM - .06, SX1, SYM + .06, "white", z1=1.0); s.wl(SX1 - .02, SYM - .06, SX1 + .06, SY1, "white", z1=1.0); s.bx(E, SX1 - .04, SYM - .08, SX1 + .08, SY1, 1.0, 1.03, "oak")
    s.flr(SX1 + .06, SYM - .06, Px + .03, SY1, "terrazzo"); s.at("panel", Px - .30, SY1, 180, .5, .9, 1.35, "navy") if 0 else None
    s.bx(E, X1 - .52, -6.5, X1 - .48, -4.4, 1.25, 2.05, "black"); [s.bx(E, X1 - .515, y - .02, X1 - .485, y + .02, 2.05, 2.95, "black") for y in (-6.2, -4.7)]; s.text("108 to 115", X1 - .52, -5.95, -90, 1.80, .13); s.text("101 to 107", X1 - .52, -4.95, -90, 1.80, .13); s.text("on your left", X1 - .52, -5.95, -90, 1.52, .085, "paper"); s.text("on your right", X1 - .52, -4.95, -90, 1.52, .085, "paper")
    for i in range(10): s.lamp(xa + 1.0 + 1.95*i, (Py + Y1)/2, .75)
    for i in range(20): s.lamp((Px + X1)/2, 6.0 - 1.95*i, .75) if 6.0 - 1.95*i > yb + .5 else None
    [s.lamp(x, -5.44, .8) for x in (7.3, 9.6, 11.5)]; [s.at("plant", x, y, 0, 1.25, .30, k) for k, (x, y) in enumerate(((xa + .55, Py + .55), (X1 - .62, yb + .6), (X1 - .9, Y1 - .85), (X1 - .55, -13.2), (X1 - .55, -20.3)), 51)]; s.at("bench2", X1 - .60, -10.6, 90, 1.5); s.at("bench2", X1 - .60, -17.4, 90, 1.5); s.at("bench2", 5.2, Y1 - .60, 0, 1.5)
    s.free = [(SX1 - .55 + OX, SY0 + OY, Px + .1 + OX, SYM - .1 + OY)]; s.blocks += [(SX0 + OX, SYM - .08 + OY, SX1 + .10 + OX, SY1 + .1 + OY), (X1 - .30 + OX, yb + OY, X1 + .2 + OX, Y1 + OY), (xa + OX, Y1 - .28 + OY, X1 + OX, Y1 + .2 + OY), (X1 - .56 + OX, -6.5 + OY, X1 + OX, -4.4 + OY)]
    z = s.zone; W = (xa, Py, X1, Y1); S_ = (Px, yb, X1, Y1); z("Top of the stairs", SX1 - .6, SY0, X1, SY1 + .1, (12.7, -6.2), (X1 + 2, -5.3), S_); z("Shops 105 to 107", Px, SY1 + .1, X1, Py, (X1 - 1.0, -2.8), (12.6, 3.6), S_); z("Shops 101 to 104", xa, Py, X1, Y1, (8.2, (Py + Y1)/2 + .35), (-3.9, 8.7), W); z("Shops 108 to 111", Px, -19.5, X1, SY0, (X1 - 1.0, -8.0), (12.6, -17.5), S_); z("Shops 112 to 115", Px, yb, X1, -19.5, (X1 - 1.0, -20.6), (13.4, -31.9), S_); return s
def planterbox(s, X, Y, rot, w=1.5):
    """A long concrete box with low planting."""
    F = s.furn.at(X, Y, rot); F.c(-w/2, -.20, 0, w/2, .20, .46, "pot", "a", .012, "t"); F.b(-w/2 + .04, -.16, .40, w/2 - .04, .16, .42, "soil", "b"); [F.c(a, b, .44, c, d, .47, "pot", "a", .004) for a, b, c, d in ((-w/2, -.20, w/2, -.16), (-w/2, .16, w/2, .20), (-w/2, -.16, -w/2 + .04, .16), (w/2 - .04, -.16, w/2, .16))]; F.home(); r = math.radians(rot); import random; q = random.Random(int(X*7 + Y*3))
    for i in range(int(w*22)):
        u, v = q.uniform(-w/2 + .08, w/2 - .08), q.uniform(-.12, .12); o = (X + u*math.cos(r), -Y + u*math.sin(r), .42); s.leaf.home(); a = q.uniform(0, 6.28); s.leaf.blade(o, (math.cos(a)*.6, math.sin(a)*.6, q.uniform(1, 2.4)), q.uniform(.22, .42), .040, "leaf" if i % 3 else "leaf2", .9, .2, 3)
    s.block4(X, Y, rot, w, .40)
Mall.planterbox = planterbox; Mall.bench2 = shops.bench2
def make():
    a, b = street(), passage()
    for s in (a, b): s.p.rooms = s.zones
    return [(a, 0), (b, kit.H)]
