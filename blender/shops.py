"""The 36 shops, each at its brochure size, fitted out in its own way. The uses are ideas, not tenants.
blender -b --factory-startup -P shops.py -- <out.json>   writes plans, zones and positions for the page.
Shop coordinates: u runs along the back wall (left to right as you face the street from inside: 0..W), v runs from the back wall to the glass (0..D)."""
import math, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, flats
from kit import *
from shopfit import Fit
X0, X1, Y1, Y0, Xi, Yi = -22.8, 15.15, 10.5, -39.5, 2.9, 2.2; CZ = 2.945; Px, Py = X1 - 3.0, Y1 - 3.0
SIZE = {1: "14'6\" × 27'0\"", 2: "10'7.5\" × 27'0\"", 3: "12'1.5\" × 27'0\"", 4: "11'8\" × 27'0\"", 5: "12'4.5\" × 27'0\"", 6: "12'4.5\" × 27'0\"", 7: "12'4.5\" × 27'0\"", 8: "12'4.5\" × 26'9.5\"", 9: "10'2\" × 26'9.5\"", 10: "14'5.5\" × 26'9.5\"", 11: "32'9.5\" × 9'7.5\"", 12: "32'9.5\" × 9'9.5\"", 13: "39'11\" × 10'6.5\"", 14: "39'11\" × 10'3\"", 15: "39'11\" × 10'0.5\"", 16: "39'11\" × 10'3\"", 17: "39'11\" × 14'3\"", 18: "39'11\" × 10'0\"", 19: "25'11\" × 14'4.5\"", 20: "39'11\" × 10'0\"", 21: "39'11\" × 14'5\"",
        101: "61'3.5\" × 27'0\"", 102: "12'4.5\" × 17'2\"", 103: "12'4.5\" × 17'2\"", 104: "12'4.5\" × 16'11.5\"", 105: "14'9\" × 16'11.5\"", 106: "22'11.5\" × 9'7.5\"", 107: "22'11.5\" × 9'9.5\"", 108: "30'0.5\" × 10'6.5\"", 109: "30'0.5\" × 10'3\"", 110: "30'0.5\" × 10'0.5\"", 111: "30'0.5\" × 10'3\"", 112: "30'0.5\" × 14'3\"", 113: "30'0.5\" × 10'0\"", 114: "16'0.5\" × 14'4.5\"", 115: "39'8.5\" × 24'5.5\""}
GW = [4.42, 3.24, 3.7, 3.56, 3.77, 3.77, 3.77, 3.77, 3.1, 4.4]; YS = [2.2, -.9, -3.84, -7.05, -10.2, -13.26, -16.4, -19.5, -23.9, -27.5, -31.9, -35.05, -39.4]; YN = [11, 12, None, 13, 14, 15, 16, 17, 18, 19, 20, 21]
def rects():
    """id: (level, side of the glass, clear rectangle on the site plan, second glass side)"""
    R = {}; k = (X1 - X0) / sum(GW); x = X0
    for i, w in enumerate(GW): R[i + 1] = (0, "s", (x + (.12 if not i else .06), Yi + .12, x + w*k - (.12 if i == 9 else .06), Y1 - .5), False); x += w*k
    for a, b, n in zip(YS, YS[1:], YN):
        if n: xl = 5.32 if n in (11, 12) else 7.3 if n == 19 else 4.80 if n == 13 else Xi + .12; R[n] = (0, "e", (xl, b + (.12 if n == 21 else .06), X1 - .5, a - .06), False)
    for a, b, n, y in ((-22.8, -3.95, 101, Y1 - .45), (-3.95, -.1, 102, Py), (-.1, 3.75, 103, Py), (3.75, 7.6, 104, Py), (7.6, Px, 105, Py)): R[n] = (1, "s", (a + (.12 if n == 101 else .06), Yi + .12, b - .06, y), False)
    for a, b, n, xl in ((2.2, -.9, 106, 5.32), (-.9, -3.84, 107, 5.32), (-7.05, -10.2, 108, 3.02), (-10.2, -13.26, 109, 3.02), (-13.26, -16.4, 110, 3.02), (-16.4, -19.5, 111, 3.02), (-19.5, -23.9, 112, 3.02), (-23.9, -27.5, 113, 3.02), (-27.5, -31.9, 114, 7.3), (-31.9, -39.4, 115, 3.02)): R[n] = (1, "e", (xl, b + (.12 if n == 115 else .06), X1 - .45 if n == 115 else Px, a - .06), False)
    return R
RECT = rects()
# where the brochure draws a toilet: in the back corner on the left or right (seen from the back wall towards the glass)
TOILET = {1: "r", 3: "r", 4: "l", 12: "r", 15: "r", 16: "l", 17: "r", 18: "l", 20: "r", 21: "l"}
BACK = {2: "l", 108: "r", 109: "l", 110: "r", 111: "l"}      # here the toilet and a small store lie behind a full wall
GATE = {101: "r", 115: "l"}      # these two are entered from the end of the passage, at the side

