"""Cores, podium, roofs, site and city. Site plan coords: origin = tower A foyer centre, X right (south), Y down (west)."""
from kit import *
from flats import Flat, stairs, Plan
G = 3.35; F1 = 3.4; P0 = G + F1      # level heights: ground, first; podium top = level 2 floor
def lvl(n): return 0 if n == 0 else G if n == 1 else P0 + (n - 2) * H
BX, BY = 3.0, -29.7                   # tower B centre in site coords

def core(name, x0, x1, xs, xl, notch=0):
    """x0..xs stair, xs..xl foyer, xl..x1 lifts; y -2.2..2.2"""
    s = Flat(name); E = s.ext; D = 2.2; W = s.wall
    E.abox(x0 + .03, -D + .02, x1 - .03, D - .02, -SL + .01, 0, "slab")
    if notch: E.abox(-1.3, -D - notch, 1.3, -D, -SL, 0, "slab"); E.abox(-1.3, D, 1.3, D + notch, -SL, 0, "slab")
    W(x0, -D, x0 + .12, D, "w", "beige", [(-1.0, 1.0, 1.0, 2.5, "win")]); W(x1 - .12, -D, x1, D, "e", "beige"); W(x0 + .12, -D, x1 - .12, -D + .12, "n", "beige", [] if not notch else [(-1.3, 1.3, 0, WT, "open")]) if notch else None; W(x0 + .12, D - .12, x1 - .12, D, "s", "beige", [(-1.3, 1.3, 0, WT, "open")]) if notch else None
    if not notch: W(x0 + .12, -D, -3.9, -D + .12, "n", "beige"); W(x0 + .12, D - .12, -3.9, D, "s", "beige")
    W(xl, -D + .12, xl + .12, D - .12, op=[(-1.6, -.6, 0, 2.1, "door"), (.6, 1.6, 0, 2.1, "door")]); W(xl + .12, -.06, x1 - .12, .06)
    for y in (-1.1, 1.1): s.int.box(xl + .04, y - .5, xl + .08, y + .5, 0, 2.1, "steel"); s.int.box(xl + .03, y - .005, xl + .04, y + .005, 0, 2.1, "black"); s.int.box(xl + .3, y - .85, x1 - .3, y + .85, .01, .05, "black"); s.p.rect(xl + .3, y - .85, x1 - .3, y + .85); s.p.lines.append(f"M{xl+.3} {y-.85}L{x1-.3} {y+.85}M{x1-.3} {y-.85}L{xl+.3} {y+.85}")
    s.floor(xs, -D + .06, xl, D - .06, "terrazzo")
    if notch: s.floor(-1.3, -D - notch, 1.3, -D + .06, "terrazzo"); s.floor(-1.3, D - .06, 1.3, D + notch, "terrazzo")
    n = 9; r = H / 18; run = (xs - x0 - 1.4) / n
    for i in range(n):
        a = xs - run * i; h = r * (i + 1); s.int.box(a - run, .1, a, D - .12, max(0, h - .2), h, "terrazzo"); b = x0 + 1.4 + run * i; h2 = H / 2 + r * (i + 1); s.int.box(b, -D + .12, b + run, -.1, h2 - .22, h2, "terrazzo"); s.p.lines += [f"M{a:.2f} .1V{D-.12}", f"M{b:.2f} -.1V{-D+.12}"]
    s.int.box(x0 + .12, -D + .12, x0 + 1.4, D - .12, H / 2 - .18, H / 2, "terrazzo"); s.plant(xl - .4, D - .5 if not notch else 0, 1.2, .28, 41); s.room("Lift lobby", "", (xs + xl) / 2, 0, xs, -D, xl, D)
    return s

POOLS = []         # where lamps throw light on the ground: x, y, z, radius, strength
def sconce(E, x, y, dx, dy, z=2.05):
    """Small up-and-down wall light standing off a pier."""
    a = (x + (dx * .005 if dx else -.045), y + (dy * .005 if dy else -.045), x + (dx * .10 if dx else .045), y + (dy * .10 if dy else .045)); E.box(*a, z, z + .22, "frame"); c = ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2)
    for zz in (z - .002, z + .221): E.box(c[0] - .032, c[1] - .032, c[0] + .032, c[1] + .032, zz, zz + .001, "lit")
