"""The two flat types and the penthouse, wall by wall from the brochure plans."""
from kit import *
import kit
from furniture import Furniture
WALK = False   # True while building the walk-through: front door shut, a balcony panel slid open
GAP = {"U3": (3.3, 4.2), "PL": (3.3, 4.2), "U2": (3.62, 4.42), "PU": (4.35, 5.35)}   # the open balcony panel

LOD_ = lambda: kit.LOD
class Plan:
    """2D drawing data collected while the 3D is built."""
    def __init__(s): s.walls = []; s.win = []; s.doors = []; s.lines = []; s.rooms = []; s.deck = []; s.green = []
    def rect(s, x0, y0, x1, y1): s.lines.append(f"M{x0:.2f} {y0:.2f}H{x1:.2f}V{y1:.2f}H{x0:.2f}Z")
    def json(s): return {k: getattr(s, k) for k in ("walls", "win", "doors", "lines", "rooms", "deck", "green")}

class Flat(Furniture):
    def __init__(s, name):
        s.ext = Mod(name + "_ext"); s.int = Mod(name + "_int"); s.furn = Mod(name + "_furn"); s.glass = Mod(name + "_glass"); s.glow = Mod(name + "_glow"); s.leaf = Mod(name + "_leaf"); s.hw = Mod(name + "_hw");      # hw: handles, locks and trims, walk-through only
        s.p = Plan(); s.name = name
    # --- walls. op = (from, to, sill, head, kind) along the wall; kind: win, slide, open, tall
    def wall(s, X0, Y0, X1, Y1, out=None, mat="white", op=(), z1=WT, z0=0, plan=True):
        if out and z0 == 0: z0 = -SL
        s._w = (Y0, Y1) if (X1 - X0) > (Y1 - Y0) else (X0, X1)
        horiz = (X1 - X0) > (Y1 - Y0); M = s.ext if out else s.int; a0, a1 = (X0, X1) if horiz else (Y0, Y1); cur = a0
        fm = {"t": "cap"}
        for o in (out or ""): fm[o] = mat
        def seg(p, q, za, zb):
            if q - p < .004 or zb - za < .004: return
            (M.box(p, Y0, q, Y1, za, zb, "white", "b", **fm) if horiz else M.box(X0, p, X1, q, za, zb, "white", "b", **fm))
        for (p, q, sill, head, kind) in sorted(op):
            seg(cur, p, z0, z1); seg(p, q, z0, sill); seg(p, q, head, z1); cur = q
            if out: s.window(p, q, (Y0 + Y1) / 2 if horiz else (X0 + X1) / 2, sill, head, horiz, out[0], kind)
            if plan: s.p.win.append([round(v, 2) for v in ((p, Y0, q, Y1) if horiz else (X0, p, X1, q))] + [kind])
        seg(cur, a1, z0, z1)
        if plan:
            cur = a0
            for (p, q, *_ ) in list(sorted(op)) + [(a1, a1)]:
                if p > cur + .004: s.p.walls.append([round(v, 3) for v in ((cur, Y0, p, Y1) if horiz else (X0, cur, X1, p))])
                cur = q
    def window(s, p, q, c, z0, z1, horiz, out, kind):
        s.holes = getattr(s, "holes", []) + [(p, q, c, z0, z1, horiz, out)]
        if kind == "open":        # shaded niche, seen from outside only
            i = {"n": 1, "s": -1, "w": 1, "e": -1}[out]; e = c + 1.3 * i; g = s.glow; Q = lambda u, v, w: (u, -v, w) if horiz else (v, -u, w)
            for P in ([(p, c, z0), (q, c, z0), (q, e, z0), (p, e, z0)], [(p, c, z1), (q, c, z1), (q, e, z1), (p, e, z1)], [(p, e, z0), (q, e, z0), (q, e, z1), (p, e, z1)], [(p, c, z0), (p, e, z0), (p, e, z1), (p, c, z1)], [(q, c, z0), (q, e, z0), (q, e, z1), (q, c, z1)]): g.face([Q(*v) for v in P], "shade")
            E = s.ext; o = c - .02 * i; bar = lambda a, b, za, zb, r=.011: E.box(*((a, o - r, b, o + r) if horiz else (o - r, a, o + r, b)), za, zb, "frame")
            bar(p, q, z0, z0 + .035, .03); bar(p, q, z1 - .035, z1, .03); bar(p, p + .035, z0, z1, .03); bar(q - .035, q, z0, z1, .03); m = round((z1 - z0) / .15)
            for k in range(1, m): bar(p + .03, q - .03, z0 + (z1 - z0) * k / m - .006, z0 + (z1 - z0) * k / m + .006)
            return
        E = s.ext; inn = {"n": 1, "s": -1, "w": 1, "e": -1}[out]; t = .042
        gap = GAP[s.name] if WALK and (kind == "slide" or (kind == "tall" and s.name == "PL")) else None
        def bx(M, a, b, za, zb, m, e=.03, off=0, ch=0, ax="a", skip=""):
            q_ = (a, c - e + off, b, c + e + off) if horiz else (c - e + off, a, c + e + off, b)
            M.cbox(*q_, za, zb, m, ax, ch, skip) if ch else M.box(*q_, za, zb, m, skip)
        # fixed frame, 90 mm deep, standing 10 mm proud of the plaster
        for a, b, za, zb in ((p, q, z0, z0 + t), (p, q, z1 - t, z1), (p, p + t, z0 + t, z1 - t), (q - t, q, z0 + t, z1 - t)): bx(E, a, b, za, zb, "frame", .045, -.018 * inn, .004)
        n = max(1, round((q - p) / (.62 if kind != "tall" else .45)))
        if kind == "small": n = 1
        X = [p + t + (q - p - 2 * t) * i / n for i in range(n + 1)]
        def pl(M, off, mat, uv=None, p=p, q=q, z0=z0, z1=z1):
            o = c + off * inn
            P = [(p, -o, z0), (q, -o, z0), (q, -o, z1), (p, -o, z1)] if horiz else [(o, -p, z0), (o, -q, z0), (o, -q, z1), (o, -p, z1)]
            if out in "ne": P = P[::-1]
            M.face(P, mat, uv)
        if gap: X = sorted({round(x, 3) for x in X if not gap[0] - .25 < x < gap[1] + .25} | {gap[0], gap[1]})
        zt = z1 - .62 if kind == "tall" and z1 - z0 > 2.75 else z1 - t        # tall glazing has a fixed light over the sliding panels
        if zt < z1 - t: bx(E, p + t, q - t, zt - .025, zt + .025, "frame", .04, -.018 * inn, .004); pl(s.glass, -.01, "glass", None, p + t, q - t, zt + .025, z1 - t)
        top = zt - (.025 if zt < z1 - t else 0); st = .026                       # sashes on two tracks, each with its own glass
        for i, (a, b) in enumerate(zip(X, X[1:])):
            if gap and abs(a - gap[0]) < .01: continue
            tr = (.016 if i % 2 else -.016) - .018
            if kind == "small": tr = -.01
            for u0, u1, za, zb in ((a, a + st * 1.3, z0 + t, top), (b - st * 1.3, b, z0 + t, top), (a + st, b - st, z0 + t, z0 + t + .05), (a + st, b - st, top - .04, top)): bx(E, u0, u1, za, zb, "frame", .013, tr * inn, .003)
            pl(s.glass, tr, "glass", None, a + st, b - st, z0 + t + .05, top - .04)
            if LOD_():
                r = .0045                                                        # rubber line round the glass, both faces
                for u0, u1, za, zb in ((a + st * 1.3, a + st * 1.3 + r, z0 + t + .05, top - .04), (b - st * 1.3 - r, b - st * 1.3, z0 + t + .05, top - .04), (a + st * 1.3, b - st * 1.3, z0 + t + .05, z0 + t + .05 + r), (a + st * 1.3, b - st * 1.3, top - .04 - r, top - .04)): bx(E, u0, u1, za, zb, "black", .007, tr * inn)
                if kind != "small" and i % 2:                                    # flush pull: satin plate, dark finger recess, thumb latch
                    L = .11 if kind == "win" else .24; zc = z0 + (z1 - z0) * .46 if kind == "win" else z0 + 1.0; um = a + st * .66; v = lambda u, o, z: (u, -(c + (tr + o) * inn), z) if horiz else (c + (tr + o) * inn, -u, z); lo, hi = v(um - .0125, .0128, zc - L/2), v(um + .0125, .0168, zc + L/2); H_ = s.hw.home(); H_.soft(*lo, *hi, "steel", .0018, seg=2); lo, hi = v(um - .0065, .0166, zc - L/2 + .018), v(um + .0065, .0172, zc + L/2 - .040); H_.b(*lo, *hi, "black"); H_.limb([v(um, .0165, zc + L/2 - .020), v(um, .0215, zc + L/2 - .020)], .0052, "chrome", 14)
        if LOD_() and kind in ("slide", "tall"): [bx(E, p + t, q - t, z0 + t, z0 + t + .007, "steel", .0022, o * inn) for o in (-.034, -.002)]      # running rails
        if z0 > .3:                                                              # stone sill: sloped nose outside, shelf inside
            w = (s._w[1] - s._w[0]) / 2
            bx(E, p - .03, q + .03, z0 - .035, z0 + .004, "sill", .045, -(w + .012) * inn, .006); bx(s.int, p - .02, q + .02, z0 - .022, z0 + .006, "marble", .05, (w - .002) * inn, .005)
        if kind != "small": pl(s.glow, .22, "glow", [(0, 0), (1, 0), (1, 1), (0, 1)] if out not in "ne" else [(0, 1), (1, 1), (1, 0), (0, 0)])
    def door(s, X, Y, w, horiz, hinge, swing, leaf="oak", ang=78):
        """hinge at (X,Y); closed leaf runs +w along x (horiz) or y; hinge=+1/-1 direction; swing=+1/-1 side."""
        base = (0 if hinge > 0 else 180) if horiz else (-90 if hinge > 0 else 90); I = s.int.at(X, Y, base + swing * ang); I.c(.003, -.02, .008, w - .032, .02, 2.09, leaf, "a", .003); main = leaf == "walnut"
        if LOD_():
            for sd in (-1, 1):
                y = sd * .0205; g = lambda x0, z0, x1, z1: I.b(x0, y - .0006, z0, x1, y + .0006, z1, "groove" if not main else "brass", "n" if sd < 0 else "s")
                if main: [g(w * k, .12, w * k + .006, 1.98) for k in (.18, .5, .82)]
                else: g(w * .5 - .002, .10, w * .5 + .002, 1.99); [g(.06, z, w - .09, z + .004) for z in (.72, 1.36)]
                y2 = sd * .02; I.at(X, Y, base + swing * ang); K = s.hw; K.T = I.T.copy(); rose = lambda x, z, r, m="steel": K.limb([(x, y2, z), (x, y2 + sd * .0075, z)], r, m, 32)
                if main: K.bar((w - .12, y2, .62), (w - .12, y2, 1.52), (0, sd * .058, 0), "brass", .0125, 20, .08); rose(w - .062, 1.10, .024, "brass"); K.limb([(w - .062, y2, 1.10), (w - .062, y2 + sd * .012, 1.10)], .013, "brass", 20)
                else: rose(w - .075, 1.0, .0255); K.limb([(w - .075, y2, 1.0), (w - .075, y2 + sd * .030, 1.0), (w - .080, y2 + sd * .046, 1.0), (w - .100, y2 + sd * .0505, 1.0), (w - .150, y2 + sd * .0505, 1.0), (w - .200, y2 + sd * .0490, .999)], (.0095, .0090, .0092, .0090, .0085, .0078), "steel", 14, 5); rose(w - .075, .925, .0165); K.limb([(w - .075, y2, .925), (w - .075, y2 + sd * .0105, .925)], .0065, "black", 14)
            for z in (.22, 1.05, 1.86): K = s.hw; K.T = I.T.copy(); K.limb([(0, 0, z), (0, 0, z + .092)], .0068, "steel", 12)
            s.hw.home()
        s.int.home()
        ex, ey = ((w * hinge, 0) if horiz else (0, w * hinge)); a = math.radians(base + swing * 90); lx, ly = X + w * math.cos(a), Y - w * math.sin(a)
        s.p.doors.append(f"M{X:.2f} {Y:.2f}L{lx:.2f} {ly:.2f}A{w:.2f} {w:.2f} 0 0 {1 if swing > 0 else 0} {X+ex:.2f} {Y+ey:.2f}")
    def floor(s, X0, Y0, X1, Y1, mat):
        s.fl = getattr(s, "fl", [])
        for a, b, c, d in s.fl:
            if min(c, X1) - max(a, X0) > .005 and min(d, Y1) - max(b, Y0) > .005: print("FLOOR OVERLAP", s.name, (a, b, c, d), (X0, Y0, X1, Y1))
        s.fl.append((X0, Y0, X1, Y1)); M = s.ext if mat in ("deck", "lawn") else s.int; M.home(); M.face([(X0, -Y1, .012), (X1, -Y1, .012), (X1, -Y0, .012), (X0, -Y0, .012)], mat)
    def room(s, name, dim, x, y, X0, Y0, X1, Y1, key=None): s.p.rooms.append({"name": name, "dim": dim, "x": x, "y": y, "r": [X0, Y0, X1, Y1], "key": key})
    # --- exterior pieces
    def planter(s, X0, Y0, X1, Y1, out, plants=True):
        E = s.ext; E.cbox(X0, Y0, X1, Y1, -SL, .06, "bronze", "x" if X1 - X0 > Y1 - Y0 else "y", .012); t = .06; sd = {"n": (X0, Y0, X1, Y0 + t), "s": (X0, Y1 - t, X1, Y1), "e": (X1 - t, Y0, X1, Y1), "w": (X0, Y0, X0 + t, Y1)}[out]
        E.cbox(*sd, .06, .54, "teakpanel", "x" if X1 - X0 > Y1 - Y0 else "y", .006); cp = {"n": (X0, Y0 - .015, X1, Y0 + t + .015), "s": (X0, Y1 - t - .015, X1, Y1 + .015), "e": (X1 - t - .015, Y0, X1 + .015, Y1), "w": (X0 - .015, Y0, X0 + t + .015, Y1)}[out]; E.cbox(*cp, .54, .57, "sill", "x" if X1 - X0 > Y1 - Y0 else "y", .006)
        c = {"n": (X0, Y0 + .022, X1, Y0 + .022), "s": (X0, Y1 - .022, X1, Y1 - .022), "e": (X1 - .022, Y0, X1 - .022, Y1)}[out]
        for z in (.66, .77): s.pipe((c[0], c[1], z), (c[2], c[3], z), .011 if z < .7 else .016)
        L = max(X1 - X0, Y1 - Y0); m = max(1, round(L / 1.2))
        for i in range(m + 1): f = min(max(i / m, .012), .988); x, y = c[0] + (c[2] - c[0]) * f, c[1] + (c[3] - c[1]) * f; E.box(x - .009, y - .009, x + .009, y + .009, .57, .77, "steel", "tb")
        E.box(X0 + t, Y0 + t, X1 - t, Y1 - t, .06, .42, "soil", "b"); s.p.green.append([X0, Y0, X1, Y1])
        if plants:
            n = max(2, int(L / .34))
            for i in range(n):
                f = (i + .5) / n; x, y = (X0 + (X1 - X0) * f, (Y0 + Y1) / 2) if X1 - X0 > Y1 - Y0 else ((X0 + X1) / 2, Y0 + (Y1 - Y0) * f)
                s.leaf.cards(x, -y, .60, .16, .13, .07, 7, .46, "bloom" if i % 4 == 1 else "foliage", int(1000 * f) + int(X0 * 7) + 3)
    def pipe(s, a, b, r=.018, mat="steel"): s.ext.tube([(a[0], -a[1], a[2]), (b[0], -b[1], b[2])], r, mat, 6, False, True)
    def rail(s, X0, Y0, X1, Y1, z=0):
        """Balcony rail: glass panels held between posts, round top rail."""
        horiz = X1 - X0 > Y1 - Y0; E = s.ext; L = (X1 - X0) + (Y1 - Y0); n = max(1, round(L / 1.1)); s.pipe((X0, Y0, z + 1.05), (X1, Y1, z + 1.05), .021); E.cbox(*((X0, Y0 - .03, X1, Y0 + .03) if horiz else (X0 - .03, Y0, X0 + .03, Y1)), z + .012, z + .06, "frame", "x" if horiz else "y", .006)
        for i in range(n + 1):
            f = min(max(i / n, .012), .988); x, y = X0 + (X1 - X0) * f, Y0 + (Y1 - Y0) * f; E.box(x - (.007 if horiz else .02), y - (.02 if horiz else .007), x + (.007 if horiz else .02), y + (.02 if horiz else .007), z, z + 1.04, "steel", "bt")
            if i < n:
                a, b = i / n + .022 / L * 1.4, (i + 1) / n - .022 / L * 1.4; P = [(X0 + (X1 - X0) * q, -(Y0 + (Y1 - Y0) * q)) for q in (a, b)]; s.glass.face([(*P[0], z + .09), (*P[1], z + .09), (*P[1], z + .98), (*P[0], z + .98)], "railglass")
                if LOD_():
                    for q in (a, b):
                        for zz in (.22, .84): cx, cy = X0 + (X1 - X0) * q, Y0 + (Y1 - Y0) * q; E.box(cx - (.022 if horiz else .012), cy - (.012 if horiz else .022), cx + (.022 if horiz else .012), cy + (.012 if horiz else .022), z + zz, z + zz + .045, "steel")
    def grooves(s, X0, Y0, X1, Y1, out, partial=.6, top=9):
        e = .008; g = .022
        for z, k in ((-.02, 1), (1.05, partial), (2.1, 1)):
            if z > top and not WALK: continue      # walk.py cuts these itself, after lighting
            if out == "e": s.ext.box(X1, Y1 - (Y1 - Y0) * k, X1 + e, Y1, z, z + g, "groove", "w")
            elif out == "n": s.ext.box(X0, Y0 - e, X0 + (X1 - X0) * k, Y0, z, z + g, "groove", "s")
            else: s.ext.box(X0, Y1, X0 + (X1 - X0) * k, Y1 + e, z, z + g, "groove", "n")
    # --- furniture: local coords, back of the piece at +y, front at -y, centred on x