class Shop(Fit, flats.Flat):
    def __init__(s, n, floor="vitrified", door="c"):
        s.v0 = 1.62 if n in BACK else 0; super().__init__(f"S{n}"); s.n = n; s.level, s.side, r, s.corner = RECT[n]; x0, y0, x1, y1 = r; s.W, s.D = (x1 - x0, y1 - y0) if s.side == "s" else (y1 - y0, x1 - x0); s.D -= s.v0; s.T = TOILET.get(n); s.b0, s.b1 = (1.35 if s.T == "l" else 0, s.W - 1.35 if s.T == "r" else s.W); s.gate = GATE.get(n, "f"); s.o = 3.3 if s.level and n not in (101, 115) else .62; s.spots = []; s.blocks = []; s.zones = []; W, D = s.W, s.D
        s.site = (x0 - s.o, y0 - .12) if s.side == "s" else (x0 - .12, y0 - s.o); s.pas = s.level and n not in (101, 115); s.out = 2.85 if s.pas else 2.3
        P0, P1 = s.P(0, 0), s.P(W, D); s.box = [min(P0[0], P1[0]), min(P0[1], P1[1]), max(P0[0], P1[0]), max(P0[1], P1[1])]; s.ceil = [tuple(s.box)]; E = [s.P(-.5, 0), s.P(W + .5, D + s.out)]; s.size = (max(e[0] for e in E) + .3, max(e[1] for e in E) + .3)
        s.rect_floor(0, 0, W, D, floor); s.wallb(-.12, -.12, W + .12, 0)
        for k, u in (("l", -.12), ("r", W)):
            if s.gate != k: s.wallb(u, -.12, u + .12, D + .06)
        g0 = {101: 5.24, 115: D - 2.52}.get(n); s.g = (g0 + D - .10)/2 if g0 else 0
        if g0: s.glaze(s.gate, W + .03 if s.gate == "r" else -.03, g0, D - .12, [(s.g - .85, s.g + .85)])
        d = 1.0 if W < 3.6 else 1.7; mid = {"c": W/2, "l": .45 + d/2, "r": W - .45 - d/2}[door]; s.mid = mid; s.glaze("f", D + .03, .16, W - .16, [(mid - d/2, mid + d/2)] if s.gate == "f" else []); s.outside(); s.closet()
    # ---- from shop to plan coordinates
    def P(s, u, v, r=0): return (s.o + u, .12 + s.v0 + v, r) if s.side == "s" else (.12 + s.v0 + v, s.o + s.W - u, r + 90)
    def R(s, u0, v0, u1, v1): a, b = s.P(u0, v0), s.P(u1, v1); return min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])
    def put(s, name, u, v, r=0, *a, **k): getattr(s, name)(*s.P(u, v, r), *a, **k)
    def pt(s, name, u, v, *a, **k): getattr(s, name)(*s.P(u, v)[:2], *a, **k)
    def rect_floor(s, u0, v0, u1, v1, m): s.floor(*s.R(u0, v0, u1, v1), m)
    def solid(s, M, u0, v0, u1, v1, z0, z1, m, e=.004): M.home(); M.cbox(*s.R(u0, v0, u1, v1), z0, z1, m, "a", e)
    def wallb(s, u0, v0, u1, v1, m="white", z0=0, z1=3.2, plan=True):
        r = s.R(u0, v0, u1, v1); s.int.home(); s.int.box(*r, z0, z1, m, "b"); s.p.walls.append([round(q, 3) for q in r]) if plan else None
    def glaze(s, f, c, a, b, doors=(), head=2.72):
        """A shopfront: slim dark frame, a transom at door height, glass to the floor. f: front or right-hand side."""
        q = lambda p0, w0, p1, w1: (p0, w0, p1, w1) if f == "f" else (w0, p0, w1, p1)       # along the glass, across it
        inn = 1 if f == "l" else -1
        E = s.ext; bar = lambda p0, p1, z0, z1, t=.035, m="frame": s.solid(E, *q(p0, c - t, p1, c + t), z0, z1, m, .003); r = s.R(*q(a, c, b, c)); hz = abs(r[2] - r[0]) > abs(r[3] - r[1]); out = {("f", "s"): "s", ("f", "e"): "e", ("r", "s"): "e", ("r", "e"): "n", ("l", "s"): "w", ("l", "e"): "s"}[(f, s.side)]
        end = s.W if f == "f" else s.D
        for p0, p1 in ((-.06 if f == "f" else 0, a), (b, end + (.06 if f == "f" else .06))): s.wallb(*q(p0, c - .06, p1, c + .06))
        s.wallb(*q(a, c - .06, b, c + .06), z0=head, plan=False); s.p.win.append([round(v, 2) for v in s.R(*q(a, c - .05, b, c + .05))] + ["shop"]); lo, hi = (r[0], r[2]) if hz else (r[1], r[3]); s.holes = getattr(s, "holes", []) + [(lo, hi, r[1] if hz else r[0], .05, head, hz, out)]
        bar(a, b, head - .05, head, .045); bar(a, a + .05, 0, head, .045); bar(b - .05, b, 0, head, .045); ed = [a] + [x for d in doors for x in d] + [b]
        for i in range(0, len(ed), 2):
            p, t = ed[i], ed[i+1]
            if t - p < .08: continue
            bar(p, t, 0, .09, .045); bar(p, t, 2.20, 2.24, .03); n = max(1, round((t - p)/1.25)); s.blocks.append(s.R(*q(p, c - .05, t, c + .05)))
            for k in range(n):
                x0, x1 = p + (t - p)*k/n, p + (t - p)*(k+1)/n; bar(x1 - .02, x1 + .02, 0, head) if k < n - 1 else None
                for z0, z1 in ((.09, 2.20), (2.24, head - .05)): s.pane(q(x0, c, x1, c), z0, z1)
        for d0, d1 in doors:
            bar(d0 - .03, d0 + .03, 0, head, .045); bar(d1 - .03, d1 + .03, 0, head, .045); bar(d0, d1, 2.20, 2.25, .04); s.pane(q(d0, c, d1, c), 2.25, head - .05); s.solid(s.int, *q(d0, c - .06, d1, c + .06), .012, .018, "steel", .002); two = d1 - d0 > 1.3; w = (d1 - d0)/(2 if two else 1) - .05
            for h, sg in (((d0 + .045, 1), (d1 - .045, -1)) if two else ((d1 - .045, -1),)):     # leaves stand open into the shop
                bx = lambda w0, w1, z0, z1, t=.016, m="frame": s.solid(s.hw, *q(h - t, c + inn*(.05 + w1), h + t, c + inn*(.05 + w0)), z0, z1, m, .002)
                bx(0, .05, .02, 2.18); bx(w - .05, w, .02, 2.18); bx(0, w, .02, .11); bx(0, w, 2.12, 2.18); s.pane(q(h, c + inn*(.05 + w), h, c + inn*.05), .11, 2.12); s.blocks.append(s.R(*q(h - .04, c + inn*(.05 + w), h + .04, c)))
                P = lambda e, z: Vector((*(lambda X, Y, _: (X, -Y))(*s.P(*q(h + e, c + inn*(.05 + w - .10), 0, 0)[:2])), z)); s.hw.home()
                for e in (-.05, .05): s.hw.limb([P(e, .85), P(e, 1.45)], .011, "steel", 14); [s.hw.limb([P(0, z), P(e, z)], .008, "steel", 8) for z in (.92, 1.38)]
    def pane(s, r, z0, z1):
        a, b = s.P(r[0], r[1]), s.P(r[2], r[3]); s.glass.home(); s.glass.face([(a[0], -a[1], z0), (b[0], -b[1], z0), (b[0], -b[1], z1), (a[0], -a[1], z1)], "glass")
    def outside(s):
        W, D = s.W, s.D; c = D + .09
        if s.pas:       # the covered passage, with the neighbours' fronts to left and right
            a, b, o = -3.0, W + 3.0, D + 2.95; s.rect_floor(a, c - .03, b, o, "terrazzo"); s.solid(s.int, a, c - .06, b, o + .1, 2.95, 3.2, "slab"); s.solid(s.ext, a, o - .12, b, o + .06, -.3, .012, "bronze"); s.solid(s.ext, a, o - .10, b, o + .10, 2.62, 2.95, "terracotta")
            r = s.R(a, o - .14, b, o - .14); s.rail(*r)
            for x0, x1 in ((a, -.12), (W + .12, b)): s.wallb(x0, D - .02, x1, c, z1=.35, plan=False); s.wallb(x0, D - .02, x1, c, z0=2.72, z1=3.05, plan=False); s.solid(s.ext, x0 + .15, D + .01, x1 - .15, D + .03, .35, 2.72, "screen"); [s.solid(s.ext, x - .025, D - .01, x + .025, D + .06, .35, 2.72, "frame") for x in (x0 + .15, (x0 + x1)/2, x1 - .15)]
            for u in (.4, W - .4): s.solid(s.ext, u - .3, o - .35, u + .05, o + .02, 0, 3.02, "beige") if W > 4 else None
            [s.spots.append((*s.P(u, D + 1.5)[:2], .7)) for u in (W*.25, W*.75)]
        elif s.gate != "f":      # first floor, entered from the end of the passage; the glass front only looks out
            s.solid(s.ext, -.4, c, W + .4, D + .5, -.3, .0, "bronze"); s.solid(s.ext, -.4, c, W + .4, D + .75, 2.74, 3.2, "terracotta"); sg = 1 if s.gate == "r" else -1; e = W if sg > 0 else 0; q = lambda a, b: (min(e + sg*a, e + sg*b), max(e + sg*a, e + sg*b)); a, b = q(.06, 6.); v0, v1 = 5.12 if s.n == 101 else D - 2.62, D + .42
            s.rect_floor(a, v0, b, v1, "terrazzo"); s.solid(s.int, a, v0 - .1, b, v1 + .1, 2.95, 3.2, "slab"); s.solid(s.ext, a, v1 - .10, b, v1 + .10, 2.62, 2.95, "terracotta"); s.solid(s.ext, a, v1 - .12, b, v1 + .06, -.3, .012, "bronze"); s.rail(*s.R(a + .12, v1 - .14, b, v1 - .14)); s.wallb(a, v0 - .12, b, v0, z1=.35, plan=False); s.wallb(a, v0 - .12, b, v0, z0=2.72, z1=3.05, plan=False); s.solid(s.ext, a, v0 - .05, b, v0 - .02, .35, 2.72, "screen"); [s.solid(s.ext, u - .025, v0 - .06, u + .025, v0 + .01, .35, 2.72, "frame") for u in (a + .4, (a + b)/2, b - .4)]
            [s.spots.append((*s.P(e + sg*k, (v0 + v1)/2)[:2], .7)) for k in (1.2, 3.4)]; s.blocks.append(s.R(*(q(3.0, 6.)[0], v0, q(3.0, 6.)[1], v1)))
        else:           # the covered walkway along the street, portal fins and two steps down to the forecourt
            o = D + 2.62; s.rect_floor(-3., c - .03, W + 3., o, "terrazzo"); s.solid(s.ext, -3., o - .02, W + 3., o + .34, -.30, -.15, "sill"); s.solid(s.ext, -3., o - .04, W + 3., o + .02, -.45, .010, "sill"); s.solid(s.ext, -3., o + .30, W + 3., o + .70, -.45, -.30, "sill"); s.solid(s.ext, -6., o + .6, W + 6., o + 9., -.50, -.45, "pavers"); s.solid(s.int, -3., c - .06, W + 3., D + 1.25, 2.95, 3.2, "slab"); s.solid(s.ext, -3., D + .9, W + 3., D + 1.35, 2.55, 3.1, "terracotta")
            for u in ((-.40, -.12), (W + .12, W + .40)): s.solid(s.ext, u[0], c, u[1], D + 1.2, 0, 3.1, "bronze")
            for x0, x1 in ((-3., -.4), (W + .4, W + 3.)): s.wallb(x0, D - .02, x1, c, z0=2.72, z1=3.05, plan=False); s.solid(s.ext, x0, D + .01, x1, D + .03, .02, 2.72, "screen"); [s.solid(s.ext, x - .025, D - .01, x + .025, D + .06, .02, 2.72, "frame") for x in (x0 + .5, (x0 + x1)/2, x1 - .5)]
            s.blocks += [s.R(-3.2, D, -.5, o + .2), s.R(W + .5, D, W + 3.2, o + .2), s.R(-.5, D + 2.35, W + .5, o + .3)]
    def closet(s):
        """The toilet from the brochure, as a small room with a closed door, or behind the back wall."""
        W = s.W; w, d = 1.22, 1.52
        if s.T:
            a, b = (W - w - .08, W) if s.T == "r" else (0, w + .08); s.wallb(a, d, b, d + .08); s.wallb(a if s.T == "r" else b - .08, 0, a + .08 if s.T == "r" else b, d); m = (a + b)/2; s.leaf_door(m, d + .08); s.p.rect(*s.R(a + .1, .1, a + .5, .6)); s.closed = s.R(a, 0, b, d); s.blocks.append(s.R(a, 0, b, d + .10))
        if s.v0:
            t = s.v0; q = s.R(-.12, -t - .0, W + .12, -.12); s.p.walls += [[round(k, 3) for k in s.R(-.12, -t - .12, 0, 0)], [round(k, 3) for k in s.R(W, -t - .12, W + .12, 0)], [round(k, 3) for k in s.R(-.12, -t - .12, W + .12, -t)]]; a = 0 if BACK[s.n] == "l" else W - w - .08; s.p.walls.append([round(k, 3) for k in (s.R(a + w, -t, a + w + .08, -.12) if a == 0 else s.R(a, -t, a + .08, -.12))]); s.leaf_door(W - .48, .040 if s.n == 110 else .012) if s.n != 109 else None      # in front of the colour panel and its skirting
        if s.n == 13: s.wallb(W - 1.62, 0, W, 1.82); s.b1 = W - 1.70; s.blocks.append(s.R(W - 1.62, 0, W, 1.84))
    def leaf_door(s, m, v):
        """A closed flush door with its frame, facing the shop."""
        for a, b in ((m - .40, m - .355), (m + .355, m + .40)): s.solid(s.hw, a, v - .01, b, v + .018, 0, 2.10, "oak", .003)
        s.solid(s.hw, m - .40, v - .01, m + .40, v + .018, 2.06, 2.10, "oak", .003); s.solid(s.hw, m - .35, v - .01, m + .35, v + .010, .01, 2.055, "lacq", .003); F = s.hw; X, Y, R = s.P(m, v, 0); F.at(X, Y, R); F.limb([(.27, -.010, 1.02), (.27, -.055, 1.02)], .010, "steel", 12); F.limb([(.275, -.055, 1.02), (.16, -.058, 1.02)], .009, "steel", 12); F.turned(.27, 0, 1.02, [(0, 0), (.001, 0)], "steel", 8) if 0 else None; F.home()
    # ---- light, ceiling, zones
    def lamps(s, nu=None, nv=None, p=.9, u0=0, v0=0, u1=None, v1=None):
        u1 = u1 or s.W; v1 = v1 or s.D; nu = nu or max(1, round((u1 - u0)/1.7)); nv = nv or max(2, round((v1 - v0)/1.75)); [s.spots.append((*s.P(u0 + (u1 - u0)*(i + .5)/nu, v0 + (v1 - v0)*(j + .5)/nv)[:2], p)) for i in range(nu) for j in range(nv)]
    def track(s, u0, v0, u1, v1):
        """A black ceiling track with small spotlights."""
        F = s.furn; F.home(); r = s.R(u0 - .014, v0, u1 + .014, v1) if abs(u1 - u0) < .01 else s.R(u0, v0 - .014, u1, v1 + .014); F.cbox(*r, CZ - .035, CZ, "black", "a", .003); L = math.hypot(u1 - u0, v1 - v0); n = max(2, round(L/1.1))
        for i in range(n): t = (i + .5)/n; X, Y, _ = s.P(u0 + (u1 - u0)*t, v0 + (v1 - v0)*t); F.home(); F.limb([(X, -Y, CZ - .035), (X, -Y, CZ - .07)], .010, "black", 8); F.limb([(X - .03, -Y, CZ - .10), (X + .05, -Y, CZ - .13)], .030, "black", 14)
    def raft(s, u0, v0, u1, v1, m="oak"):
        """Timber slats hung under the ceiling."""
        n = max(2, round((v1 - v0)/.13)); [s.solid(s.furn, u0, v0 + (v1 - v0)*i/n, u1, v0 + (v1 - v0)*i/n + .035, CZ - .16, CZ - .06, m, .003) for i in range(n)]
    def panel_light(s, u0, v0, u1, v1): s.solid(s.furn, u0, v0, u1, v1, CZ - .022, CZ - .001, "plate", .002); X = s.R(u0 + .02, v0 + .02, u1 - .02, v1 - .02); s.furn.home(); s.furn.face([(X[0], -X[1], CZ - .0235), (X[2], -X[1], CZ - .0235), (X[2], -X[3], CZ - .0235), (X[0], -X[3], CZ - .0235)], "lit")
    def zone(s, name, v0, v1, at, to, u0=0, u1=None, box=None):
        u1 = s.W if u1 is None else u1; r = s.R(u0, v0, u1, v1); a, b = s.P(*at), s.P(*to); s.zones.append({"name": name, "dim": SIZE[s.n], "x": round((r[0] + r[2])/2, 2), "y": round((r[1] + r[3])/2, 2), "r": [round(q, 3) for q in r], "key": None, "v": [round(q, 2) for q in (a[0], a[1], b[0], b[1])], "box": [round(q, 3) for q in (s.R(*box) if box else s.box)]})
    def ends(s, names, desk=1.9):
        """The usual three places to stand: by the door, in the middle, at the counter."""
        W, D = s.W, s.D; m = desk + (D - desk)*.45
        if D < 6: s.zone(names[0], D*.5, D, (s.mid, D - .45), (W*.45, 0)); s.zone(names[2], 0, D*.5, (W*.5, desk + .35), (W*.42, D)); s.street(); return
        s.zone(names[0], m, D, (getattr(s, "enter", s.mid), D - .55), (W/2, 0)); s.zone(names[1], desk + .9, m, (W/2, m - .2), (W*.02, desk*.6)); s.zone(names[2], 0, desk + .9, (W*.62, desk + .75), (W*.35, 0))
        s.street()
    def street(s):
        W, D = s.W, s.D; s.zone("Passage" if s.pas else "Street front", D + .05, D + s.out, (s.mid, D + 1.95), (s.mid, 0), -.5, W + .5, (-3, D, W + 3, D + 3))
    def side_out(s):
        """The piece of passage in front of a gate at the side."""
        W, D = s.W, s.D; e, k = (W, 1) if s.gate == "r" else (0, -1); u0, u1 = sorted((e + k*.06, e + k*2.95)); s.zone("Passage", 5.2 if s.n == 101 else D - 2.55, D + .38, (e + k*2.1, s.g), (e - k*2, s.g - .5), u0, u1, (min(e, e + k*6), 5.1 if s.n == 101 else D - 2.6, max(e, e + k*6), D + .5))
    def feature(s, m, w=None, disc=True): a, b = s.b0, s.b1; s.put("panel", (a + b)/2, 0, 0, w or b - a - .02, 2.94, 0, m); s.put("disc", (a + b)/2, .012, 0, 2.18, .27) if disc and (b - a > 2.6 or not s.T) else None
    def L(s, name, v0, v1, *a, **k): s.put(name, 0, (v0 + v1)/2, 90, v1 - v0, *a, **k)
    def Rr(s, name, v0, v1, *a, **k): s.put(name, s.W, (v0 + v1)/2, -90, v1 - v0, *a, **k)
    def Bk(s, name, u0, u1, *a, **k): s.put(name, (u0 + u1)/2, 0, 0, u1 - u0, *a, **k)