def podium():
    """Ground and first floor: shops, frames, passage. Site coords."""
    g = Flat("G"); f = Flat("F1"); out = (g, f)
    X0, X1, Y1, Y0, Xi, Yi = -22.8, 15.15, 10.5, -39.5, 2.9, 2.2     # outer extents; inner faces of the L
    def shopglass(s, a, b, c, horiz, z0, z1, n):
        E = s.ext; w = (b - a) / n
        P = [(a, -c, z0), (b, -c, z0), (b, -c, z1), (a, -c, z1)] if horiz else [(c, -b, z0), (c, -a, z0), (c, -a, z1), (c, -b, z1)]; s.glass.face(P, "glass"); o = .35
        Q = [(p[0], p[1] + o, p[2]) if horiz else (p[0] - o, p[1], p[2]) for p in P]; s.glow.face(Q, "glow", [(0, 0), (1, 0), (1, 1), (0, 1)])
        for i in range(n + 1): x = a + w * i; (E.abox(x - .02, c - .03, x + .02, c + .03, z0, z1, "steel") if horiz else E.abox(c - .03, x - .02, c + .03, x + .02, z0, z1, "steel"))
        (E.abox(a, c - .04, b, c + .04, z0, z0 + .06, "steel") if horiz else E.abox(c - .04, a, c + .04, b, z0, z0 + .06, "steel"))
        s.p.win.append([a, c - .05, b, c + .05, "shop"] if horiz else [c - .05, a, c + .05, b, "shop"])
    # slabs
    for s, z in ((g, 0),): s.ext.abox(X0, Yi, X1, Y1, -.45, 0, "terrazzo"); s.ext.abox(Xi, Y0, X1, Yi, -.45, 0, "terrazzo"); s.ext.abox(X0, Y1, X1 - 1, Y1 + .4, -.45, -.22, "terrazzo"); s.ext.abox(X1, Y0, X1 + .4, Y1 - 1, -.45, -.22, "terrazzo")
    f.ext.abox(X0, Yi, X1, Y1, -SL, 0, "slab"); f.ext.abox(Xi, Y0, X1, Yi, -SL, 0, "slab"); f.ext.abox(-10.95, -10.5, 2.9, -2.2, -SL, 0, "slab"); f.ext.abox(-6.3, -39.5, 2.9, -19.9, -SL, 0, "slab") if 0 else None
    # back walls
    for s, hh in ((g, G - SL), (f, F1 - SL)):
        s.wall(X0, Yi, -7.65, Yi + .12, "n", "beige", z1=hh); s.wall(X0, Yi + .12, X0 + .12, Y1 - .3, "w", "beige", z1=hh); s.wall(Xi, Y0 + .12, Xi + .12, -31.9, "w", "beige", z1=hh); s.wall(Xi, -27.5, Xi + .12, -2.2, "w", "beige", z1=hh); s.wall(Xi, Y0, X1, Y0 + .12, "n", "beige", z1=hh)
    # shops: ground
    wd = [4.42, 3.24, 3.7, 3.56, 3.77, 3.77, 3.77, 3.77, 3.1, 4.4]; k = (X1 - X0) / sum(wd); x = X0; sz = ["14'6\" × 27'0\"", "10'7.5\" × 27'0\"", "12'1.5\" × 27'0\"", "11'8\" × 27'0\"", "12'4.5\" × 27'0\"", "12'4.5\" × 27'0\"", "12'4.5\" × 27'0\"", "12'4.5\" × 26'9.5\"", "10'2\" × 26'9.5\"", "14'5.5\" × 26'9.5\""]
    for i, w in enumerate(wd):
        w *= k; g.room(f"Shop {i+1}", sz[i], x + w/2, 6.2, x + .1, Yi, x + w - .1, Y1)
        if i: g.wall(x - .06, Yi + .12, x + .06, Y1 - .5)
        g.floor(x + .06, Yi + .12, x + w - .06, Y1 - .4, "vitrified"); x += w
    ys = [2.2, -.9, -3.84, -7.05, -10.2, -13.26, -16.4, -19.5, -23.9, -27.5, -31.9, -35.05, -39.4]; nm = [11, 12, None, 13, 14, 15, 16, 17, 18, 19, 20, 21]; sd = {11: "32'9.5\" × 9'7.5\"", 12: "32'9.5\" × 9'9.5\"", 13: "39'11\" × 10'6.5\"", 14: "39'11\" × 10'3\"", 15: "39'11\" × 10'0.5\"", 16: "39'11\" × 10'3\"", 17: "39'11\" × 14'3\"", 18: "39'11\" × 10'0\"", 19: "25'11\" × 14'4.5\"", 20: "39'11\" × 10'0\"", 21: "39'11\" × 14'5\""}
    for a, b, n in zip(ys, ys[1:], nm):
        xl = 5.2 if n in (11, 12) else 7.3 if n == 19 else Xi + .12
        g.wall(xl, b - .06, X1 - .5, b + .06) if b > -39 else None; g.floor(xl, b + .06, X1 - .4, a - .06, "vitrified" if n else "terrazzo")
        if n: g.room(f"Shop {n}", sd[n], (xl + X1) / 2, (a + b) / 2, xl, b, X1, a)
    g.wall(7.18, -31.9, 7.3, -27.5); g.wall(5.2, -2.2, 5.32, 2.2, plan=False)
    # shops: first floor, 3 m passage on the outside
    Px = X1 - 3.0; Py = Y1 - 3.0
    f1 = [(-22.8, -3.95, "Shop 101", "61'3.5\" × 27'0\"", Y1), (-3.95, -.1, "Shop 102", "12'4.5\" × 17'2\"", Py), (-.1, 3.75, "Shop 103", "12'4.5\" × 17'2\"", Py), (3.75, 7.6, "Shop 104", "12'4.5\" × 16'11.5\"", Py), (7.6, Px, "Shop 105", "14'9\" × 16'11.5\"", Py)]
    for a, b, n, d, yy in f1:
        f.room(n, d, (a + b) / 2, 5.4, a, Yi, b, yy); f.floor(a + .06, Yi + .12, b - .06, yy, "vitrified")
        if a > X0: f.wall(a - .06, Yi + .12, a + .06, Y1 - .4 if n == "Shop 102" else yy)
    fy = [(2.2, -.9, 106, "22'11.5\" × 9'7.5\"", 5.2), (-.9, -3.84, 107, "22'11.5\" × 9'9.5\"", 5.2), (-7.05, -10.2, 108, "30'0.5\" × 10'6.5\"", 3.02), (-10.2, -13.26, 109, "30'0.5\" × 10'3\"", 3.02), (-13.26, -16.4, 110, "30'0.5\" × 10'0.5\"", 3.02), (-16.4, -19.5, 111, "30'0.5\" × 10'3\"", 3.02), (-19.5, -23.9, 112, "30'0.5\" × 14'3\"", 3.02), (-23.9, -27.5, 113, "30'0.5\" × 10'0\"", 3.02), (-27.5, -31.9, 114, "16'0.5\" × 14'4.5\"", 7.3), (-31.9, -39.4, 115, "39'8.5\" × 24'5.5\"", 3.02)]
    for a, b, n, d, xl in fy:
        xr = X1 - .4 if n == 115 else Px; f.room(f"Shop {n}", d, (xl + xr) / 2, (a + b) / 2, xl, b, xr, a); f.floor(xl, b + .06, xr, a - .06, "vitrified"); f.wall(xl, b - .06, xr, b + .06) if b > -39 else None
    f.floor(-3.95, Py, X1 - .1, Y1 - .1, "terrazzo"); f.floor(Px, -31.9, X1 - .1, Py, "terrazzo")
    # glazing
    bays = [(-22.8, -15.35), (-15.35, -7.65), (-7.65, 0), (0, 7.75), (7.75, 13.9)]
    for i, (a, b) in enumerate(bays):
        m = a + (b - a) * (.62 if i < 2 else .3 if i == 2 else .55); shopglass(g, a + .35, m - .32, Y1 - .5, True, .1, G - .5, 4); shopglass(g, m + .32, b - .35, Y1 - .5, True, .1, G - .5, 3); g.ext.abox(m - .32, Y1 - .75, m + .32, Y1 - .35, 0, G - SL, "beige", t="cap")
    shopglass(f, -22.45, -15.7, Y1 - .45, True, .1, F1 - .6, 14); shopglass(f, -15.0, -4.0, Y1 - .45, True, .1, F1 - .6, 22); f.ext.abox(-4.0, Y1 - .7, -3.4, Y1 - .3, 0, F1 - SL, "beige", t="cap")
    for a, b, *_ in f1[1:]: shopglass(f, a + .1, b - .1, Py, True, .1, 2.7, 4)
    f.wall(Px - .06, Yi + .12, Px + .06, Py + .06)      # shop 105 has a solid side towards the passage, as in the brochure
    for a, b, n, d, xl in fy: shopglass(f, b + .1, a - .1, Px if n != 115 else X1 - .45, False, .1, 2.7, 4 if n != 115 else 8)
    f.rail(-3.4, Y1 - .12, X1 - 1.2, Y1 - .12); f.rail(X1 - .12, -31.8, X1 - .12, Y1 - 1.2)
    by = [9.2, 2.6, -4.5, -11.6, -18.7, -25.8, -32.9, -39.5]
    for a, b in zip(by, by[1:]):
        m = (a + b) / 2; shopglass(g, b + .35, m - .3, X1 - .5, False, .1, G - .5, 3); shopglass(g, m + .3, a - .35, X1 - .5, False, .1, G - .5, 3); g.ext.abox(X1 - .75, m - .3, X1 - .35, m + .3, 0, G - SL, "beige", t="cap")
        f.ext.abox(X1 - .6, m - .25, X1 - .25, m + .25, 0, F1 - SL, "beige", t="cap")
    for a in (0.0, 7.75): f.ext.abox(a + 1.8, Y1 - .6, a + 2.4, Y1 - .25, 0, F1 - SL, "beige", t="cap")
    # portal frames, terracotta beams
    for s, z0, z1, top in ((g, -.45, G - SL, 0), (f, -SL, F1 - SL, 1)):
        for i, (a, b) in enumerate(bays):
            for x in (a, b - .3): s.ext.abox(x, Y1 - .5, x + .3, Y1 + .7, z0, z1, "bronze")
            if top: s.ext.abox(a, Y1 - .5, b, Y1 + .7, z1 - .02, z1 + .3, "bronze"); s.ext.abox(a + .3, Y1 - .4, b - .3, Y1 + .2, z1 - .45, z1 - .02, "terracotta")
            else: s.ext.abox(a + .3, Y1 - .4, b - .3, Y1 + .3, z1 - .35, z1 + SL + .25, "terracotta")
        for a, b in zip(by, by[1:]):
            for y in (a, b + .3): s.ext.abox(X1 - .5, y - .3, X1 + .7, y, z0, z1, "bronze")
            if top: s.ext.abox(X1 - .5, b, X1 + .7, a, z1 - .02, z1 + .3, "bronze"); s.ext.abox(X1 - .4, b + .3, X1 + .2, a - .3, z1 - .45, z1 - .02, "terracotta")
            else: s.ext.abox(X1 - .4, b + .3, X1 + .3, a - .3, z1 - .35, z1 + SL + .25, "terracotta")
        # rounded corner
        R = 1.3; cx, cy = X1 + .3 - R, -(Y1 + .3 - R)
        def arc(za, zb, mat, r=R, a0=-90, a1=0, n=10):
            for i in range(n):
                t0, t1 = [math.radians(a0 + (a1 - a0) * j / n) for j in (i, i + 1)]; p, q = (cx + r*math.cos(t0), cy + r*math.sin(t0)), (cx + r*math.cos(t1), cy + r*math.sin(t1)); s.ext.face([(*p, za), (*q, za), (*q, zb), (*p, zb)], mat); s.ext.face([(cx, cy, zb), (*p, zb), (*q, zb)][:3], mat)
        if top: arc(z1 - .45, z1 + .3, "terracotta", R + .12); arc(0, 1.05, "beige")
        else: arc(z0, z1 - .3, "beige"); arc(z1 - .35, z1 + SL + .25, "terracotta", R + .12)
    for i, (a, b) in enumerate(bays):
        for k in range(3): x = a + (b - a) * (k + .5) / 3; g.ext.box(x - .07, Y1 - .05, x + .07, Y1 + .09, G - SL - .36, G - SL - .35, "lit", "t"); POOLS.append([x, -(Y1 + .5), -.40, 1.9, .55])
        for x in (a + .15, b - .15): sconce(g.ext, x, Y1 + .7, 0, 1)
    for a, b in zip(by, by[1:]):
        for k in range(3): y = b + (a - b) * (k + .5) / 3; g.ext.box(X1 - .05, y - .07, X1 + .09, y + .07, G - SL - .36, G - SL - .35, "lit", "t"); POOLS.append([X1 + .5, -y, -.40, 1.9, .55])
        for y in (a - .15, b + .15): sconce(g.ext, X1 + .7, y, 1, 0)
    # stilts, ramp, foyers on the open side
    for x in (-10.6, -7.7, -4.4, -.6): 
        for y in (-10.2, -6.0): g.ext.abox(x, y, x + .3, y + .75, -.2, G - SL, "beige", t="cap")
    for x in (-9.0, -5.6, -1.8):
        for y in (-39.0, -34.6, -25.2, -20.8): g.ext.abox(x, y, x + .3, y + .75, -.2, G - SL, "beige", t="cap")
    r = g.ext; r.abox(-18.3, -16.9, 2.85, -16.7, -.2, .9, "beige"); r.abox(-18.3, -10.6, 2.85, -10.4, -.2, .9, "beige")
    r.face([(-18.3, 10.6, -.18), (2.85, 10.6, -2.9), (2.85, 16.7, -2.9), (-18.3, 16.7, -.18)], "pavers"); g.p.rect(-18.3, -16.9, 2.85, -10.4)
    return g, f