def flat3(name="U3", lower=False):
    """3 BHK, tower A. lower=True gives the penthouse lower level (stair replaces the front bedroom)."""
    s = Flat(name); E = s.ext; W = s.wall; T = "terracotta"
    # structure and slab
    E.abox(0, .02, 7.72, 7.5, -SL + .01, 0, "slab"); E.abox(7.72, 1.6, 15.27, 8.3, -SL + .01, 0, "slab"); E.abox(4.63, 7.5, 7.72, 8.3, -SL + .01, 0, "slab"); E.abox(7.72, 1.9, 9.1, 2.0, -SL + .01, 0, "slab")
    # outer walls
    W(0, 0, .12, 7.4); 
    s.p.walls += [[0, 0, .35, .12], [1.38, 0, 7.75, .12]]
    s.int.box(.12, 0, .35, .12, 0, WT, "white", "b", t="cap"); s.int.box(.35, 0, 1.38, .12, 2.1, WT, "white", t="cap"); E.abox(1.38, 0, 7.75, .12, 0, WT, "white", "b", t="cap", n="beige")
    W(7.63, .12, 7.75, 1.95, "e", "beige", [] if lower else [(.3, 1.5, .9, 2.4, "win")]); E.abox(7.65, 1.5, 8.25, 1.95, 0, WT, "beige", "b", t="cap")
    W(7.75, 1.85, 9.07, 1.97, "n", T, [(8.45, 8.95, 1.5, 2.3, "small")]); W(9.07, 1.53, 10.6, 1.65, "n", T, [(10.0, 10.5, 1.5, 2.3, "small")]); W(9.07, 1.65, 9.19, 1.97, "w", T); W(10.6, 1.53, 15.3, 1.65, "n", T)
    W(15.18, 1.65, 15.3, 5.0, "e", "beige", [(2.4, 4.25, .75, 2.45, "win")]); E.abox(14.95, 1.65, 15.18, 2.25, 0, WT, "white", "b", t="cap")
    W(15.18, 5.0, 15.3, 8.35, "es", T); W(13.75, 7.6, 15.18, 7.72, "s", "beige", [(14.35, 14.95, 1.4, 2.3, "small")]); E.abox(14.7, 7.95, 15.18, 8.35, 0, WT, "bronze", "b", t="cap")
    W(9.6, 8.23, 13.75, 8.35, "s", "beige", [(10.95, 12.75, .75, 2.45, "win")]); W(13.68, 7.6, 13.8, 8.35, "e", "beige")
    W(8.0, 8.23, 9.6, 8.35, "s", "beige", [(8.15, 9.5, 1.0, 2.55, "open")]); W(4.6, 8.23, 8.0, 8.35, "s", "beige", [(5.6, 6.9, 1.0, 2.45, "win")]); E.abox(7.55, 7.95, 8.15, 8.23, 0, WT, "white", "b", t="cap")
    W(4.6, 5.7, 4.72, 8.35, "w", "beige"); 
    if not lower: W(0.12, 5.68, 4.6, 5.8, "s", "beige", [(1.05, 4.5, .05, 2.45, "slide")])
    else: W(0.12, 5.68, 4.6, 5.8, "s", "beige", [(.2, 4.5, .05, WT, "tall")])
    # piers, fin, frame, bands
    E.abox(-.0, 7.35, .38, 8.35, -SL, H - SL, "beige", "tb" if 0 else ""); E.abox(3.85, 7.35, 4.6, 8.35, -SL, H - SL, "beige"); E.abox(4.55, 8.35, 5.6, 8.95, -SL, H - SL, T); E.abox(13.75, 8.35, 14.0, 8.95, -SL, H - SL, T)
    E.abox(5.6, 8.35, 13.75, 8.95 - .02, -.45, -SL + .02, "bronze"); E.abox(5.6, 8.35, 10.8, 8.93, -SL, 0, "bronze"); E.abox(.38, 7.9, 3.85, 8.32, -.45, 0, "bronze"); E.abox(.38, 7.35, 3.85, 7.9, -SL, 0, "slab")
    s.rail(.38, 8.2, 3.85, 8.2); s.planter(10.8, 8.35, 13.75, 8.93, "s")
    for i in range(9): E.abox(14.06 + i * .125, 8.1, 14.11 + i * .125, 8.18, 0 if i else 0, WT - .3, "louver", "b")
    E.abox(14.0, 7.72, 15.18, 8.3, -.45, 0, "bronze")
    E.abox(15.3, 4.95, 15.9, 5.2, -SL, H - SL, T); E.abox(15.3, 1.45, 15.9, 1.7, -SL, H - SL, T); E.abox(15.3, 1.7, 15.88, 4.95, -.45, -SL, "bronze"); s.planter(15.3, 1.7, 15.88, 4.95, "e")
    s.grooves(15.18, 5.2, 15.3, 8.35, "e"); s.grooves(7.75, 1.85, 9.07, 1.97, "n"); s.grooves(9.07, 1.53, 15.3, 1.65, "n", .35)
    # partitions
    if not lower: W(3.83, .12, 3.95, 3.32); W(3.95, 3.2, 7.63, 3.32, op=[(3.98, 4.85, 0, 2.1, "door")])
    else: W(3.83, .12, 3.95, 3.32); 
    W(7.63, 1.95, 7.75, 3.92); W(7.75, 3.8, 10.6, 3.92, op=[(8.35, 9.05, 0, 2.1, "door")]); W(9.07, 1.97, 9.19, 3.8); W(10.6, 1.65, 10.72, 5.0, op=[(3.05, 3.8, 0, 2.1, "door"), (4.1, 4.95, 0, 2.1, "door")])
    W(9.62, 5.0, 15.18, 5.12, op=[(9.68, 10.55, 0, 2.1, "door")]); W(7.63, 5.0, 9.62, 5.12); W(7.63, 5.12, 7.75, 8.23, op=[(5.85, 6.6, 0, 2.1, "door"), (6.72, 7.5, 0, 2.1, "door")]); W(7.75, 6.55, 9.53, 6.67); W(9.53, 5.12, 9.65, 8.23); W(13.68, 5.12, 13.8, 7.6, op=[(6.88, 7.58, 0, 2.1, "door")])
    s.door(.38, .06, .98, True, 1, -1, "walnut", 0 if WALK else 78); s.door(9.03, 3.86, .68, True, -1, 1); s.door(10.66, 3.78, .72, False, -1, 1); s.door(10.66, 4.93, .82, False, -1, -1); s.door(9.7, 5.06, .84, True, 1, -1); s.door(7.69, 6.58, .72, False, -1, -1); s.door(7.69, 6.74, .74, False, 1, 1); s.door(13.74, 7.56, .68, False, -1, -1)
    if not lower: s.door(4.0, 3.26, .84, True, 1, 1)
    # finishes
    f = s.floor; f(.12, .06, 3.83, 5.7, "vitrified"); f(3.83, 3.2 if not lower else 3.32, 7.69, 5.7, "vitrified"); f(4.72, 5.7, 7.69, 8.23, "vitrified"); f(7.69, 3.86, 10.66, 5.06, "vitrified"); f(3.95, .12, 7.63, 3.2 if not lower else 3.32, "floorwood" if not lower else "vitrified"); f(7.75, 1.97, 9.07, 3.86, "bathfloor"); f(9.19, 1.65, 10.66, 3.8, "bathfloor"); f(10.66, 1.65, 15.18, 5.0, "floorwood"); f(7.69, 5.12, 9.53, 6.55, "vitrified"); f(7.69, 6.67, 9.53, 8.23, "bathfloor"); f(9.65, 5.06, 13.68, 8.23, "floorwood"); f(13.68, 5.12, 15.18, 7.6, "bathfloor"); f(.12, 5.8, 4.6, 7.4, "deck"); f(.38, 7.4, 3.85, 8.2, "deck"); s.p.deck.append([.12, 5.8, 4.6, 7.4])
    # furniture
    s.rug(2.35, 1.9, 0, 2.3, 2.6); s.sofa(.22, 3.35, 90, 2.15); s.sofa(2.2, 5.55, 180, 2.15, .86, cush=("sage",)); s.coffee(2.1, 3.0, 90, 1.0, .55); s.side(.6, 5.1); s.tv(2.55, .14, 0, 2.2); s.art(.12, 1.95, 90, .9, 1.1, 1.1, "art2")
    s.dining(6.15 if not lower else 5.68, 3.98 if not lower else 4.42, 0, 1.55, .82, 6 if lower else 4); s.plant(.47, 1.72, 1.45, .28, 3)
    s.counter(6.2, 8.2, 180, 2.9, .6, hob=.1, sink=-1.0, upper=True, gap=(-.72, .62), blank=4); s.counter(5.05, 7.25, 90, .75, .6, upper=False); s.fridge(4.76, 6.5, 90); s.furn.at(5.5, 5.92); s.furn.e(-.75, -.21, .06, .7, .21, .86, "lacq2", .003); s.furn.b(-.72, -.18, 0, .67, .18, .06, "black", "tb"); [s.furn.b(-.75 + .29*k - .002, -.2115, .08, -.75 + .29*k + .002, -.21, .85, "black") for k in range(1, 5)]; s.furn.e(-.78, -.25, .86, .8, .25, .89, "granite", .004); s.bowl(s.furn, .45, .02, .89, .13, "ceramic"); s.vase(s.furn, -.5, .03, .89, .17); s.furn.home(); s.p.rect(4.72, 5.7, 6.3, 6.15)
    for x in (5.2, 5.85): s.furn.at(x, 6.4); s.furn.lathe(0, 0, .60, [(0, 0), (.15, 0), (.168, .008), (.172, .022), (.165, .036), (.12, .040), (0, .034)], "oak", 28); s.furn.cyl(0, 0, .014, .6, .014, "black", n=10); s.furn.cyl(0, 0, 0, .014, .17, "black", .165, 28); s.furn.tube([(math.cos(t*.5236)*.13, math.sin(t*.5236)*.13, .26) for t in range(12)], .007, "black", 6, True); s.furn.home()
    s.washer(9.1, 6.7, 0); s.p.rect(8.8, 6.7, 9.4, 7.3); s.furn.box(7.76, 5.13, 9.5, 5.5, .02, 2.1, "oak"); s.p.rect(7.76, 5.13, 9.5, 5.5)
    q0 = len(s.furn.f)
    for z in (.4, .8, 1.2, 1.6):
        s.furn.home(); s.furn.box(9.1, 5.5, 9.5, 6.5, z, z + .025, "oak")
        for k in range(4): s.furn.at(9.31, 5.66 + k * .23); h = .12 + .05 * ((k * 7 + int(z * 10)) % 4); s.furn.r(-.14, -.09, z + .025, .13, .09, z + .025 + h, ("pot", "headb", "lacq", "oak")[(k + int(z * 5)) % 4], .012, 2)
    s.furn.home(); s.furn.redo += range(q0, len(s.furn.f))
    if not lower: s.bed(5.65, .13, 0, 1.6, 1.95, "sage"); s.wardrobe(6.75, 3.19, 180, 1.7, .55); s.curtain(7.5, .25, 7.5, .6)
    else: stairs(s, 3.95, .12, 7.63, 3.2)
    s.bed(12.95, 1.66, 0, 1.75, 2.05, "throw"); s.wardrobe(14.3, 4.97, 180, 1.75, .55); s.tv(12.75, 4.98, 180, 1.0, .25); s.curtain(15.06, 2.3, 15.06, 2.75); s.curtain(15.06, 3.9, 15.06, 4.35); s.rug(12.95, 2.7, 0, 2.7, 1.9); s.art(12.95, 1.65, 0, 1.3, .7, 1.55, "art")
    s.bed(12.1, 5.13, 0, 1.65, 2.0, "sage"); s.wardrobe(9.66, 7.3, 90, 1.75, .55); s.tv(12.5, 8.22, 180, 1.8, .28); s.curtain(10.8, 8.1, 11.25, 8.1); s.curtain(12.45, 8.1, 12.9, 8.1); s.rug(12.1, 6.2, 0, 2.6, 1.7)
    s.wc(8.75, 1.98, 0); s.basin(8.05, 3.79, 180, .5); s.shower(7.76, 2.8, 90); s.wc(10.25, 1.66, 0); s.basin(9.45, 3.79, 180, .5); s.shower(9.2, 2.5, 90); s.wc(14.15, 5.13, 0); s.basin(15.17, 7.25, -90, .5); s.shower(15.17, 6.2, -90, .9, 1); s.towel(13.82, 6.3, 90); s.ac(.13, 4.55, 90); s.ac(10.73, 2.25, 90); s.ac(9.66, 5.72, 90)
    s.lounge(.95, 6.25, 60); s.lounge(2.8, 6.25, -60); s.round(1.87, 6.75); s.plant(.47, 7.05, 1.2, .28, 7); s.plant(4.3, 7.05, 1.1, .28, 8)
    s.curtain(1.05, 5.55, 1.6, 5.55); s.curtain(4.24, 5.55, 4.5, 5.55)
    if WALK or LOD_(): s.int.box(10.72, 1.65, 14.95, 1.658, .0, WT, "accent", "n"); s.int.box(10.62, 5.12, 13.68, 5.128, .0, WT, "accent", "n"); [s.int.box(3.95, .12, 7.63, .128, 0, WT, "accent", "n")] if not lower else None
    r = s.room
    r("Drawing room", "12'0\" × 18'0\"", 2.5, 2.6, .12, .12, 3.83, 5.7, "living"); r("Kitchen and dining", "9'6\" × 15'10.5\"", 5.9, 5.3, 4.72, 3.32, 7.63, 8.23, "kitchen")
    if not lower: r("Bedroom", "12'0\" × 10'0\"", 5.65, 2.3, 3.95, .12, 7.63, 3.2, "bedroom3")
    r("Master bedroom", "14'6\" × 11'0\"", 12.95, 3.9, 10.72, 1.65, 15.18, 5.0, "bedroom"); r("Bedroom", "13'0\" × 10'0\"", 12.1, 7.55, 9.65, 5.12, 13.68, 8.23, "bedroom2"); r("Bathroom", "4'6\" × 8'0\"", 14.5, 6.5, 13.8, 5.12, 15.18, 7.6, "bath"); r("Balcony", "14'6\" × 5'0\"", 2.8, 7.2, .12, 5.8, 4.6, 7.4, "balcony")
    r("Bathroom", "4'6.5\" × 7'0\"", 9.9, 2.9, 9.19, 1.65, 10.6, 3.8); r("Common toilet", "4'3\" × 6'0\"", 8.4, 3.0, 7.75, 1.97, 9.07, 3.8); r("Store", "5'9.5\" × 4'7.5\"", 8.6, 5.9, 7.75, 5.12, 9.53, 6.55); r("Wash yard", "5'9.5\" × 5'1.5\"", 8.6, 7.5, 7.75, 6.67, 9.53, 8.23)
    s.tiles((13.8, 7.58, 15.18, 7.6), (15.16, 5.12, 15.18, 7.58), (9.19, 1.65, 9.21, 3.8), (9.21, 1.65, 10.6, 1.67), (7.75, 1.97, 7.77, 3.8), (7.77, 1.97, 9.07, 1.99))
    return s