# ---------------------------------------------------------------- layouts
def retail(n, names, left, right, back, wall="teal", mat="oak", centre=None, desk="slat", glass=None, floor="vitrified", front=None, pal=None, crates=False, chill=False, seed=1):
    s = Shop(n, floor); W, D = s.W, s.D; pal = pal or ("navy", "mustard", "blush", "teal", "brick", "cream"); d2 = .30 if W < 3.3 else .34; s.feature(wall)
    a, b = s.b0, s.b1; w = b - a
    if back and w > 2.6: s.Bk("rack", a + .06, a + w*.40, back, 2.05, .30, 5, mat, "lacq", seed=seed + 5, pal=pal); s.Bk("rack", a + w*.60, b - .06, back, 2.05, .30, 5, mat, "lacq", seed=seed + 6, pal=pal)
    elif back: s.Bk("rack", a + .06, b - .06, back, 2.05, .30, 5, mat, "lacq", seed=seed + 5, pal=pal)
    dw = min(w - (.72 if s.T or n == 13 else 1.0), 2.0); dx = (a + dw/2 + .02 if s.T != "l" else b - dw/2 - .02) if s.T or n == 13 or W < 3.4 else W/2 - (W - 1.0 - dw)/2; s.put("desk", dx, 1.22, 0, dw, .58, 1.02, mat, "counter", desk); v = 2.55
    a = v
    if chill: s.L("chiller", v, v + 1.8, seed=seed); a = v + 1.86
    m = (a + D - .75)/2 if D > 9 else D - .75
    s.L("rack", a, m, left, 2.15, .34, 5, mat, "lacq", seed=seed, pal=pal)
    if D > 9: s.L("rack", m + .04, D - .75, left[1:] + left[:1], 2.15, .34, 5, mat, "lacq", seed=seed + 1, pal=pal)
    e = D - (1.9 if crates else .75)
    if D > 9: m = (v + e)/2; s.Rr("rack", v, m, right, 2.15, d2, 5, mat, "lacq", seed=seed + 2, pal=pal); s.Rr("rack", m + .04, e, right[1:] + right[:1], 2.15, d2, 5, mat, "lacq", seed=seed + 3, pal=pal)
    else: s.Rr("rack", v, e, right, 2.15, d2, 5, mat, "lacq", seed=seed + 2, pal=pal)
    if crates: s.put("crate", W, D - 1.28, -90, 1.15, 3, seed)
    if centre and W > 3.9:
        s.enter = W*.27
        q = (D - 4.7); k = max(1, round(q/2.3)); [s.put("gondola", W/2 + .03, 3.55 + q*(i + .5)/k, 90, q/k - .75, centre, 1.25, seed + i) for i in range(k)]
    elif glass:
        if W > 3.4: s.put("vitrine", W/2, (D + 2.2)/2 + .5, 90, 1.5, .50, .95, glass, mat, .42, seed)
    if front: s.put("vitrine", .62, D - .12, 180, 1.0, .44, .92, front, mat, .40, seed + 8)
    s.track(W*.3, 2.0, W*.3, D - .5); s.track(W*.7, 2.0, W*.7, D - .5); s.lamps(p=.75); s.put("ac", W, 1.9 if W < 3.4 else 1.5, -90); s.ends(names); return s