def terraces():
    """Level 2 roof of the podium around the towers."""
    s = Flat("T2"); E = s.ext
    E.abox(-22.8, 2.2, -14.0, 10.5, -SL, .02, "slab", t="terrazzo"); E.abox(5.2, -10.5 + 6.6, 15.15, 3.9, -SL, .02, "slab", t="terrazzo"); E.abox(2.9, -21.0, 15.15, -10.4, -SL, .02, "slab", t="terrazzo"); E.abox(7.3, -32.5, 15.15, -27.0, -SL, .02, "slab", t="terrazzo")
    def par(x0, y0, x1, y1): E.abox(x0, y0, x1, y1, 0, .55, "teakpanel", t="cap"); [E.abox(x0 + .03, y0 + .03, x1 - .03, y1 - .03, z, z + .025, "steel") for z in (.66, .77, .88)]
    par(-22.8, 10.3, -15.3, 10.5); par(-22.8, 2.2, -22.6, 10.3); par(14.95, -3.6, 15.15, 3.6); par(14.95, -20.2, 15.15, -10.6); par(14.95, -32.0, 15.15, -27.3)
    for x, y, h in ((-21.8, 9.4, 1.7), (-21.8, 3.2, 1.4), (-16.4, 9.5, 1.5), (13.9, -19.2, 1.6), (13.9, -11.5, 1.6), (4.0, -19.5, 1.4), (13.9, 2.4, 1.4), (13.9, -2.4, 1.6), (13.9, -28, 1.4)): s.plant(x, y, h, .42, int(x * 3 + y * 7) & 255)
    s.sofa(-19.6, 4.0, 0, 2.1, .85, "linen"); s.coffee(-19.6, 5.6, 0); s.lounge(-20.9, 6.6, 60); s.lounge(-18.4, 6.6, -60); s.sofa(9.2, -18.6, 0, 2.1, .85, "linen"); s.coffee(9.2, -17.0, 0); s.lounge(7.9, -15.8, 60); s.lounge(10.5, -15.8, -60)
    return s