def stairs(s, X0, Y0, X1, Y1, z=H, up=True):
    """U stair: up along the right side, landing at the back wall, back along the left."""
    n = 9; rise = z / (2 * n); w = 1.15; run = (Y1 - Y0 - 1.1) / n
    for i in range(n):
        y1 = Y1 - run * i; h = rise * (i + 1); s.int.box(X1 - w, y1 - run, X1, y1, max(0, h - .2), h, "vitrified", s="oak"); y0 = Y0 + 1.1 + run * i; h2 = z / 2 + rise * (i + 1); s.int.box(X0, y0, X0 + w, y0 + run, h2 - .22, h2, "vitrified", n="oak")
        s.p.lines += [f"M{X1-w:.2f} {y1:.2f}H{X1:.2f}", f"M{X0:.2f} {y0:.2f}H{X0+w:.2f}"]
    s.int.box(X0, Y0, X1, Y0 + 1.1, z/2 - .18, z/2, "vitrified"); s.p.rect(X0, Y0, X1, Y0 + 1.1)

def flat3upper():
    """Penthouse upper level, 10th floor."""
    s = Flat("PU"); E = s.ext; W = s.wall; T = "terracotta"
    E.abox(3.83, 0, 7.75, 3.32, -SL, -.1, "slab") if 0 else None
    E.abox(3.83, 3.2, 7.72, 8.3, -SL + .01, 0, "slab"); E.abox(7.72, 1.6, 15.27, 8.3, -SL + .01, 0, "slab"); E.abox(0, 0, 3.83, .12, -SL, 0, "slab")
    W(0, 0, .12, 7.4); E.abox(.12, 0, 7.75, .12, -SL, WT, "white", "b", t="cap", n="beige"); W(7.63, .12, 7.75, 1.95, "e", "beige", [(.3, 1.5, .9, 2.4, "win")]); W(7.75, 1.53, 10.95, 1.65, "n", T, [(10.0, 10.5, 1.5, 2.3, "small")])
    W(.12, 5.68, 4.6, 5.8, "s", "beige", [(.2, 4.5, 0, 2.6, "tall")]); W(4.6, 5.7, 4.72, 8.35, "w", "beige"); W(4.6, 8.23, 10.95, 8.35, "s", "beige", [(5.6, 7.5, .9, 2.45, "win")]); W(10.83, 1.65, 10.95, 8.23, "e", "beige", [(4.3, 6.1, .05, 2.45, "slide")])
    E.abox(0, 7.35, .38, 8.35, -SL, H - SL, "beige"); E.abox(3.85, 7.35, 4.6, 8.35, -SL, H - SL, "beige"); E.abox(4.55, 8.35, 5.6, 8.95, -SL, H - SL, T); E.abox(13.75, 8.35, 14.0, 8.95, -SL, H - SL, T); E.abox(5.6, 8.35, 13.75, 8.93, -.45, 0, "bronze")
    # terrace edge: parapet, rail, corner walls
    E.abox(10.95, 1.53, 15.3, 1.65, -SL, 1.0, T, "b"); E.abox(15.18, 1.65, 15.3, 5.0, -SL, 1.0, T, "b"); E.abox(15.18, 5.0, 15.3, 8.35, -SL, 1.7, T); E.abox(10.95, 8.23, 13.75, 8.35, 0, .55, "teakpanel", "b"); E.abox(13.75, 7.6, 15.18, 8.35, 0, 1.0, "beige", "b"); s.grooves(15.18, 5.2, 15.3, 8.35, "e", top=1.7)
    for z in (.65, .78, .91): E.abox(10.95, 8.28, 13.75, 8.31, z, z + .025, "steel")
    E.abox(15.3, 4.95, 15.9, 5.2, -SL, 1.7, T); E.abox(15.3, 1.45, 15.9, 1.7, -SL, 1.7, T); E.abox(15.3, 1.7, 15.88, 4.95, -.45, 0, "bronze")
    W(7.63, 1.95, 7.75, 8.23, op=[(3.6, 4.4, 0, 2.1, "door")]); W(7.75, 3.4, 10.83, 3.52, op=[(8.4, 9.1, 0, 2.1, "door")]); s.door(7.69, 4.38, .76, False, -1, -1); s.door(9.08, 3.46, .68, True, -1, 1)
    # gallery rail over the double-height room
    for a in ((3.9, .12, 3.9, 5.68), (5.12, 3.3, 7.63, 3.3)): 
        s.rail(*a)
    f = s.floor; f(3.95, 3.32, 7.69, 8.23, "vitrified"); f(7.75, 1.65, 10.83, 3.46, "bathfloor"); f(7.69, 3.46, 10.89, 8.23, "floorwood"); f(10.95, 1.65, 15.18, 8.23, "lawn"); s.p.green.append([10.95, 1.65, 15.18, 7.6])
    for i in range(6): s.int.box(11.25 + .0, 4.35 + i * .3, 12.6, 4.6 + i * .3, .012, .05, "deck")
    s.bed(7.76, 6.2, 90, 1.7, 2.0, "throw"); s.wardrobe(9.5, 8.2, 180, 2.0, .58); s.tv(10.12, 3.53, 0, 1.2, .26); s.wc(10.3, 1.66, 0); s.basin(8.2, 1.66, 0, .8); s.shower(10.82, 2.8, -90, .9, -1); s.towel(7.77, 2.6, 90); s.ac(7.77, 4.95, 90); s.ac(7.62, 7.5, -90); s.rug(9.35, 5.05, 0, 1.7, 2.3)
    s.sofa(7.5, 6.2, -90, 1.8, .86) ; s.round(6.1, 6.2, .4, .36); s.lounge(4.95, 5.8, 75); s.plant(5.1, 7.8, 1.6, .36, 21); s.plant(7.3, 7.7, 1.2, .3, 22)
    s.sofa(13.2, 2.2, 0, 2.1, .85, "linen"); s.sofa(13.2, 6.7, 180, 2.1, .85, "linen"); s.coffee(13.2, 4.15, 0, 1.1, .6); s.plant(11.35, 2.1, 1.7, .42, 23); s.plant(14.8, 2.1, 1.5, .4, 24); s.plant(11.4, 7.7, 1.4, .38, 25); s.plant(14.75, 7.2, 1.7, .42, 26)
    for x in (11.4, 12.2, 13.0): s.leaf.leaves(x, -8.0, .35, .4, .16, .3, 40, .16, seed=int(x * 10))
    if WALK or LOD_(): s.int.box(7.75, 4.46, 7.758, 8.23, 0, WT, "accent", "w")
    r = s.room; r("Upper lounge", "9'6\" × 16'3\"", 6.0, 5.2, 4.72, 3.32, 7.63, 8.23, "lounge"); r("Bedroom", "10'0\" × 15'0\"", 9.2, 5.0, 7.75, 3.52, 10.83, 8.23, "bedroom"); r("Bathroom", "10'0\" × 6'0\"", 9.4, 2.6, 7.75, 1.65, 10.83, 3.4, "bath"); r("Private terrace", "14'0.5\" × 22'1\"", 13.1, 5.3, 10.95, 1.65, 15.18, 8.23, "terrace"); r("Open to below", "12'0\" × 18'0\"", 2.0, 3.0, .12, .12, 3.83, 5.7)
    s.tiles((7.75, 1.65, 7.77, 3.4), (7.77, 1.65, 10.83, 1.67))
    return s