def cafe(n, names, wall="teal", seat="sage", floor="vitrified", mat="oak", stock="cake", slat=True, brew=True, seed=1, bar=False):
    s = Shop(n, floor); W, D = s.W, s.D; B = s.b1; s.put("slatwall", B/2, 0, 0, B - .02, 2.94, 0, mat) if slat else s.feature(wall, disc=False); s.put("board", B/2, .036 if slat else .012, 0, min(2.6, B - .8), .72, 1.92, 3)
    dw = B - (.95 if not s.T else .72); s.Bk("rack", .08, B - .08, ("jar", "tin", "vase"), 1.75, .26, 2, mat, "lacq", 1.22, seed, light=True); s.put("vitrine", dw*.30 + .02, 1.75, 0, dw*.52, .60, 1.18, stock, mat, .46, seed); s.put("desk", dw*.79 + .02, 1.75, 0, dw*.42, .60, 1.04, mat, "counter", "slat")
    s.put("espresso", dw*.80, 0.42, 0, .90) if brew else None; s.Bk("counterlow", .08, B - (.9 if not s.T else .1), .42) if brew else None
    v0, v1 = 3.15, D - 1.05; s.L("bench", v0, v1, seat); k = max(1, round((v1 - v0)/1.35)); P = []
    for i in range(k): v = v0 + (v1 - v0)*(i + .5)/k; s.put("bistro", .92, v, 0, .32, 1, True, "counter" if i % 2 else "walnut"); P.append(s.P(.92, v)[:2])
    s.pendants(P, 1.72, "brass" if seed % 2 else "black", .13)
    if W > 3.5: k2 = max(1, round((v1 - v0)/1.7)); [s.put("bistro", W - .62, v0 + (v1 - v0)*(i + .5)/k2, 90, .30, 2, True, "walnut") for i in range(k2)]
    s.put("panel", W, (v0 + v1)/2, -90, v1 - v0 + .8, 1.15, 0, wall); [s.put("art", W, v0 + (v1 - v0)*(i + .5)/2, -90, .62, .82, 1.45, "art2" if i else "art") for i in range(2)]; s.pt("plant", W - .35 if W < 3.5 else .38, D - .42, 1.5, .34, 20 + seed); s.raft(.1, 1.0 if not s.T else 1.7, W - .1, 2.6, mat); s.lamps(p=.7); s.put("ac", W, 2.45, -90); s.ends(names, 2.4); return s
def boutique(n, names, wall="blush", seat="fabric", floor="floorwood", mats=("linen", "sage", "throw", "headb", "navy", "blush"), skirt="sage", form="linen", L=.95, seed=1, stock=("bag", "fold")):
    s = Shop(n, floor); W, D = s.W, s.D; f = 1.35      # fitting rooms at the back
    A0, A1 = s.b0, s.b1; w = A1 - A0; k = 1 if w < 2 else 2 if w < 3.9 else 3; [s.wallb(A0 + w*i/k - .03, 0, A0 + w*i/k + .03, f, z1=2.35, m="white") for i in range(1, k)]
    for i in range(k): a, b = A0 + w*i/k + .06, A0 + w*(i+1)/k - .06; A, B_ = s.P(a, f), s.P(a + (b - a)*.42, f); s.curtain(A[0], A[1], B_[0], B_[1], 2.25, amp=.03); s.put("mirror", (a + b)/2, .0, 0, .55, 1.75, .12, "brass", True); s.solid(s.furn, a - .03, f - .02, b + .03, f + .02, 2.27, 2.31, "brass", .003); s.spots.append((*s.P((a + b)/2, .7)[:2], .5))
    m = (f + D)/2; s.L("clothes", f + .35, m - .15, 1.55, True, seed, mats, L); s.L("clothes", m + .1, D - .9, 1.55, True, seed + 1, mats, L); s.Rr("panel", f + .2, D - .6, 2.94, 0, wall); s.Rr("rack", f + .5, f + 2.4, stock, 2.0, .32, 4, "oak", "lacq", seed=seed)
    s.put("desk", W - .06, f + 3.6, -90, 1.3, .55, 1.0, "walnut", "counter", "panel") if D < 9 else s.put("desk", W - .06, D*.52, -90, 1.5, .55, 1.0, "walnut", "counter", "panel"); s.put("mirror", W - .012, D - 1.55 if D < 9 else D - 3.0, -90, .8, 2.0, .1, "brass")
    if W > 3.45: s.pt("round", W*.5, m + .2, .34, .42, "walnut"); s.put("rugd", W*.5, m + .2, 0, 1.7, 1.7)
    if D > 9: s.put("clothes", W*.60, D - 2.6, 90, 1.2, 1.45, False, seed + 3, mats, L*.9) if W > 3.9 else None
    s.put("form", .55 if W < 3.5 else W*.24, D - .42, 0, form, skirt); s.put("form", W - .5, D - .42, 0, "headb" if form == "linen" else "linen", None if skirt == "navy" else "throw"); s.track(W*.32, f + .3, W*.32, D - .4); s.track(W*.68, f + .3, W*.68, D - .4); s.lamps(p=.7, v0=f); s.put("ac", W, f + .8 if D < 9 else D*.72, -90) if s.T else s.put("ac", W*.5, .0, 0); s.ends(names, 1.6); return s