def head(s, x0, x1, z=2.6):
    """Lift and stair head above a roof."""
    E = s.ext; E.abox(x0, -2.2, x1, 2.2, 0, z, "beige"); E.abox(x0 - .1, -2.3, x1 + .1, 2.3, z, z + .16, "bronze"); E.abox(x1 - 2.2, -1.6, x1 - .3, 1.6, z + .16, z + 1.5, "slab"); E.abox(-1.0, 2.2, 0, 2.24, 0, 2.1, "walnut")
def roofA():
    s = Flat("RA"); E = s.ext; T = "terracotta"
    for sx in (1, -1):
        for sy in (1, -1):
            def B(a, b, c, d, *r, **k): E.abox(min(a*sx, c*sx), min(b*sy, d*sy), max(a*sx, c*sx), max(b*sy, d*sy), *r, **k)
            B(0, 2.2, 7.75, 10.55, -SL, 0, "slab", t="terrazzo"); B(7.75, 3.73, 10.95, 10.55, -SL, 0, "slab", t="terrazzo"); B(0, 10.35, 4.6, 10.55, 0, .25, "bronze"); B(5.6, 10.35, 10.95, 10.55, 0, 1.75, "beige"); B(10.75, 3.73, 10.95, 10.35, 0, 1.0, "beige"); B(7.65, 3.73, 10.75, 3.93, 0, 1.0, T); B(7.55, 2.2, 7.75, 3.73, 0, 1.0, "beige"); B(5.2 if sx > 0 else 7.6, 2.2, 7.55 if sx > 0 else 7.62, 2.4, 0, 1.0, "beige")
            B(4.55, 10.4, 5.6, 11.15, -SL, 2.25, T); B(13.75, 10.55, 14.0, 11.15, -SL, 2.25, T); B(5.6, 10.42, 13.75, 11.13, 1.95, 2.24, T); B(5.6, 10.55, 13.75, 11.13, -.45, 0, "bronze")
            for i in range(28): x = i * .165; B(x, 10.42, x + .02, 10.44, .25, 1.1, "steel")
            B(0, 10.41, 4.6, 10.45, 1.1, 1.14, "steel")
    head(s, -7.65, 5.2)
    return s
def roofB(full):
    """full=False: level 9 terrace over the front homes. True: roof over the rear homes. Tower B local coords."""
    s = Flat("RB2" if full else "RB1"); E = s.ext; T = "terracotta"; sx = -1 if full else 1
    for sy in (1, -1):
        def B(a, b, c, d, *r, **k): E.abox(min(a*sx, c*sx), min(b*sy, d*sy), max(a*sx, c*sx), max(b*sy, d*sy), *r, **k)
        B(0, 2.2, 5.62, 9.75, -SL, 0, "slab", t="terrazzo"); B(5.62, 5.26, 12.3, 9.75, -SL, 0, "slab", t="terrazzo"); B(5.62, 3.92, 10.2, 5.26, -SL, 0, "slab", t="terrazzo"); B(5.62, 2.2, 7.27, 3.92, -SL, 0, "slab", t="terrazzo")
        B(0, 9.55, 12.3, 9.75, 0, .55, "teakpanel", t="cap"); B(12.1, 5.26, 12.3, 9.55, 0, 1.0, T); B(9.85, 5.26, 12.1, 5.38, 0, 1.0, T); B(9.73, 3.92, 9.85, 5.26, 0, 1.0, T); B(7.27, 3.92, 9.73, 4.04, 0, 1.0, T); B(7.15, 2.2, 7.27, 3.92, 0, 1.0, "beige"); B(4.3 if not full else 7.1, 2.2, 7.15, 2.32, 0, 1.0, "beige")
        for z in (.66, .77, .88): B(0, 9.63, 12.1, 9.66, z, z + .025, "steel")
        B(5.1, 9.75, 5.62, 10.35, -SL, 1.0, T); B(12.05, 9.75, 12.3, 10.35, -SL, 1.0, T); B(5.62, 9.75, 12.05, 10.33, -.45, 0, "bronze")
        if not full:
            s.sofa(8.8, sy * 6.0 if sy > 0 else -6.0, 0 if sy > 0 else 180, 2.1, .85, "linen"); s.coffee(8.8, 7.4 if sy > 0 else -7.4, 0 if sy > 0 else 180); s.plant(11.5, sy * 9.0, 1.6, .42, 61 + sy); s.plant(11.5, sy * 5.9, 1.4, .4, 65 + sy); s.plant(.8, sy * 9.0, 1.5, .4, 68 + sy)
    if full: head(s, -7.2, 4.3)
    return s