def flat2(name="U2"):
    """2 BHK, tower B. Plan top is the outer face; the entry is at the bottom."""
    s = Flat(name); E = s.ext; W = s.wall; T = "terracotta"
    E.abox(0, .04, 5.62, 6.5, -SL + .01, 0, "slab"); E.abox(1.3, 6.5, 5.62, 7.52, -SL + .01, 0, "slab"); E.abox(5.62, .04, 12.27, 4.46, -SL + .01, 0, "slab"); E.abox(5.62, 4.46, 9.82, 5.8, -SL + .01, 0, "slab"); E.abox(5.62, 5.8, 7.24, 7.52, -SL + .01, 0, "slab")
    W(0, .12, .12, 6.5); W(0, 0, 3.52, .12, "n", "beige", [(.85, 2.7, .6, 2.45, "win")]); W(3.4, .12, 3.52, 1.55); s.wall(3.52, 1.43, 5.5, 1.55, "n", "beige", [(3.6, 5.42, .05, 2.45, "slide")])
    E.abox(5.1, -.6, 5.62, .12, -SL, H - SL, T); W(5.5, .12, 5.62, 3.3, "w", "beige") ; W(5.62, 0, 9.0, .12, "n", "beige", [(6.42, 8.25, .75, 2.45, "win")]); W(9.0, 0, 12.3, .12, "n", "beige", [(9.8, 11.5, .75, 2.45, "win")])
    E.abox(9.0, -.6, 9.12, 0, -SL, H - SL, "bronze"); E.abox(12.05, -.6, 12.3, 0, -SL, H - SL, T); E.abox(5.62, -.58, 12.05, 0, -.45, -SL, "bronze"); s.planter(5.62, -.58, 9.0, 0, "n"); s.planter(9.12, -.58, 12.05, 0, "n")
    W(12.18, .12, 12.3, 4.49, "e", T); E.abox(11.95, .12, 12.18, .75, 0, WT, "white", "b", t="cap"); E.abox(11.95, 3.72, 12.18, 4.37, 0, WT, "white", "b", t="cap"); s.grooves(12.18, .1, 12.3, 4.49, "e")
    W(9.85, 4.37, 12.18, 4.49, "s", T); W(9.73, 4.49, 9.85, 5.83, "e", T, [(5.0, 5.6, 1.4, 2.3, "small")]); W(7.27, 5.71, 9.73, 5.83, "s", T); W(7.15, 5.83, 7.27, 7.43, "e", "beige", [(5.95, 7.3, 1.0, 2.55, "open")]); W(5.5, 7.43, 7.27, 7.55, "s", "beige"); W(1.3, 7.43, 5.5, 7.55, "s", "beige"); E.abox(3.52, -.02, 5.1, .1, -.45, 0, "bronze"); s.rail(3.52, .04, 5.1, .04)
    W(1.3, 5.7, 1.42, 7.43); W(1.42, 5.7, 2.74, 5.82); W(2.62, 4.75, 2.74, 5.7); W(2.62, 6.75, 2.74, 7.43)
    s.int.box(.12, 6.38, .22, 6.5, 0, WT, "white", "b", t="cap"); s.int.box(.22, 6.38, 1.3, 6.5, 2.1, WT, "white", t="cap"); s.p.walls.append([.12, 6.38, .22, 6.5])
    W(9.0, .12, 9.12, 3.3); W(5.62, 3.18, 9.0, 3.3, op=[(5.65, 6.52, 0, 2.1, "door")]); W(7.45, 3.3, 7.57, 4.37, op=[(3.42, 4.3, 0, 2.1, "door")]); W(5.5, 4.37, 9.85, 4.49, op=[(5.66, 6.36, 0, 2.1, "door"), (9.0, 9.7, 0, 2.1, "door")]); W(5.5, 4.49, 5.62, 7.43, op=[(5.88, 6.7, 0, 2.1, "door")]); W(7.45, 4.49, 7.57, 5.71); W(5.62, 5.71, 7.27, 5.83)
    s.door(.24, 6.44, 1.02, True, 1, 1, "walnut", 0 if WALK else 78); s.door(5.68, 3.24, .82, True, 1, 1); s.door(7.51, 4.28, .84, False, -1, -1); s.door(5.68, 4.43, .66, True, 1, -1); s.door(9.68, 4.43, .66, True, -1, 1); s.door(5.56, 5.9, .78, False, 1, 1)
    f = s.floor; f(.12, .12, 3.4, 5.7, "vitrified"); f(.12, 5.7, 1.42, 6.44, "vitrified"); f(3.4, 1.55, 5.56, 5.7, "vitrified"); f(1.42, 5.82, 5.56, 7.43, "vitrified"); f(2.74, 5.7, 5.56, 5.82, "vitrified"); f(5.56, 3.24, 7.51, 4.43, "vitrified"); f(5.62, .12, 9.0, 3.24, "floorwood"); f(9.12, .12, 12.18, 4.37, "floorwood"); f(7.51, 3.3, 9.12, 4.43, "floorwood"); f(5.62, 4.43, 7.45, 5.71, "bathfloor"); f(7.57, 4.43, 9.73, 5.71, "bathfloor"); f(5.56, 5.83, 7.15, 7.43, "bathfloor"); f(3.52, 0, 5.5, 1.43, "deck"); s.p.deck.append([3.52, 0, 5.5, 1.43])
    s.rug(2.2, .95, 0, 2.2, 2.5); s.sofa(2.15, .16, 0, 2.1, .85); s.sofa(.16, 2.1, 90, 2.1, .85, cush=("sage",)); s.coffee(1.75, 2.2, 90, .92, .52); s.side(.55, .55); s.tv(2.0, 5.68, 180, 1.3, .3); s.dining(4.5, 2.95, 90, 1.4, .9, 6); s.art(.12, 4.4, 90, 1.0, 1.0, 1.15, "art"); s.plant(.45, 5.2, 1.4, .3, 31)
    s.counter(4.1, 7.42, 180, 2.7, .6, hob=.0, sink=-1.05, upper=True); s.fridge(3.05, 5.35, 0) if 0 else s.fridge(3.08, 4.74, 0); s.furn.box(1.43, 5.84, 1.85, 7.4, .02, 2.1, "oak"); s.p.rect(1.43, 5.84, 1.85, 7.4)
    s.bed(8.99, 1.65, -90, 1.6, 1.95, "sage"); s.wardrobe(5.64, 1.05, 90, 1.75, .56); s.curtain(6.35, .25, 6.8, .25); s.curtain(7.9, .25, 8.35, .25); s.rug(7.6, .7, 0, 2.0, 1.9); s.bed(12.17, 1.65, -90, 1.6, 1.95, "throw"); s.wardrobe(10.75, 4.36, 180, 1.8, .56); s.tv(9.13, 1.65, 90, 1.25, .26); s.curtain(9.72, .25, 10.15, .25); s.curtain(11.15, .25, 11.6, .25); s.rug(10.7, .7, 0, 2.0, 1.9)
    s.wc(7.44, 4.8, -90); s.basin(5.95, 5.7, 180, .46); s.shower(6.5, 5.7, 180); s.wc(7.58, 4.8, 90); s.basin(9.4, 5.7, 180, .5); s.shower(8.6, 5.7, 180); s.ac(.13, 3.6, 90); s.ac(8.2, 3.17, 180); s.ac(9.13, 2.85, 90); s.washer(6.75, 7.4, 180); s.p.rect(6.45, 6.8, 7.05, 7.4)
    s.lounge(5.36, .72, -90); s.round(4.5, .38, .2, .42)
    if WALK or LOD_(): s.int.box(8.992, .12, 9.0, 3.18, 0, WT, "accent", "e"); s.int.box(12.172, .75, 12.18, 3.72, 0, WT, "accent", "e")
    r = s.room; r("Drawing room", "10'6\" × 18'3\"", 1.9, 3.3, .12, .12, 3.4, 5.7, "living"); r("Dining", "6'11\" × 9'2\"", 4.45, 4.1, 3.4, 1.55, 5.5, 4.4, "dining"); r("Kitchen", "9'0\" × 10'0\"", 4.0, 6.2, 2.74, 4.5, 5.5, 7.43, "kitchen"); r("Bedroom", "11'0\" × 10'0\"", 6.8, 2.3, 5.62, .12, 9.0, 3.18, "bedroom2"); r("Master bedroom", "10'0\" × 13'10.5\"", 10.5, 3.2, 9.12, .12, 12.18, 4.37, "bedroom"); r("Bathroom", "7'0\" × 4'0\"", 8.6, 5.2, 7.57, 4.49, 9.73, 5.71, "bath"); r("Balcony", "6'6\" × 4'6\"", 4.5, .75, 3.52, 0, 5.5, 1.43, "balcony"); r("Common toilet", "6'0\" × 4'0\"", 6.5, 5.1, 5.62, 4.49, 7.45, 5.71); r("Wash yard", "5'0\" × 5'3\"", 6.4, 6.6, 5.62, 5.83, 7.15, 7.43); r("Store", "4'0\" × 5'3\"", 2.1, 6.6, 1.42, 5.82, 2.62, 7.43)
    s.tiles((7.57, 4.49, 7.59, 5.71), (7.59, 5.69, 9.73, 5.71), (5.62, 5.69, 7.43, 5.71), (7.43, 4.49, 7.45, 5.71))
    return s