def salon(n, names, wall="blush", chair="leather", floor="vitrified", mat="oak", seed=1, nails=False):
    s = Shop(n, floor); W, D = s.W, s.D; deep = D > 6; s.feature(wall); a = 1.65 if deep else .4; b = D - (2.5 if deep else 1.6)
    if deep: [s.put("wash", W*(i + .5)/2 if W < 3.5 else W*(i + .5)/3, .06, 0, chair) for i in range(2 if W < 3.5 else 3)]
    k = max(2, round((b - a)/1.35)); s.L("panel", a, b, 2.94, 0, "cream")
    for i in range(k): v = a + .25 + (b - a - .3)*(i + .5)/k; s.put("station", .012, v, 90, 1.05, mat); s.put("salon", 1.02, v, 90 + 180, chair)
    if W > 3.9: [s.put("station", W - .012, a + .25 + (b - a - .3)*(i + .5)/k, -90, 1.05, mat) or s.put("salon", W - 1.02, a + .25 + (b - a - .3)*(i + .5)/k, 90, chair) for i in range(k)]
    else: s.Rr("rack", a + .3, a + .3 + min(2.0, b - a - .4), ("bottle", "jar", "bottle", "fold"), 2.0, .24, 5, mat, "lacq", seed=seed)
    s.put("desk", W - .72 if W > 3.4 else W - .60, D - (1.25 if deep else 1.0), 0, 1.15 if W > 3.4 else 1.0, .5, 1.02, "walnut", "counter", "panel"); s.put("lounge", .55, D - .95, 90, "sage") if deep else None; s.pt("plant", .36, D - .38, 1.3, .30, 30 + seed)
    P = [s.P(W*.52, a + (b - a)*(i + .5)/3)[:2] for i in range(3)]; s.pendants(P, 2.1, "brass", .15); s.lamps(p=.85); s.put("ac", W, D - (3.2 if deep else 2.4), -90); s.ends(names, 1.5 if deep else .9); return s
def office(n, names, wall="navy", desks=3, floor="floorwood", meet=False, two=False, seed=1, seatm="sage"):
    s = Shop(n, floor); W, D = s.W, s.D; s.feature(wall) if not meet else s.put("slatwall", W/2, 0, 0, W - .02, 2.94, 0, "oak"); v0 = .7
    if meet: s.put("meeting", W/2, 1.75, 90 if W < 3.9 else 0, 2.0, .9, 3 if W > 3.9 else 2); v0 = 3.6; s.put("art", .0, 1.7, 90, 1.5, 1.05, 1.15, "art2"); P = [s.P(W/2, 1.15 + .6*i)[:2] for i in range(3)] if W < 3.9 else [s.P(W/2 - .7 + .7*i, 1.75)[:2] for i in range(3)]; s.pendants(P, 1.75, "black", .15)
    v1 = D - (1.5 if D < 6 else 2.6); k = max(1, desks); wide = W > 3.3 and D < 7
    for i in range(k): v = v0 + (v1 - v0)*(i + .5)/k; s.put("work", .78 if not wide else W*.32, v, 0 if wide else 90 + 180, 1.45 if not two else 1.6, .66, "oak", True, two)
    s.Rr("rack", v0, min(v0 + 2.4, v1), ("book", "book", "box", "plant"), 2.0, .28, 5, "walnut", "lacq", seed=seed)
    if D > 6: s.put("sofa", W, D - 1.45, -90, 1.6, .82, seatm, ()); s.pt("round", W - 1.28, D - 1.45, .26, .42); s.put("art", W, D - 1.45, -90, .9, .7, 1.35, "art")
    else: s.put("rugd", W*.36, v0 + (v1 - v0)*.62, 0, 2.2, 1.9); s.put("seat", W*.32 - .32, v0 + (v1 - v0)*.5 + .95, 180); s.put("seat", W*.32 + .32, v0 + (v1 - v0)*.5 + .95, 180); [s.put("art", 0, v0 + .35 + 1.15*i, 90, .8, .62, 1.35, "art" if i else "art2") for i in range(2)]; s.pendants([s.P(W*.32, v0 + (v1 - v0)*.5)[:2]], 1.75, "brass", .16)
    s.pt("plant", .36, D - .4, 1.6, .36, 40 + seed); [s.panel_light(W*.5 - .55, v0 + (v1 - v0)*(i + .5)/max(2, k) - .09, W*.5 + .55, v0 + (v1 - v0)*(i + .5)/max(2, k) + .09) for i in range(max(2, k))]; s.lamps(p=.8); s.put("ac", 0, D - 1.6, 90); s.ends(names, 1.2); return s
def clinic(n, names, wall="teal", kind="dental", floor="vitrified", seed=1, beds=1):
    s = Shop(n, floor); W, D = s.W, s.D; t = min(D*.52, 3.2 if beds == 1 else 5.2); g = 1.0      # treatment room behind a partition
    s.wallb(0, t, W - g - .12, t + .08); s.wallb(W - .12, t, W, t + .08); s.wallb(W - g - .12, t, W - .12, t + .08, z0=2.25, plan=False); s.Bk("panel", .01, W - .01, 1.2, 0, wall)
    if kind == "dental": s.put("dental", W*.42, .35, 0)
    else: [s.put("couch", .0 + .55, .15 + i*2.35, 0, wall) for i in range(beds)]
    s.Bk("cupboard", W - 1.25, W - .05) if not s.v0 else None; s.put("basin", W, t - .75, -90, .55); s.put("art", 0, t*.5, 90, .7, .9, 1.4, "art2"); s.panel_light(W*.3, t*.35, W*.7, t*.35 + .5); s.panel_light(W*.3, t*.75, W*.7, t*.75 + .3)
    s.put("slatwall", (W - g - .12)/2, t + .08, 0, W - g - .16, 2.94, 0, "oak"); s.put("disc", (W - g - .12)/2, t + .115, 0, 2.1, .25); q = D - t - 2.2; s.put("desk", (W - g)/2 - .02 if q > 0 else .95, t + (1.02 if q > 0 else .80), 0, min(1.9, W - g - .35) if q > 0 else 1.5, .55 if q > 0 else .42, 1.05, "walnut", "counter", "panel")
    if q <= 1.0: [s.put("seat", W - .40, t + .55 + .62*i, -90, "sage") for i in range(2)] if 0 else [s.put("seat", .36, D - .50, 90, "sage")]
    if q > 1.0: k = max(2, int(q/.62)); [s.put("seat", .34, t + 2.0 + .60*(i + .5), 90, "sage") for i in range(min(k, 6))]; s.Rr("rack", t + 1.3, min(t + 3.0, D - .9), ("jar", "book", "plant"), 1.9, .24, 4, "oak", "lacq", seed=seed)
    s.pt("plant", W - .36, D - .4, 1.4, .32, 50 + seed); s.lamps(p=.95); s.put("ac", 0, t + (D - t)*.7, 90); (s.zone(names[0], t + 1.4, D, (W*.40, D - .5), (W*.38, t)), s.zone(names[1], t + .1, t + 1.4, (W - .62, t + 1.1), (.3, D))) if D > 6 else s.zone(names[1], t + .1, D, (W - .55, D - .45), (.5, t + .3)); s.zone(names[2], 0, t, (W - .62, t - .35), (.2, .3), box=(0, 0, W, t))
    s.street(); return s