# ---------- site ----------
def tree(name, h, kind, seed):
    """Trunk and limbs as tubes, crown as sprigs drawn on cards."""
    m = Mod(name); r = random.Random(seed); top = h * .80; P = [Vector((0, 0, -.05)), Vector((r.uniform(-.08, .08), r.uniform(-.08, .08), h * .3)), Vector((r.uniform(-.18, .18), r.uniform(-.18, .18), h * .58)), Vector((r.uniform(-.2, .2), r.uniform(-.2, .2), top))]
    for (a, b), q in zip(zip(P, P[1:]), ((.105, .075), (.075, .05), (.05, .018))):
        n = 8; d = (b - a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); R = [[p + (u * math.cos(6.2832 * k / n) + v * math.sin(6.2832 * k / n)) * w for k in range(n)] for p, w in ((a, q[0]), (b, q[1]))]; m.quads(R, "bark", None, True)
    at = lambda t: P[0].lerp(P[1], t / .38) if t < .38 else P[1].lerp(P[2], (t - .38) / .34) if t < .72 else P[2].lerp(P[3], (t - .72) / .28)
    if kind == "tier":           # layered crown, as drawn in the brochure
        for k in range(5):
            t = .50 + .115 * k; R = h * (.30 - .036 * k)
            for j in range(6):
                a = j * 1.047 + k * .5 + r.uniform(-.2, .2); o = at(min(t, 1)); L = R * r.uniform(.8, 1.1); e = o + Vector((math.cos(a) * L * .8, math.sin(a) * L * .8, h * .035)); m.tube([o, e], .014, "bark", 4); m.cards(e.x * .92, e.y * .92, e.z + .05, L * .48, L * .48, .16, 7, .92, "foliage", seed * 100 + k * 10 + j)
        m.cards(P[3].x, P[3].y, h * .93, .35, .35, .3, 10, .85, "foliage", seed * 7)
    else:
        for k in range(9):
            a = k * 2.39996 + r.uniform(-.3, .3); o = at(.50 + .055 * k); L = h * r.uniform(.17, .25); e = o + Vector((math.cos(a) * L, math.sin(a) * L, h * .12)); m.tube([o, e], .018, "bark", 4); m.cards(e.x, e.y, e.z + .1, h * .135, h * .135, h * .10, 13, h * .17, "foliage", seed * 50 + k)
        m.cards(P[3].x, P[3].y, h * .90, h * .14, h * .14, h * .09, 16, h * .17, "foliage", seed * 9)
    return m
def shrub(name, n=20, r=.40, h=.40, fl=False, seed=1): m = Mod(name); m.cards(0, 0, h * .82, r * .72, r * .72, h * .28, n, .66, "bloom" if fl else "foliage", seed); return m
def car(name, mat, suv=False):
    """Body lofted through cross-sections, with real glasshouse, wheel arches and rims. Front is -x."""
    m = Mod(name); u = .16 if suv else 0; S = [(-2.17, .52, .74), (-2.12, .74, .82), (-1.95, .86 + u, .87), (-1.60, .93 + u, .895), (-1.18, 1.00 + u, .90), (-.95, 1.13 + u, .90), (-.50, 1.40 + u, .90), (-.10, 1.47 + u, .90), (.45, 1.475 + u, .90), (.95, 1.41 + u, .90), (1.35, 1.24 + u * 1.7, .895), (1.70, 1.03 + u * 2, .88), (1.98, .97 + u * 2, .86), (2.12, .82 + u, .83), (2.17, .56, .75)]; belt = .93 + u; G = []
    for x, U, w in S:
        lo = .24 if abs(x) < 2 else .32
        if U > belt + .06: k = min(1, (U - belt) / .5); R = [(0, lo), (w * .80, lo), (w * .975, lo + .10), (w, .56), (w * .99, .80), (w * .965, belt), (w * (.965 - .24 * k), U - .055), (w * (.90 - .26 * k), U - .012), (w * .32, U + .012), (0, U + .016)]
        else: R = [(0, lo), (w * .80, lo), (w * .975, lo + .10), (w, .56), (w * .99, min(.80, U - .10)), (w * .975, U - .065), (w * .94, U - .030), (w * .84, U - .006), (w * .32, U + .012), (0, U + .016)]
        G.append([(x, -y, z) for y, z in R])
    for i in range(len(G) - 1):
        for j in range(9):
            hi = min(S[i][1], S[i + 1][1]) > belt + .06; near = max(S[i][1], S[i + 1][1]) > belt + .06; win = j == 5 and near and i not in (4, 11); scr = j in (7, 8) and (i in (5,) or i in (9, 10)) or j == 6 and i in (5, 9, 10) and False
            mm = "carglass" if win or scr else mat; P = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]; m.face(P, mm); m.face([(q[0], -q[1], q[2]) for q in P[::-1]], mm)
    for g, sg in ((G[0], 1), (G[-1], -1)): L = g + [(q[0], -q[1], q[2]) for q in g[-2:0:-1]]; m.face(L if sg < 0 else L[::-1], mat)
    m.b(-2.185, -.55, .36, -2.165, .55, .52, "black", "e"); m.b(-2.18, -.50, .60, -2.166, .50, .68, "black", "e")
    for sg in (-1, 1):
        m.b(-2.165, sg * .52, .66, -2.06, sg * .80, .77, "lamp"); m.b(2.06, sg * .52, .72 + u, 2.165, sg * .81, .84 + u, "tail"); m.b(-.86, sg * .90, .98 + u, -.70, sg * 1.03, 1.10 + u, mat)
        for x in (-1.36, 1.34):
            T0 = m.T; m.T = Matrix.Translation((x, sg * .80, .335)) @ Matrix.Rotation(math.radians(-90 * sg), 4, "X"); m.lathe(0, 0, 0, [(.375, .102), (.375, .088), (0, .088)], "black", 24); m.lathe(0, 0, 0, [(.33, -.10), (.335, .0), (.33, .10), (.30, .115), (.20, .10)], "tyre", 24); m.lathe(0, 0, 0, [(.215, .108), (.20, .105), (.17, .092), (.06, .092), (.05, .100), (0, .098)], "steel", 24)
            for k in range(5): a = k * 1.2566; c_, s_ = math.cos(a), math.sin(a); m.face([(c_*.05 - s_*.028, s_*.05 + c_*.028, .106), (c_*.05 + s_*.028, s_*.05 - c_*.028, .106), (c_*.205 + s_*.018, s_*.205 - c_*.018, .110), (c_*.205 - s_*.018, s_*.205 + c_*.018, .110)], "steel")
            m.T = T0
    return m

def site():
    s = Mod("SITE"); z = -.45; q = lambda a, b, c, d, zz, m: s.face([(a, -d, zz), (c, -d, zz), (c, -b, zz), (a, -b, zz)], m)
    q(-31.3, -45.8, 23.2, 18.05, z - .02, "pavers"); q(-31.0, -45.5, -15.5, -23.5, z + .03, "lawn"); q(-30.7, -33.5, -24.1, -24.4, z + .05, "terrazzo")
    q(-15.4, -45.6, 2.7, -40.2, z + .0, "asphalt"); q(-31.0, -23.0, -7.0, -17.2, z, "asphalt"); q(-31.0, -17.2, -25.0, 17.8, z, "asphalt")
    q(-140, 18.4, 150, 36.4, z - .12, "asphalt"); q(23.6, -150, 41.6, 18.4, z - .12, "asphalt")
    s.box(-31.3, 18.05, 21.0, 18.4, z - .12, z + .06, "kerb"); s.box(23.2, -45.8, 23.6, 15.5, z - .12, z + .06, "kerb")
    for i in range(-24, 26): s.box(i * 6, 27.3, i * 6 + 3, 27.45, z - .118, z - .112, "paintline", "b")
    for i in range(-24, 2): s.box(32.5, i * 6, 32.65, i * 6 + 3, z - .118, z - .112, "paintline", "b")
    for x in [-20 + 5.3 * i for i in range(7)]: s.box(x, 12.4, x + .1, 17.4, z - .015, z - .008, "paintline", "b")
    for y in [-37 + 5.3 * i for i in range(9)]: s.box(17.4, y, 22.4, y + .1, z - .015, z - .008, "paintline", "b")
    P = {"tierA": [], "tierB": [], "round": [], "shrub": [], "bloom": [], "carwhite": [], "carsilver": [], "cardark": [], "suv": [], "citytree": []}; r = random.Random(4)
    def island(a, b, c, d):
        s.box(a, b, c, d, z - .02, z + .32, "beige"); s.box(a + .1, b + .1, c - .1, d - .1, z + .32, z + .33, "soil"); L = max(c - a, d - b); n = int(L / .55)
        for i in range(n): f = (i + .5) / n; x, y = (a + (c - a) * f, (b + d) / 2) if c - a > d - b else ((a + c) / 2, b + (d - b) * f); P["bloom" if i % 6 == 2 else "shrub"].append([x + r.uniform(-.1, .1), -y, z + .3, r.uniform(0, 6), r.uniform(.9, 1.2)])
    for i, x in enumerate((-15.6, -8.0, -.2, 7.4)): island(x - 1.6, 13.0, x + 1.6, 14.3); P["tierA" if i % 2 else "tierB"].append([x, -13.65, z + .3, i * 1.7, r.uniform(.95, 1.15)])
    for i, y in enumerate((-36.0, -26.2, -16.0, -6.4, 2.4)): island(17.9, y - 1.6, 19.2, y + 1.6); P["tierB" if i % 2 else "tierA"].append([18.55, -y, z + .3, i * 2.1, r.uniform(.95, 1.15)])
    # planted corner
    for i in range(16):
        a = math.radians(-88 + 86 * i / 15); x, y = 13.6 + 7.4 * math.cos(a), -10.4 + 5.9 * math.sin(a); P["bloom" if i % 5 == 0 else "shrub"].append([x, y, z + .2, i, 1.25])
        a2 = math.radians(-88 + 86 * (i + 1) / 15)
        if i < 15:
            for R0, R1 in ((1.09, 1.12), (.88, .91)): p = lambda t, R: (13.6 + 7.4 * R * math.cos(t), -10.4 + 5.9 * R * math.sin(t)); a_, b_, c_, d_ = p(a, R0), p(a, R1), p(a2, R1), p(a2, R0); s.face([(*a_, z + .3), (*b_, z + .3), (*c_, z + .3), (*d_, z + .3)], "beige"); s.face([(*b_, z), (*c_, z), (*c_, z + .3), (*b_, z + .3)], "beige"); s.face([(*d_, z), (*a_, z), (*a_, z + .3), (*d_, z + .3)], "beige")
    P["tierA"].append([18.6, -14.4, z, 2, .8])
    # boundary, hedges, trees along the back
    s.box(-31.5, -46.0, 23.2, -45.8, z, z + 1.6, "beige"); s.box(-31.5, -45.8, -31.3, 11.0, z, z + 1.6, "beige"); s.box(-31.5, 11.0, -31.3, 12.0, z, z + 2.6, "beige"); s.box(-31.5, 16.8, -31.3, 18.0, z, z + 2.6, "beige"); s.box(-31.45, 11.2, -31.35, 11.8, z + .4, z + 2.2, "yellow")
    for i in range(9): P["round" if i % 3 else "tierB"].append([-30.4 + i * 6.4, 44.9, z, i * 1.3, r.uniform(.8, 1.1)])
    for i in range(9): P["round" if i % 2 else "tierA"].append([-30.4, 22 - i * 4.4 - 1, z, i * .9, r.uniform(.75, 1.0)])
    for i in range(27): P["shrub"].append([-15.7, 45.0 - i * .8, z, i, 1.1]); 
    for i in range(18): P["shrub"].append([-30.8 + i * .85, 23.7, z, i, 1.1])
    # lawn: gazebos, benches, play
    for gx, gy in ((-18.5, 31.3), (-18.5, 27.0)):
        s.box(gx - 1.6, -gy - 1.4, gx + 1.6, -gy + 1.4, z + .03, z + .2, "deck")
        for a in (-1.45, 1.35):
            for b in (-1.25, 1.15): s.box(gx + a, -gy + b, gx + a + .1, -gy + b + .1, z + .2, z + 2.6, "bronze")
        for i in range(9): s.box(gx - 1.75, -gy - 1.55 + i * .37, gx + 1.75, -gy - 1.45 + i * .37, z + 2.68, z + 2.8, "teakpanel")
        s.box(gx - 1.6, -gy - 1.35, gx + 1.6, -gy - 1.25, z + 2.58, z + 2.68, "bronze"); s.box(gx - 1.6, -gy + 1.25, gx + 1.6, -gy + 1.35, z + 2.58, z + 2.68, "bronze"); s.box(gx - 1.2, -gy - 1.1, gx + 1.2, -gy - .7, z + .55, z + .62, "oak")
    for bx in (-28.5, -25.5): [s.box(bx - .9, -by - .22, bx + .9, -by + .22, z + .45, z + .52, "oak") for by in (36.5, 34.4)]
    s.cyl(-29.4, 31.0, z, z + 1.4, .8, "yellow", n=20); s.face([(-28.9, 30.6, z + 1.35), (-26.4, 30.6, z + .15), (-26.4, 31.4, z + .15), (-28.9, 31.4, z + 1.35)], "terracotta")
    for px, py in ((-25.2, 28.6), (-25.3, 25.8)): s.cyl(px, py, z + .05, z + .35, .8, "terracotta", n=20); s.cyl(px, py, z + .35, z + .4, .5, "yellow", n=20)
    # cars
    slots = [(-17.4, 15.1), (-12.0, 15.1), (-6.6, 15.1), (3.8, 15.1)]
    for (x, y), k in zip(slots, ("carsilver", "carwhite", "suv", "cardark")): P[k].append([x, -y, z, math.pi / 2 + .02, 1])
    for y, k in ((-31.0, "carwhite"), (-21.2, "suv"), (-11.0, "carsilver"), (-1.8, "carwhite"), (6.6, "cardark")): P[k].append([20.0, -y, z, math.pi, 1])
    for x, y, a, k in ((-60, 23.2, 0, "carwhite"), (48, 31.6, math.pi, "carsilver"), (28, -52, math.pi / 2, "cardark"), (37, -80, -math.pi / 2, "carwhite")): P[k].append([x, -y, z - .12, a, 1])
    # footpath along both roads, street lamps, low lights in the planting, seats
    q(-31.3, 18.4, 23.6, 20.3, z + .03, "pavers"); s.cbox(-31.3, 20.3, 25.6, 20.5, z - .12, z + .04, "kerb", "x", .02); q(23.6, -45.8, 25.4, 20.3, z + .03, "pavers"); s.cbox(25.4, -45.8, 25.6, 20.3, z - .12, z + .04, "kerb", "y", .02); q(-31.0, 19.2, 24.3, 19.5, z + .034, "tactile"); q(24.3, -45.5, 24.6, 19.5, z + .034, "tactile")
    def lamp(x, y, dx, dy, h=6.2):
        s.cyl(x, -y, z, z + .5, .085, "frame", .075, 10); s.cyl(x, -y, z + .5, z + h, .055, "frame", .035, 10); s.tube([(x, -y, z + h - .05), (x + dx * .5, -(y + dy * .5), z + h + .18), (x + dx * 1.3, -(y + dy * 1.3), z + h + .22)], .03, "frame", 6); X, Y = x + dx * 1.5, y + dy * 1.5; s.box(X - .28 * abs(dx) - .1, Y - .28 * abs(dy) - .1, X + .28 * abs(dx) + .1, Y + .28 * abs(dy) + .1, z + h + .19, z + h + .26, "frame"); s.box(X - .22 * abs(dx) - .07, Y - .22 * abs(dy) - .07, X + .22 * abs(dx) + .07, Y + .22 * abs(dy) + .07, z + h + .183, z + h + .19, "lit", "t"); POOLS.append([X, -Y, z - .09, 6.0, .75])
    for x in (-26, -11, 4, 19): lamp(x, 20.0, 0, 1)
    for y in (-38, -23, -8, 7): lamp(25.1, y, 1, 0)
    def bollard(x, y): s.cyl(x, -y, z, z + .72, .05, "frame", .05, 10); s.cyl(x, -y, z + .60, z + .67, .052, "lit", .052, 10, False); POOLS.append([x, -y, z + .02, 1.3, .8])
    for x in (-18.6, -11.2, -3.9, 3.6, 10.6): bollard(x, 11.85)
    for y in (-37.8, -31.0, -21.2, -11.4, -2.0, 5.4): bollard(16.6, y)
    for x, y, ry in ((-11.8, 12.6, 0), (3.6, 12.6, 0), (17.3, -21.2, 1), (17.3, -2.0, 1)):
        a, b = (.8, .22) if not ry else (.22, .8)
        for k in range(4): o = -.165 + k * .11; s.cbox(*((x - a, y + o - .045, x + a, y + o + .045) if not ry else (x + o - .045, y - b, x + o + .045, y + b)), z + .40, z + .44, "teakpanel", "x" if not ry else "y", .006)
        for sg in (-1, 1): s.box(*((x + sg * .6 - .04, y - .19, x + sg * .6 + .04, y + .19) if not ry else (x - .19, y + sg * .6 - .04, x + .19, y + sg * .6 + .04)), z, z + .40, "concrete" if "concrete" in MATS else "kerb")
    P["pool"] = POOLS
    return s, P