def classroom(n, names, seed=1):
    s = Shop(n, "vitrified"); W, D = s.W, s.D; s.feature_plain("cream"); s.put("whiteboard", (W - .95)/2, .012, 0, min(2.2, W - 1.15)); s.put("work", W*.24, 1.25, 180, 1.0, .55, "oak", False); k = int((D - 3.6)/1.12)
    for i in range(k): v = 2.45 + i*1.12; [s.put("classdesk", u, v, 180, 1.12 if W > 2.9 else 1.0) for u in ((.62, W - .62) if W > 2.9 else (.7,))]
    s.L("panel", 1.9, D - .5, 1.1, 0, "mustard"); s.Rr("panel", 1.9, D - .5, 1.1, 0, "teal"); [s.put("art", W, 2.4 + 2.2*i, -90, .8, .6, 1.5, "art" if i % 2 else "art2") for i in range(3)]; s.Bk("shelfbox", .05, .45) if 0 else None; s.pt("plant", .34, D - .4, 1.3, .3, 61); [s.panel_light(W*.5 - .6, 1.2 + (D - 2)*(i + .5)/4 - .1, W*.5 + .6, 1.2 + (D - 2)*(i + .5)/4 + .1) for i in range(4)]; s.lamps(p=.9); s.put("ac", 0, 1.3, 90); s.ends(names, 1.4); return s
def studio(n, names, seed=1):
    s = Shop(n, "floorwood"); W, D = s.W, s.D; s.feature("blush"); k = int((D - 2.6)/1.25); [s.put("mirror", 0, .9 + 1.16*(i + .5), 90, 1.13, 2.1, .12, "oak") for i in range(int((D - 2.6)/1.16))]
    [s.put("mat_", W*.44 + (.42 if i % 2 else -.02), 1.45 + i*1.9, 0, ("teal", "blush", "mustard", "navy")[i % 4]) for i in range(int((D - 3.0)/1.9))]; s.put("fitball", 0, 0) if 0 else None; s.pt("fitball", .44, .42, .30, "teal"); s.pt("fitball", .36, 1.02, .26, "blush"); s.Rr("rack", D - 3.2, D - 1.7, ("fold", "roll", "fold"), 1.3, .34, 3, "oak", "lacq", seed=seed); s.put("bench", W, D - .95, -90, 1.2, "sage"); s.pt("plant", .38, D - .42, 1.6, .36, 71)
    P = s.R(W - .05, 1.8, W - .02, D - 3.4); s.solid(s.furn, W - .10, 1.8, W - .06, D - 3.4, .95, .99, "oak", .012); s.track(W*.5, .8, W*.5, D - .6); s.lamps(p=.8); s.put("ac", W, 2.6, -90); s.ends(names, .9); return s
def gallery(n, names, seed=1):
    s = Shop(n, "floorwood", "l"); W, D = s.W, s.D; r = [("art", .95, 1.2), ("art2", 1.25, .95), ("art2", .8, 1.0), ("art", 1.2, .9)]; k = int((D - 1.0)/1.95)
    for i in range(k): m, w, h = r[i % 4]; s.put("art", 0, .9 + 1.95*(i + .4), 90, w, h, 1.0, m); m, w, h = r[(i + 2) % 4]; s.put("art", W, .9 + 1.95*(i + .5), -90, w, h, 1.0, m)
    s.put("art", W/2, 0, 0, 1.7, 1.35, .85, "art"); s.put("bench2", W/2, D*.48, 90, 1.6)
    for i, (u, v, m) in enumerate(((W*.34, D*.24, "brick"), (W*.68, D*.30, "teal"), (W*.62, D*.76, "ceramic"))): s.solid(s.furn, u - .17, v - .17, u + .17, v + .17, .012, 1.02, "lacq", .004); X, Y, _ = s.P(u, v); s.p.rect(X - .17, Y - .17, X + .17, Y + .17); F = s.furn.at(X, Y); s.vase(F, 0, 0, 1.02, .36 + .05*i, m, i == 2); F.home()
    s.put("desk", W - .06, D - 1.7, -90, 1.2, .5, .98, "oak", "counter", "panel"); s.track(.75, .4, .75, D - .4); s.track(W - .75, .4, W - .75, D - .4); s.lamps(p=.8); s.put("ac", W/2, 0, 0, 2.42); s.ends(names, 1.2); return s
def jewel(n, names, seed=1):
    s = Shop(n, "vitrified", "l"); W, D = s.W, s.D; s.put("slatwall", W/2, 0, 0, W - .02, 2.94, 0, "walnut"); s.put("disc", W/2, .036, 0, 2.05, .32); s.put("vitrine", W/2, 1.15, 0, W - 1.6, .55, 1.0, "jewel", "walnut", .45, seed); s.L("vitrine", 2.6, D - .9, .55, 1.0, "jewel", "walnut", .45, seed + 1) if 0 else s.put("vitrine", .95, (2.4 + D - 1.6)/2, 90, D - 4.4, .52, 1.0, "jewel", "walnut", .45, seed + 1); s.L("rack", 2.4, D - 1.9, ("vase", "bag", "vase"), 2.2, .22, 4, "walnut", "blush", 1.1, seed)
    s.put("bistro", W - 1.3, D*.58, 0, .42, 2, True, "counter"); s.put("vitrine", W - 1.3, D - .15, 180, 1.6, .45, 1.0, "jewel", "walnut", .55, seed + 2); s.pt("plant", W - .42, .45, 1.6, .34, 81); P = [s.P(W*.5 + .6*(i - 1), 1.45)[:2] for i in range(3)]; s.pendants(P, 1.85, "brass", .14); s.put("rugd", W - 1.3, D*.58, 0, 2.0, 2.0); s.lamps(p=.9); s.put("ac", 0, 1.3, 90); s.ends(names, 1.9); return s
def restaurant(n, names, seed=1):
    """Entered from the end of the passage, on the right. The two pairs of toilets stand where the brochure draws them."""
    s = Shop(n, "vitrified"); W, D = s.W, s.D
    for a, doors in ((3.0, False), (9.95, True)):
        b = a + 2.83; s.wallb(a, 0, a + .08, 1.52); s.wallb(b - .08, 0, b, 1.52); s.wallb(a, 1.52, b, 1.60); s.wallb((a + b)/2 - .04, 0, (a + b)/2 + .04, 1.52); s.blocks.append(s.R(a, 0, b, 1.62)); s.put("slatwall", (a + b)/2, 1.60, 0, 2.81, 2.94) if not doors else [s.leaf_door(a + 2.83*q, 1.60) for q in (.25, .75)]
    s.Bk("panel", .01, 2.98, 2.94, 0, "teal"); s.Bk("rack", .12, 2.9, ("jar", "vase", "tin"), 1.85, .28, 2, "oak", "lacq", 1.15, seed); s.Bk("counterlow", .1, 2.9, .55); s.put("espresso", 1.1, .52, 0, .90); s.put("desk", 2.62, 2.68, 0, 4.9, .62, 1.05, "oak", "counter", "slat"); s.put("board", 4.42, 1.636, 0, 2.3, .62, 1.95, 3)
    P = []
    for a, b in ((5.95, 9.85), (12.9, W - .4)):
        s.Bk("slatwall", a, b, 2.94); s.Bk("bench", a + .1, b - .1, "sage"); k = int((b - a)/1.25)
        for i in range(k): u = a + (b - a)*(i + .5)/k; s.put("bistro", u, 1.12, -90, .36, 1, True, "walnut"); P.append(s.P(u, 1.12)[:2])
    s.pendants(P, 1.75, "brass", .14)
    for u, v in ((2.2, 5.6), (5.1, 5.6), (8.0, 5.0), (10.9, 5.1), (13.8, 4.9)): s.put("dining", u, v, 90, 1.45, .8, 4)
    [s.pt("plant", u, v, 1.7, .38, 90 + i) for i, (u, v) in enumerate(((.42, D - .45), (W - .42, 4.72), (15.6, D - .45), (11.36, 1.98)))]; [s.put("art", W, 1.7 + 1.9*i, -90, 1.0, .8, 1.4, "art" if i else "art2") for i in range(2)]; s.raft(.2, 1.75, 5.4, 3.3); s.lamps(p=.75); s.put("ac", 0, 4.6, 90); s.put("ac", W, 3.0, -90)
    s.zone(names[0], 3.2, D, (W - .95, s.g), (W*.2, 2.6), 14.6, W); s.zone(names[1], 3.2, D, (12.4, D - 1.0), (2.6, .8), 6.0, 14.6); s.zone(names[2], 0, D, (4.6, 4.15), (1.0, .4), 0, 6.0); s.zone(names[3], 0, 3.2, (15.2, 2.9), (7.6, .9), 6.0, W); s.side_out(); return s
def gym(n, names, seed=1):
    s = Shop(n, "floorwood"); W, D = s.W, s.D; s.Bk("panel", .01, W - .01, 2.94, 0, "navy"); s.put("disc", W/2, .012, 0, 2.35, .30); s.put("dumbbells", W*.28, 0, 0, 2.4); s.put("dumbbells", W*.70, 0, 0, 2.4)
    k = int((D - 5.6)/1.25); [s.put("mirror", 0, .9 + 1.25*(i + .5), 90, 1.22, 2.2, .10, "black") for i in range(k)]; [s.put("treadmill", W - .85 - 1.12*i, D - 2.75, 0) for i in range(3)]; [s.put("bike", W - .06, 2.6 + 1.15*i, -90) for i in range(4)]; [s.put("mat_", W*.36 + 1.05*(i % 2), 3.0 + 2.05*(i//2), 0, ("teal", "mustard", "brick", "blush")[i]) for i in range(4)]
    s.put("desk", .06, D - 3.55, 90, 1.6, .6, 1.05, "oak", "counter", "slat"); s.pt("fitball", .45, 1.35, .32, "teal"); s.pt("fitball", .42, .55, .28, "brick"); s.pt("plant", 2.6, D - .45, 1.7, .4, 99); [s.track(W*q, .8, W*q, D - .8) for q in (.25, .5, .75)]; s.lamps(p=.8); s.put("ac", 0, D - 3.6, 90); s.put("ac", W, 1.2, -90)
    s.zone(names[0], D*.62, D, (.95, s.g), (W*.9, D*.25)); s.zone(names[1], D*.3, D*.62, (W*.50, D*.60), (.3, D*.1)); s.zone(names[2], 0, D*.3, (W*.52, D*.27), (W*.8, 0)); s.side_out(); return s
# small helpers the layouts share
def counterlow(s, X, Y, rot, w, d=.42):
    F = s.furn.at(X, Y, rot); F.e(-w/2, -d, .08, w/2, 0, .86, "lacq", .003); F.b(-w/2 + .03, -d + .05, 0, w/2 - .03, -.03, .08, "black", "tb"); F.slab(-w/2 - .005, -d - .02, w/2 + .005, 0, .86, .90, "granite", .01, .004, .003); n = max(1, round(w/.55)); [F.b(-w/2 + w*i/n - .0015, -d - .001, .09, -w/2 + w*i/n + .0015, -d, .855, "black", "n") for i in range(1, n)]; F.home(); s.f2(X, Y, rot, w, d)
def cupboard(s, X, Y, rot, w): counterlow(s, X, Y, rot, w, .45); F = s.furn.at(X, Y, rot); import random; s.goods(F, "jar", -w/2 + .05, w/2 - .05, -.30, .2, .90, .22, random.Random(4), ("cream", "teal")); F.e(-w/2, -.32, 1.5, w/2, 0, 2.1, "lacq", .003); F.b(-.0015, -.321, 1.51, .0015, -.32, 2.09, "black", "n"); F.home()
def rugd(s, X, Y, rot, w, d): a = math.radians(rot); s.rug(X + (-d/2)*math.sin(a), Y - (d/2)*math.cos(a), rot, w, d)
def bench2(s, X, Y, rot, w): F = s.furn.at(X, Y, rot); F.soft(-w/2, -.22, .34, w/2, .22, .45, "leather", .035, (0, .004, .012), 4, 4, ("leather", 2, "+")); [F.limb([(x, y, .34), (x*1.03, y*1.1, 0)], (.018, .012), "walnut", 12) for x in (-w/2 + .12, w/2 - .12) for y in (-.15, .15)]; F.home(); s.block4(X, Y, rot, w, .44)
for f in (counterlow, cupboard, rugd, bench2): setattr(Shop, f.__name__, f)
Shop.feature_plain = lambda s, m: s.put("panel", s.W/2, 0, 0, s.W - .02, 2.94, 0, m)

Z = ("Entrance", "Shop floor", "Counter")
SHOPS = {      # number: (what it is shown as, short line, builder)
 1: ("Coffee house", "Banquette seating, a cake counter and an espresso bar.", lambda n: cafe(n, ("Entrance", "Seating", "Coffee bar"), "teal", "sage", seed=1)),
 2: ("Ice cream parlour", "A slim front with a display freezer and window tables.", lambda n: cafe(n, ("Entrance", "Seating", "Ice cream counter"), "blush", "throw", brew=False, slat=False, seed=2)),
 3: ("Pharmacy", "Lit wall shelving on both sides and a service counter.", lambda n: retail(n, Z, ["box", "bottle", "box", "jar"], ["bottle", "box", "jar", "box"], ["box", "bottle"], "teal", "oak", pal=("cream", "teal", "navy", "blush"), glass="box", seed=3)),
 4: ("Optician", "Frames on lit ledges, with a table for fittings.", lambda n: optician(n)),
 5: ("Bakery", "Fresh bread on the wall, cakes under glass.", lambda n: retail(n, ("Entrance", "Bread wall", "Counter"), ["bread", "jar", "bread", "bread"], ["bread", "box", "jar"], ["jar", "bread"], "mustard", "oak", glass="cake", front="cake", seed=5)),
 6: ("Women's boutique", "Rails of clothing, fitting rooms and a long mirror.", lambda n: boutique(n, ("Entrance", "Collection", "Fitting rooms"), "blush", seed=6)),
 7: ("Mobile and electronics store", "Glass counters for phones, accessories on the walls.", lambda n: retail(n, Z, ["box", "screen", "box", "box"], ["screen", "box", "box"], ["box", "screen"], "navy", "black", glass="phone", front="phone", pal=("navy", "cream", "lacq", "brick"), seed=7)),
 8: ("Bookshop", "Books from floor to ceiling around a display table.", lambda n: retail(n, ("Entrance", "Book wall", "Counter"), ["book"], ["book", "book", "vase"], ["book"], "brick", "walnut", glass="book", floor="floorwood", seed=8)),
 9: ("Flower and gift shop", "Potted plants, vases and small gifts.", lambda n: retail(n, Z, ["plant", "vase", "plant", "plant"], ["vase", "jar", "cushion", "plant"], ["vase"], "sage" if 0 else "teal", "oak", pal=("cream", "blush", "mustard"), floor="terrazzo", seed=9)),
 10: ("Jewellery showroom", "Lit cases around a private table, at the corner of the building.", lambda n: jewel(n, ("Entrance", "Private table", "Main counter"))),
 11: ("Hair salon", "Styling stations, wash basins and a waiting corner.", lambda n: salon(n, ("Reception", "Styling stations", "Wash area"), "blush", seed=1)),
 12: ("Shoe store", "Shoes and bags on lit shelves down both walls.", lambda n: retail(n, Z, ["shoe"], ["shoe", "bag", "shoe"], ["bag"], "cream", "walnut", floor="floorwood", seed=12)),
 13: ("Grocery store", "Pantry shelves, a drinks cooler and fresh produce.", lambda n: retail(n, Z, ["tin", "box", "jar", "bottle"], ["box", "bottle", "tin", "box"], ["jar", "tin"], "mustard", "oak", crates=True, chill=True, seed=13)),
 14: ("Toy shop", "Blocks, balls and soft toys at a child's height.", lambda n: retail(n, Z, ["toy"], ["toy", "box", "toy"], ["toy"], "mustard", "lacq", pal=("navy", "mustard", "blush", "teal", "brick"), seed=14)),
 15: ("Home decor store", "Cushions, vases, lamps and folded linen.", lambda n: retail(n, Z, ["vase", "fold", "cushion", "vase"], ["cushion", "vase", "fold"], ["fold", "vase"], "blush", "oak", floor="floorwood", seed=15)),
 16: ("Men's wear", "Shirts and jackets, with a tailor's mirror.", lambda n: boutique(n, ("Entrance", "Collection", "Fitting rooms"), "navy", mats=("navy", "linen", "black", "headb", "leather"), skirt=None, form="navy", L=.80, seed=16, stock=("fold", "shoe", "bag"))),
 17: ("Family café", "Tables along both walls and an open counter at the back.", lambda n: cafe(n, ("Entrance", "Dining", "Counter"), "brick", "throw", mat="walnut", seed=17)),
 18: ("Sweet shop", "Trays of sweets under glass and gift boxes on the wall.", lambda n: retail(n, Z, ["box", "jar", "box"], ["jar", "box"], ["box"], "brick", "walnut", front="cake", glass="cake", pal=("brick", "mustard", "cream"), seed=18, desk="panel")),
 19: ("Barbershop", "Leather chairs facing backlit mirrors.", lambda n: salon(n, ("Reception", "Barber chairs", "Wash area"), "navy", mat="walnut", seed=19)),
 20: ("Fabric and tailoring", "Rolls of cloth down one wall, a cutting counter behind.", lambda n: retail(n, Z, ["roll"], ["fold", "roll"], ["roll"], "teal", "walnut", floor="floorwood", desk="panel", seed=20)),
 21: ("Mini supermarket", "Two aisles, a cooler wall and a checkout.", lambda n: retail(n, ("Entrance", "Aisles", "Checkout"), ["tin", "box", "bottle", "jar"], ["box", "tin", "box", "bottle"], ["box", "jar"], "teal", "lacq", centre=["box", "tin", "jar"], chill=True, crates=True, seed=21)),
 101: ("Restaurant", "The largest unit: a bar, banquettes and six tables beside the glass.", lambda n: restaurant(n, ("Entrance", "Dining room", "Bar", "Banquette"))),
 102: ("Travel desk", "Two consultants' desks and a wall of travel ideas.", lambda n: office(n, ("Entrance", "Desks", "Back wall"), "teal", 1, seed=2)),
 103: ("Dental clinic", "A reception in front and a treatment room behind.", lambda n: clinic(n, ("Waiting", "Reception", "Treatment room"), "teal", "dental", seed=3)),
 104: ("Beauty studio", "Two stations, a reception and product shelves.", lambda n: salon(n, ("Reception", "Stations", "Back wall"), "blush", "blush", floor="floorwood", seed=4)),
 105: ("Design studio", "A corner unit with a meeting table and a work desk.", lambda n: office(n, ("Entrance", "Work desk", "Meeting table"), "navy", 1, meet=True, seed=5)),
 106: ("Property office", "Desks for clients, files along the wall, a sofa to wait.", lambda n: office(n, ("Lounge", "Desks", "Back wall"), "navy", 2, seed=6)),
 107: ("Pet store", "Food, beds and toys on easy-to-reach shelves.", lambda n: retail(n, Z, ["box", "cushion", "tin", "toy"], ["toy", "tin", "box"], ["box"], "mustard", "oak", seed=107)),
 108: ("Coaching classroom", "Rows of desks in front of a whiteboard.", lambda n: classroom(n, ("Entrance", "Desks", "Whiteboard"))),
 109: ("Physiotherapy clinic", "Two treatment couches behind a calm reception.", lambda n: clinic(n, ("Waiting", "Reception", "Treatment room"), "sage", "couch", seed=9, beds=2)),
 110: ("Co-working space", "Shared desks, a meeting table and a lounge.", lambda n: office(n, ("Lounge", "Desks", "Meeting table"), "teal", 2, meet=True, seed=10, seatm="throw")),
 111: ("Yoga studio", "A timber floor, a mirrored wall and room to stretch.", lambda n: studio(n, ("Entrance", "Studio", "Back wall"))),
 112: ("Art gallery", "White walls, spotlights and a bench in the middle.", lambda n: gallery(n, ("Entrance", "Main room", "End wall"))),
 113: ("Doctor's clinic", "Waiting chairs, a reception and an examination room.", lambda n: clinic(n, ("Waiting", "Reception", "Examination room"), "teal", "couch", seed=13)),
 114: ("Bridal wear", "A bright showroom with a platform for fittings.", lambda n: boutique(n, ("Entrance", "Collection", "Fitting rooms"), "cream", floor="vitrified", mats=("linen", "blush", "linen", "brick", "mustard"), skirt="linen", form="linen", L=1.20, seed=114, stock=("bag", "shoe"))),
 115: ("Fitness studio", "Treadmills by the glass, weights and mirrors behind.", lambda n: gym(n, ("Entrance", "Training floor", "Weights"))),
}
def optician(n):
    s = Shop(n, "floorwood"); W, D = s.W, s.D; s.feature("navy"); m = D - .9; s.L("specwall", 2.4, m, 4, "walnut"); s.Rr("specwall", 2.4, m, 5, "walnut"); s.put("desk", (s.b0 + .7 + W)/2, 1.2, 0, W - s.b0 - .75, .56, 1.0, "walnut", "counter", "panel"); s.Bk("rack", s.b0 + .06, W - .06, ("box", "jar", "vase"), 2.0, .28, 3, "walnut", "lacq", 1.2, 4); s.put("work", W/2, D*.55, 90, 1.2, .55, "walnut", False); s.put("seat", W/2 + .55, D*.55, -90); s.put("seat", W/2 - .55, D*.55, 90); s.put("vitrine", .75, D - .14, 180, 1.1, .42, .95, "specs", "walnut", .5, 4); s.put("mirror", W, m + .42, -90, .5, 1.5, .4, "brass"); s.pendants([s.P(W/2, D*.55)[:2]], 1.8, "brass", .17); s.track(W*.3, 2, W*.3, D - .5); s.track(W*.7, 2, W*.7, D - .5); s.lamps(p=.75); s.put("ac", W, 1.5, -90); s.ends(Z); return s
def make(n):
    s = SHOPS[n][2](n); s.p.rooms = s.zones; return s
def info(s):
    n = s.n; return {"n": n, "level": s.level, "as": SHOPS[n][0], "note": SHOPS[n][1], "size": SIZE[n], "gate": s.gate, "closed": [round(q, 3) for q in s.closed] if getattr(s, "closed", None) else None, "face": "West" if s.side == "s" else "South", "site": [round(q, 3) for q in s.site], "rect": [round(q, 2) for q in RECT[n][2]], "box": [round(q, 3) for q in s.box], "ext": [round(q, 2) for q in s.size], **s.p.json()}
if __name__ == "__main__" and "--" in sys.argv and "shops.py" in " ".join(sys.argv):
    out = {}
    import traceback; flats.WALK = True
    for n in [int(q) for q in sys.argv[sys.argv.index("--") + 2:]] or SHOPS:
        try: s = make(n)
        except Exception as e: t = traceback.extract_tb(e.__traceback__); print("FAILED", n, type(e).__name__, e, [f"{q.name}:{q.lineno}" for q in t[-5:]], flush=True); continue
        out[f"S{n}"] = info(s); print(n, SHOPS[n][0], round(s.W, 2), "x", round(s.D, 2), "faces", len(s.furn.f), len(s.int.f) + len(s.ext.f), flush=True)
    json.dump(out, open(sys.argv[sys.argv.index("--") + 1], "w"), separators=(",", ":"))