def city():
    """White massing model around the plot, plus box outlines for the line-drawing effect."""
    r = random.Random(17); m = Mod("CITY"); g = Mod("CITYG"); L = []; trees = []; z = -.6
    g.face([(-420, -420, z - .1), (420, -420, z - .1), (420, 420, z - .1), (-420, 420, z - .1)], "cityground")
    roads_y = [27.4, 27.4 - 95, 27.4 + 85, 27.4 + 170, 27.4 - 190]; roads_x = [32.6, 32.6 - 92, 32.6 + 88, 32.6 + 176, 32.6 - 184]
    def onroad(a, b, c, d): return any(b < y + 11 and d > y - 11 for y in roads_y) or any(a < x + 11 and c > x - 11 for x in roads_x)
    for y in roads_y: g.box(-420, y - 9, 420, y + 9, z - .1, z - .05, "cityroad", "b")
    for x in roads_x: g.box(x - 9, -420, x + 9, 420, z - .1, z - .045, "cityroad", "b")
    for y in roads_y[1:]: [g.box(i * 8, y - .1, i * 8 + 4, y + .1, z - .05, z - .035, "cityline", "b") for i in range(-40, 40)]
    for x in roads_x[1:]: [g.box(x - .1, i * 8, x + .1, i * 8 + 4, z - .05, z - .035, "cityline", "b") for i in range(-40, 40)]
    for x in roads_x[:3]:
        for y in roads_y[:3]: [g.box(x - 7 + i * 1.6, y + sg * 13 - 2, x - 6.2 + i * 1.6, y + sg * 13 + 2, z - .045, z - .03, "cityline", "b") for i in range(9) for sg in (-1, 1)]
    def bld(a, b, c, d, h):
        m.box(a, b, c, d, z, z + h, "city", "b"); L.append([a, -d, c, -b, z, z + h]); fl = 3.2; n = int(h / fl)
        m.box(a + .5, b + .5, c - .5, d - .5, z + h, z + h + .02, "citydark", "b"); 
        for t in ((a, b, c, b + .4), (a, d - .4, c, d), (a, b, a + .4, d), (c - .4, b, c, d)): m.box(*t, z + h, z + h + .8, "city", "b")
        if h > 9:
            w, k = (c - a) * .34, (d - b) * .34; x, y = a + (c - a) * r.uniform(.2, .45), b + (d - b) * r.uniform(.2, .45); m.box(x, y, x + w, y + k, z + h, z + h + 2.8, "city", "b"); L.append([x, -y - k, x + w, -y, z + h, z + h + 2.8])
        style = r.choice("wwbs"); e = .04
        for side in "nsew":
            ln = (c - a) if side in "ns" else (d - b); cols = max(2, int(ln / 3.4)); cw = ln / cols
            for f in range(n):
                zz = z + f * fl + (.9 if f else .3); zt = z + f * fl + 2.5
                if style == "s" or f == 0:
                    if side == "n": m.box(a + 1, b - e, c - 1, b, zz, zt, "citydark", "bs")
                    elif side == "s": m.box(a + 1, d, c - 1, d + e, zz, zt, "citydark", "bn")
                    elif side == "e": m.box(c, b + 1, c + e, d - 1, zz, zt, "citydark", "bw")
                    else: m.box(a - e, b + 1, a, d - 1, zz, zt, "citydark", "be")
                    continue
                for i in range(cols):
                    p = i * cw + cw * .22; q = p + cw * .56
                    if side == "n": m.box(a + p, b - e, a + q, b, zz, zt, "citydark", "bs")
                    elif side == "s": m.box(a + p, d, a + q, d + e, zz, zt, "citydark", "bn")
                    elif side == "e": m.box(c, b + p, c + e, b + q, zz, zt, "citydark", "bw")
                    else: m.box(a - e, b + p, a, b + q, zz, zt, "citydark", "be")
                if style == "b" and side in "se": (m.box(a + 1, d, c - 1, d + 1.1, zz - 1.0, zz - .75, "city") if side == "s" else m.box(c, b + 1, c + 1.1, d - 1, zz - 1.0, zz - .75, "city"))
    step = 30
    for gx in range(-260, 261, step):
        for gy in range(-260, 261, step):
            w, d = r.uniform(15, 24), r.uniform(14, 23); x, y = gx + r.uniform(-3, 3), gy + r.uniform(-3, 3); a, b, c, e = x - w/2, y - d/2, x + w/2, y + d/2
            if onroad(a, b, c, e) or (a < 26 and c > -34 and b < 20 and e > -48): continue
            near = math.hypot(x, y + 14); h = r.choice([7, 10, 13, 16, 20, 26]) if near < 130 else r.choice([10, 16, 23, 30, 36])
            if r.random() < .08: continue
            bld(a, b, c, e, h)
    for y in roads_y[:4]:
        for i in range(-22, 23):
            x = i * 11.5 + 4
            for sg in (-1, 1):
                if not any(abs(x - q) < 12 for q in roads_x) and not (y == 27.4 and sg < 0 and -34 < x < 26): trees.append([x, -(y + sg * 11.2), z - .05, r.uniform(0, 6), r.uniform(.75, 1.15)])
    for x in roads_x[:4]:
        for i in range(-22, 23):
            y = i * 11.5 + 4
            for sg in (-1, 1):
                if not any(abs(y - q) < 12 for q in roads_y) and not (x == 32.6 and sg < 0 and -48 < y < 20): trees.append([x + sg * 11.2, -y, z - .05, r.uniform(0, 6), r.uniform(.75, 1.15)])
    return m, g, L, trees
