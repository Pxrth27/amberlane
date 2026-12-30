"""Everything that fits out a shop. Local coordinates as in furniture.py: x across, y = 0 at the wall and negative into the room, z up, metres."""
import math, random
import kit
from mathutils import Matrix, Vector
from furniture import Furniture
PAINT = ("navy", "mustard", "blush", "teal", "brick", "cream", "lacq", "sage")
def ball(F, x, y, z, r, mat, n=16):
    k = 3 if not kit.LOD else 4 if r < .05 else 7
    if not kit.LOD and r < .09: return
    F.turned(x, y, z, [(0, 0)] + [(r*math.sin(math.pi*i/k), r - r*math.cos(math.pi*i/k)) for i in range(1, k)] + [(0, 2*r)], mat, n, sub=1)

class Fit(Furniture):
    # ---- goods for a shelf: between x0 and x1, front edge y0, depth d, standing at z, at most h tall
    def goods(s, *a, **k):
        kit.DET, was = .5, kit.DET
        try: s.goods_(*a, **k)
        finally: kit.DET = was
    def goods_(s, F, kind, x0, x1, y0, d, z, h, rr, pal=PAINT):
        if not kit.LOD:       # seen from above: one block of colour per shelf
            if x1 - x0 > .1 and kind != 'gap': m = (x0 + x1)/2; F.b(x0 + .02, y0 + .03, z, m - .02, y0 + d - .03, z + h*.55, rr.choice(pal), 'b'); F.b(m + .02, y0 + .03, z, x1 - .02, y0 + d - .03, z + h*.6, rr.choice(pal), 'b')
            return
        x = x0 + .03; pick = lambda: rr.choice(pal)
        while x < x1 - .05:
            if kind == "gap": return
            if kind == "box":
                w = rr.uniform(.07, .17); m = pick(); hh = h*rr.uniform(.52, .86); n = rr.randint(1, 3)
                for i in range(n):
                    if x + w > x1 - .02: break
                    F.e(x, y0 + .02, z, x + w, y0 + min(d - .02, .05 + w*.9), z + hh, m, .003); F.b(x + w*.14, y0 + .0190, z + hh*.30, x + w*.86, y0 + .0205, z + hh*.62, "paper", "nbtew"); x += w + .006
                x += rr.uniform(.01, .05); continue
            if kind in ("bottle", "tin", "jar"):
                r = {"bottle": .030, "tin": .037, "jar": .052}[kind]*rr.uniform(.9, 1.15); m = pick(); hh = h*{"bottle": .82, "tin": .42, "jar": .62}[kind]*rr.uniform(.85, 1.02); n = rr.randint(2, 5)
                for i in range(n):
                    if x + 2*r > x1 - .02: break
                    for k in range(2 if d > .24 and kind != 'jar' else 1):
                        cx, cy = x + r, y0 + .02 + r + k*(2*r + .012)
                        if kind == "bottle": F.turned(cx, cy, z, [(0, 0), (r*.94, 0, 1), (r, hh*.05), (r, hh*.62), (r*.42, hh*.80), (r*.36, hh*.90, .5), (r*.44, hh*.905, .5), (r*.44, hh, .5), (0, hh)], m, 12, sub=1)
                        elif kind == "tin": F.turned(cx, cy, z, [(0, 0), (r*.97, 0, .8), (r, .006), (r, hh-.006), (r*.97, hh, .8), (0, hh - .002)], m, 14, sub=1)
                        else: F.turned(cx, cy, z, [(0, 0), (r*.94, 0, 1), (r, .010), (r, hh*.80), (r*.86, hh*.86, 1)], "cream" if i % 2 else m, 14, sub=1); F.turned(cx, cy, z + hh*.86, [(r*.90, 0, .8), (r*.90, hh*.13, 1), (0, hh*.14)], "oak", 14, sub=1)
                    x += 2*r + .012
                x += rr.uniform(.01, .06); continue
            if kind == "fold":
                w = rr.uniform(.25, .31); n = max(2, int(h*rr.uniform(.45, .85)/.042)); 
                if x + w > x1: break
                m = rr.choice(("linen", "sage", "throw", "fabric", "headb"))
                for i in range(n): q = rr.uniform(-.006, .006); F.soft(x + q, y0 + .02 + q, z + i*.042, x + w + q, y0 + d - .03 + q, z + i*.042 + .040, m if rr.random() < .7 else rr.choice(("linen", "sage", "throw", "headb")), .017)
                x += w + rr.uniform(.05, .10); continue
            if kind == "book":
                n = rr.randint(5, 12)
                for i in range(n):
                    w = rr.uniform(.016, .042); hh = h*rr.uniform(.60, .86)
                    if x + w > x1 - .01: break
                    F.b(x, y0 + .03, z, x + w, y0 + min(d - .02, .19), z + hh, pick(), "b"); x += w + .001
                x += rr.uniform(.02, .16); continue
            if kind == "shoe":
                m = rr.choice(("leather", "black", "navy", "cream", "throw", "brick"))
                for k in range(2): s.shoe(F, x + .05 + k*.105, y0 + .02, z, m, .27)
                x += .30; continue
            if kind == "bag":
                w = rr.uniform(.24, .32); hh = min(h*.62, .24)
                if x + w > x1: break
                s.bag(F, x + w/2, y0 + d*.42, z, w, hh, rr.choice(("leather", "black", "mustard", "blush", "navy", "cream"))); x += w + rr.uniform(.07, .14); continue
            if kind == "toy":
                q = rr.random()
                if q < .30: r = min(rr.uniform(.05, .10), h*.42); ball(F, x + r, y0 + d*.45, z, r, pick(), 18); x += 2*r + .03
                elif q < .62:
                    a = rr.uniform(.055, .08)
                    for i in range(3):
                        for j in range(3 - i): F.e(x + (j + i*.5)*(a+.004), y0 + .05, z + i*a, x + (j + i*.5)*(a+.004) + a, y0 + .05 + a, z + (i+1)*a, pick(), .005)
                    x += 3*a + .05
                elif q < .82:
                    for i in range(5): r = .062 - i*.009; F.turned(x + .07, y0 + d*.45, z + .012 + i*.027, [(0, 0), (r, .002), (r*1.06, .013), (r, .024), (0, .026)], pick(), 18, sub=2)
                    ball(F, x + .07, y0 + d*.45, z + .146, .018, "brick", 12); x += .19
                else: s.bear(F, x + .09, y0 + d*.45, z, min(.24, h*.82), rr.choice(("crust", "cream", "leather"))); x += .22
                continue
            if kind == "plant":
                r = rr.uniform(.05, .075); F.turned(x + r, y0 + d*.45, z, [(0, 0), (r*.72, 0, 1), (r, r*1.5, 1), (r*.90, r*1.5), (r*.86, r*1.3), (0, r*1.3)], rr.choice(("pot", "cream", "brick")), 18, sub=1); o = F.T @ Vector((x + r, y0 + d*.45, z + r*1.3)); n = 9
                for i in range(n): a = i*2.39996; s.leaf.blade(o, (math.cos(a), math.sin(a), rr.uniform(.8, 2.2)), rr.uniform(.10, .19), .045, "leaf" if i % 3 else "leaf2", .8, .2, 3)
                x += 2*r + rr.uniform(.08, .18); continue
            if kind == "vase": s.vase(F, x + .07, y0 + d*.45, z, h*rr.uniform(.45, .72), rr.choice(("pot", "ceramic", "teal", "blush")), rr.random() < .4); x += .22; continue
            if kind == "cushion": F.pillow(x + .19, y0 + d*.55, z, .36, .34, .15, rr.choice(("throw", "sage", "linen", "headb")), 12, rr.uniform(-8, 8), rr.randint(1, 99)); x += .40; continue
            if kind == "bread":
                r = rr.uniform(.045, .065); L = rr.uniform(.10, .15); F.soft(x, y0 + .04, z + .004, x + L, y0 + .04 + 2*r, z + .004 + r*1.35, rr.choice(("crust", "crust", "leather")), r*.62, (0, 0, .006), 3, 2); x += L + .02; continue
            if kind == "roll":
                r = rr.uniform(.05, .07); m = rr.choice(("throw", "sage", "linen", "headb", "navy", "mustard", "blush", "teal")); F.limb([(x + r, y0 + .02, z + r), (x + r, y0 + d - .02, z + r)], r, m, 16)
                if h > 4*r: F.limb([(x + r, y0 + .02, z + 3*r), (x + r, y0 + d - .02, z + 3*r)], r, rr.choice(("throw", "sage", "linen", "headb")), 16)
                x += 2*r + .012; continue
            if kind == "screen": w = .30; F.e(x, y0 + .06, z + .02, x + w, y0 + .075, z + min(h*.8, .24), "screen", .003); F.e(x + w*.35, y0 + .05, z, x + w*.65, y0 + .13, z + .02, "black", .003); x += w + .09; continue
            break
    def shoe(s, F, x, y, z, m, L=.27):
        G = []; W = (.030, .036, .038, .034, .030, .032, .033, .028); Z = (.030, .046, .058, .074, .092, .098, .098, .080)
        for k in range(8): t = k/7; G.append([(x + W[k]*math.cos(a), y + L*t, z + .018 + max(0, math.sin(a))*(Z[k] - .018)) for a in [math.pi*i/8 for i in range(9)]])
        F.skin([[(x, y - .004, z + .022)]*9] + G + [[(x, y + L + .003, z + .05)]*9], m, True, True); F.soft(x - .038, y - .004, z, x + .038, y + L + .004, z + .020, "cream" if m != "cream" else "crust", .009, seg=2)
    def bag(s, F, x, y, z, w, h, m):
        d = .11; G = [[(x + sx*(w/2)*(1 - .10*t), y + sy*(d/2)*(1 - .45*t), z + h*t) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))] for t in (0, .5, 1)]; F.skin(G, m, False, False); F.face([(p[0], p[1], p[2]) for p in G[-1][:4]], m); F.b(x - .02, y - d*.42, z + h*.55, x + .02, y - d*.36, z + h*.68, "brass")
        F.limb([(x - w*.20, y, z + h*.96), (x - w*.16, y, z + h*1.22), (x, y, z + h*1.34), (x + w*.16, y, z + h*1.22), (x + w*.20, y, z + h*.96)], .006, m, 8, 4)
    def bear(s, F, x, y, z, h, m):
        r = h*.26; ball(F, x, y, z + r*.1, r, m); ball(F, x, y, z + r*1.72, r*.76, m); [ball(F, x + q*r*.60, y, z + r*2.86, r*.26, m, 10) for q in (-1, 1)]; [ball(F, x + q*r*.86, y - r*.5, z + r*.05, r*.38, m, 10) for q in (-1, 1)]; [ball(F, x + q*r*1.0, y - r*.2, z + r*1.0, r*.30, m, 10) for q in (-1, 1)]; ball(F, x, y - r*.72, z + r*2.20, r*.10, "black", 8)
    # ---- shelving
    def rack(s, X, Y, rot, w, kinds, h=2.15, d=.34, n=5, mat="oak", back="lacq", z0=.10, seed=1, pal=PAINT, light=True):
        """Wall shelving with a back panel and a line of light under every shelf. kinds: what stands on each shelf, from the bottom, repeated."""
        F = s.furn.at(X, Y, rot); rr = random.Random(seed*7 + round(w*10)); m = max(1, round(w/1.0)); t = .022
        F.b(-w/2, -.012, z0, w/2, 0, h, back, "nb"); F.e(-w/2, -d, 0, w/2, -.0, z0, "black", .002) if z0 > .02 else None; F.e(-w/2 - .004, -d - .004, h, w/2 + .004, 0, h + .028, mat, .002)
        for i in range(m + 1): x = -w/2 + w*i/m; x = min(max(x, -w/2 + t/2), w/2 - t/2); F.e(x - t/2, -d, z0, x + t/2, -.012, h, mat, .002)
        zs = [z0 + (h - z0)*i/n for i in range(n)]
        for i, z in enumerate(zs):
            F.e(-w/2 + t, -d + .004, z, w/2 - t, -.012, z + t, mat, .002); gap = (h - z0)/n - t
            if light: F.b(-w/2 + t, -d + .020, z + gap + t - .006, w/2 - t, -d + .032, z + gap + t - .001, "lit", "tnew")
            for k in range(m): a = -w/2 + w*k/m + t/2; s.goods(F, kinds[(i + (k if len(kinds) > 3 else 0)) % len(kinds)], a, a + w/m - t, -d + .01, d - .02, z + t, gap, rr, pal)
        F.home(); s.f2(X, Y, rot, w, d)
    def gondola(s, X, Y, rot, w, kinds, h=1.30, seed=1, mat="lacq"):
        """Free-standing shelving, goods on both sides, a tidy end panel. Centre at X, Y."""
        F = s.furn.at(X, Y, rot); rr = random.Random(seed); n = 3; F.e(-w/2, -.012, .12, w/2, .012, h, mat, .003); F.e(-w/2, -.33, 0, w/2, .33, .12, "black", .004)
        for x in (-w/2, w/2): F.e(x - .012, -.34, .0, x + .012, .34, h, "oak", .004)
        for i in range(n):
            z = .12 + (h - .16)*i/n; dd = .33 - .05*i
            for sg in (-1, 1): F.e(-w/2, .012*sg, z, w/2, dd*sg, z + .020, mat, .003); F.e(-w/2, dd*sg, z - .012, w/2, dd*sg + .004*sg, z + .028, "paper", .001)
            gap = (h - .16)/n - .03; s.goods(F, kinds[i % len(kinds)], -w/2 + .02, w/2 - .02, -dd, dd - .02, z + .02, gap, rr); T0 = F.T.copy(); F.T = F.T @ Matrix.Rotation(math.pi, 4, "Z"); s.goods(F, kinds[(i+1) % len(kinds)], -w/2 + .02, w/2 - .02, -dd, dd - .02, z + .02, gap, rr); F.T = T0
        F.home(); s.block4(X, Y, rot, w, .68)
    def block4(s, X, Y, rot, w, d): a = math.radians(rot); c, q = abs(math.cos(a)), abs(math.sin(a)); W, D = w*c + d*q, w*q + d*c; s.p.rect(X - W/2, Y - D/2, X + W/2, Y + D/2)
    def crate(s, *a, **k):
        kit.DET, was = .5, kit.DET
        try: s.crate_(*a, **k)
        finally: kit.DET = was
    def crate_(s, X, Y, rot, w=1.0, n=3, seed=1):
        """Sloping produce stand."""
        F = s.furn.at(X, Y, rot); rr = random.Random(seed)
        for i in range(n if kit.LOD else 0):
            y1 = -.05 - i*.30; z = .78 - i*.24; F.tilt(0, y1, z, -16, "X")
            for a, b, c, d in ((-w/2, y1 - .28, w/2, y1 - .265), (-w/2, y1 - .015, w/2, y1), (-w/2, y1 - .28, -w/2 + .015, y1), (w/2 - .015, y1 - .28, w/2, y1), (-.008, y1 - .28, .008, y1)): F.e(a, b, z, c, d, z + .11, "oak", .002)
            F.b(-w/2, y1 - .28, z, w/2, y1, z + .012, "oak", "b")
            for k, m in enumerate(rr.sample(("fruit", "mustard", "leaf2", "brick", "leaf", "crust"), 2)):
                r = rr.uniform(.033, .042); nx = int((w/2 - .05)/(2*r)); [ball(F, -w/2 + .03 + k*w/2 + r + q*2*r, y1 - .25 + r + p*2*r, z + .035 + rr.uniform(0, .012), r, m, 10) for q in range(nx) for p in range(int(.23/(2*r)))]
            F.untilt()
        if not kit.LOD: [F.b(-w/2, -.35 - i*.30, .5 - i*.2, w/2, -.05 - i*.30, .88 - i*.24, ("fruit", "leaf2", "brick")[i % 3]) for i in range(n)]
        for x in (-w/2 + .03, w/2 - .03): F.limb([(x, -.03, 0), (x, -.03, .80)], .016, "oak", 8); F.limb([(x, -.05 - n*.30 + .04, 0), (x, -.05 - n*.30 + .04, .78 - (n-1)*.24)], .016, "oak", 8)
        F.home(); s.f2(X, Y, rot, w, n*.30 + .05)
    # ---- counters
    def desk(s, X, Y, rot, w=1.8, d=.62, h=1.05, mat="oak", top="counter", front="slat", till=True, shelf=True):
        """Shop counter; customers stand on the -y side. Stone top over a panelled front."""
        F = s.furn.at(X, Y, rot); F.b(-w/2 + .03, -d + .05, .08, w/2 - .03, -.03, h - .03, mat if front != "slat" else "black"); F.b(-w/2 + .06, -d + .08, 0, w/2 - .06, -.06, .08, "black", "tb"); F.slab(-w/2, -d, w/2, 0, h - .032, h, top, .012, .004, .003)
        if not kit.LOD: F.b(-w/2 + .03, -d + .03, .08, w/2 - .03, -d + .05, h - .034, mat, "n")
        elif front == "slat":
            n = round((w - .06)/.052)
            for i in range(n): x = -w/2 + .03 + (w - .06)*(i + .5)/n; F.e(x - .017, -d + .028, .08, x + .017, -d + .05, h - .034, mat, .004)
        elif front == "panel": n = max(1, round(w/.6)); [F.e(-w/2 + .03 + (w - .06)*i/n + .004, -d + .032, .09, -w/2 + .03 + (w - .06)*(i+1)/n - .004, -d + .05, h - .04, mat, .004) for i in range(n)]
        F.b(-w/2 + .05, -d + .055, .078, w/2 - .05, -d + .065, .083, "lit", "tnew")
        if till: x = w/2 - .38; F.tilt(x, -d*.45, h + .12, 24, "X"); F.e(x - .16, -d*.45 - .008, h + .06, x + .16, -d*.45 + .008, h + .28, "screen", .004); F.untilt(); F.limb([(x, -d*.42, h), (x, -d*.42, h + .14)], .016, "black", 10); F.slab(x - .09, -d*.42 - .07, x + .09, -d*.42 + .07, h, h + .010, "black", .02); F.e(x - .42, -d*.5 - .04, h, x - .34, -d*.5 + .11, h + .035, "black", .006)
        F.home(); s.f2(X, Y, rot, w, d)
    def vitrine(s, X, Y, rot, w=1.4, d=.52, h=.98, stock="jewel", mat="oak", base=.42, seed=1):
        """Glass display counter: lit shelves behind clear panes, slim brass frame."""
        F = s.furn.at(X, Y, rot); G = s.glass.at(X, Y, rot); rr = random.Random(seed); F.e(-w/2, -d, .07, w/2, 0, base, mat, .004); F.b(-w/2 + .04, -d + .04, 0, w/2 - .04, -.04, .07, "black", "tb"); r = .007
        for x in (-w/2 + r, w/2 - r):
            for y in (-d + r, -r): F.e(x - r, y - r, base, x + r, y + r, h, "brass", .001)
        for z in (base + .002, h - .008): [F.e(-w/2, y - r, z, w/2, y + r, z + .010, "brass", .001) for y in (-d + r, -r)]; [F.e(x - r, -d, z, x + r, 0, z + .010, "brass", .001) for x in (-w/2 + r, w/2 - r)]
        zm = (base + h)/2; F.b(-w/2 + .02, -d + .03, zm - .003, w/2 - .02, -.02, zm + .003, "ceramic"); F.b(-w/2 + .02, -d + .02, h - .014, w/2 - .02, -d + .032, h - .009, "lit", "tnew")
        for P in ([(-w/2, -d, base), (w/2, -d, base), (w/2, -d, h), (-w/2, -d, h)], [(-w/2, -d, h), (w/2, -d, h), (w/2, 0, h), (-w/2, 0, h)], [(-w/2, 0, base), (-w/2, -d, base), (-w/2, -d, h), (-w/2, 0, h)], [(w/2, -d, base), (w/2, 0, base), (w/2, 0, h), (w/2, -d, h)]): G.face(P, "glass")
        for z in (base + .012, zm + .004) if kit.LOD else ():
            x = -w/2 + .05
            while x < w/2 - .16:
                if stock == "jewel":
                    F.soft(x, -d + .07, z, x + .15, -.10, z + .018, rr.choice(("navy", "linen", "blush")), .006, seg=1)
                    if rr.random() < .5: [F.limb([(x + .035 + .04*k + .012*math.cos(a), -d*.55 + .012*math.sin(a), z + .021) for a in [2*math.pi*i/8 for i in range(8)]], .0022, "brass", 5, 1, close=True) for k in range(3)]
                    else: F.turned(x + .075, -d*.5, z + .018, [(.034, 0), (.032, .02), (.018, .085), (.013, .11), (.016, .125), (0, .128)], "linen", 12, sub=1); F.limb([(x + .075 + .026*math.cos(a), -d*.5 - .018 + .010*math.sin(a), z + .085 + .022*math.sin(a)) for a in [2*math.pi*i/12 for i in range(12)]], .0022, "brass", 5, 1, close=True)
                    x += .18
                elif stock == "phone": F.tilt(x + .04, -d*.5, z + .05, 58, "X"); F.e(x, -d*.5 - .004, z + .01, x + .076, -d*.5 + .004, z + .165, "screen", .003); F.untilt(); F.b(x + .01, -d*.5, z, x + .066, -d*.5 + .05, z + .012, "ceramic"); x += .15
                elif stock == "cake":
                    q = rr.random(); m = rr.choice(("cream", "blush", "leather", "crust", "mustard"))
                    if q < .4: F.turned(x + .08, -d*.5, z, [(.085, 0), (.085, .004), (0, .005)], "ceramic", 22, sub=1); F.turned(x + .08, -d*.5, z + .005, [(.070, 0), (.071, .06, 3), (.0, .063)], m, 24, sub=1); [ball(F, x + .08 + .048*math.cos(a), -d*.5 + .048*math.sin(a), z + .066, .009, "brick", 8) for a in [2*math.pi*i/7 for i in range(7)]]; x += .20
                    else:
                        F.e(x, -d + .08, z, x + .20, -.08, z + .006, "ceramic", .002); nx, ny = 3, max(2, int((d - .2)/.075))
                        for i in range(nx):
                            for j in range(ny): F.soft(x + .012 + i*.063, -d + .095 + j*.072, z + .006, x + .062 + i*.063, -d + .150 + j*.072, z + .040, m, .010, (0, 0, .003), 2, 2)
                        x += .22
                elif stock == "specs": s.specs(F, x + .07, -d*.55, z, rr.choice(("black", "leather", "brass", "navy"))); x += .17
                else: s.goods(F, stock, x, w/2 - .04, -d + .06, d - .10, z, (h - base)/2 - .05, rr); break
        F.home(); G.home(); s.f2(X, Y, rot, w, d)
    def specs(s, F, x, y, z, m):
        for q in (-1, 1): F.limb([(x + q*.030 + .023*math.cos(a), y, z + .022 + .019*math.sin(a)) for a in [2*math.pi*i/10 for i in range(10)]], .0022, m, 5, 1, close=True); F.limb([(x + q*.053, y, z + .026), (x + q*.056, y + .10, z + .026), (x + q*.054, y + .125, z + .010)], .0020, m, 5, 1, smooth=False)
        F.limb([(x - .008, y, z + .026), (x + .008, y, z + .026)], .002, m, 5, 1)
    def specwall(s, X, Y, rot, w, seed=1, back="oak"):
        """Frames on lit glass ledges in front of a timber panel."""
        F = s.furn.at(X, Y, rot); rr = random.Random(seed); F.e(-w/2, -.03, .55, w/2, 0, 2.2, back, .004); n = max(1, round(w/1.1))
        for i in range(n if kit.LOD else 0):
            a, b = -w/2 + w*i/n + .06, -w/2 + w*(i+1)/n - .06; F.e(a, -.045, .72, b, -.03, 2.06, "ceramic", .003)
            for k in range(6):
                z = .80 + k*.21; F.e(a + .02, -.16, z, b - .02, -.045, z + .008, "ceramic", .002); F.b(a + .02, -.056, z - .004, b - .02, -.047, z, "lit", "tnew"); m = int((b - a)/.17); [s.specs(F, a + .085 + q*(b - a - .04)/m, -.135, z + .008, rr.choice(("black", "leather", "brass", "navy", "brick"))) for q in range(m)]
        F.home(); s.f2(X, Y, rot, w, .16)
    def chiller(s, X, Y, rot, w=1.2, h=2.05, d=.62, stock=("bottle", "tin", "bottle", "jar"), seed=1):
        """Glass-door drinks cooler."""
        F = s.furn.at(X, Y, rot); G = s.glass.at(X, Y, rot); rr = random.Random(seed); t = .045
        if not kit.LOD: F.b(-w/2, -d, 0, w/2, 0, h, "black"); F.b(-w/2 + .05, -d - .01, .16, w/2 - .05, -d, h - .18, "teal", "n"); F.home(); G.home(); s.f2(X, Y, rot, w, d); return
        for q in ((-w/2, -d, 0, -w/2 + t, 0, h), (w/2 - t, -d, 0, w/2, 0, h), (-w/2, -d, h - .16, w/2, 0, h), (-w/2, -d, 0, w/2, 0, .14), (-w/2, -.03, 0, w/2, 0, h)): F.e(*q, "black", .004)
        F.b(-w/2 + t, -.035, .14, w/2 - t, -.03, h - .16, "ceramic", "n"); F.b(-w/2 + .02, -d - .002, h - .14, w/2 - .02, -d, h - .02, "lit", "nbtew"); n = max(1, round(w/.6))
        for i in range(n):
            a, b = -w/2 + t + (w - 2*t)*i/n, -w/2 + t + (w - 2*t)*(i+1)/n
            for p in ((a, .14, a + .03, h - .16), (b - .03, .14, b, h - .16), (a, .14, b, .17), (a, h - .19, b, h - .16)): F.e(p[0], -d - .02, p[1], p[2], -d + .015, p[3], "frame", .002)
            G.face([(a + .03, -d, .17), (b - .03, -d, .17), (b - .03, -d, h - .19), (a + .03, -d, h - .19)], "glass"); F.bar((b - .045, -d - .02, .85), (b - .045, -d - .02, 1.35), (0, -.03, 0), "steel", .007, 10)
            for k in range(5): z = .16 + k*.335; F.b(a, -d + .05, z, b, -.03, z + .010, "steel"); s.goods(F, stock[k % len(stock)], a + .02, b - .02, -d + .06, d - .12, z + .01, .30, rr)
            for x in (a + .006, b - .012): F.b(x, -d + .04, .18, x + .006, -d + .046, h - .20, "lit", "n")
        F.home(); G.home(); s.f2(X, Y, rot, w, d)
    # ---- clothes
    def garment(s, *a, **k):
        kit.DET, was = .5, kit.DET
        try: s.garment_(*a, **k)
        finally: kit.DET = was
    def garment_(s, F, x, y, z, m, L=.85, W=.42, seed=0):
        if not kit.LOD: F.b(x - .022, y - W/2, z - .06 - L, x + .022, y + W/2, z - .06, m); return
        """One piece on a hanger, seen edge-on along the rail (rail runs along x)."""
        r = random.Random(seed); G = []; n = 12
        for k in range(6):
            t = k/5; ww = W/2*(.55 + .45*min(1, t*4)) * (1 + .06*t); th = .016 + .020*min(1, t*3) + .010*t
            G.append([(x + th*math.sin(a)*(1 + .35*math.sin(3*a + seed)*t), y + ww*math.cos(a), z - .06 - L*t - .02*abs(math.cos(a))*(1 - t)) for a in [2*math.pi*i/n for i in range(n + 1)]])
        F.skin(G, m, False, True); F.limb([(x, y - W*.24, z - .075), (x, y, z - .035), (x, y + W*.24, z - .075)], .006, "oak", 6, 2); F.limb([(x, y, z - .035), (x, y, z), (x, y - .012, z + .020), (x, y - .004, z + .030)], .0022, "steel", 5, 2)
    def clothes(s, X, Y, rot, w=1.4, z=1.62, wall=True, seed=1, mats=("linen", "sage", "throw", "headb", "navy", "blush"), L=.85):
        F = s.furn.at(X, Y, rot); rr = random.Random(seed); y = -.30 if wall else 0; m = "brass"
        if wall: [F.limb([(x, 0, z), (x, y, z)], .009, m, 10) for x in (-w/2 + .06, w/2 - .06)]; F.e(-w/2, -.34, z + .16, w/2, 0, z + .185, "oak", .003); F.b(-w/2 + .02, -.33, z + .154, w/2 - .02, -.318, z + .159, "lit", "tnew"); s.goods(F, "bag", -w/2 + .05, w/2 - .05, -.33, .32, z + .185, .38, rr)
        else:
            for x in (-w/2, w/2): F.limb([(x, 0, .012), (x, 0, z)], .012, m, 12); F.limb([(x, -.26, .012), (x, .26, .012)], .012, m, 12)
        F.limb([(-w/2, y, z), (w/2, y, z)], .011, m, 14); x = -w/2 + .12; c = rr.choice(mats); k = 0
        while x < w/2 - .10:
            if k % 4 == 0: c = rr.choice(mats)
            s.garment(F, x, y, z - .012, c, L*rr.uniform(.88, 1.05), .42, rr.randint(0, 99)); x += rr.uniform(.055, .085); k += 1
            if k % 8 == 0: x += .10
        F.home(); s.f2(X, Y, rot, w, .52) if wall else s.block4(X, Y, rot, w, .5)
    def form(s, X, Y, rot, m="linen", skirt="sage", h=1.0):
        """Tailor's dress form on a turned stand, dressed."""
        F = s.furn.at(X, Y, rot); F.turned(0, 0, 0, [(0, 0), (.15, 0, 2), (.15, .012, 2), (.03, .03), (.014, .08), (.014, .82)], "brass", 28); z = .80
        F.turned(0, 0, z, [(0, 0), (.13, .0), (.168, .06), (.172, .13), (.128, .26), (.138, .36), (.158, .45), (.150, .52), (.120, .575), (.052, .60), (.044, .66, 2), (0, .665)], m, 28, .66)
        if skirt: F.turned(0, 0, z - .42, [(.27, 0), (.268, .012), (.235, .16), (.200, .34), (.176, .50), (.134, .68)], skirt, 36, .74)
        F.turned(0, 0, z + .665, [(.040, 0), (.044, .012), (.012, .03), (.018, .05), (0, .062)], "oak", 16); F.home()
    def mirror(s, X, Y, rot, w=.7, h=1.8, z=.15, frame="oak", light=False):
        F = s.furn.at(X, Y, rot); F.soft(-w/2, -.030, z, w/2, -.004, z + h, frame, .006, seg=1); F.b(-w/2 + .02, -.0315, z + .02, w/2 - .02, -.030, z + h - .02, "mirror", "nbtew")
        if light: F.b(-w/2 + .03, -.004, z + .03, w/2 - .03, -.001, z + h - .03, "lit", "ns")
        F.home()
    # ---- food
    def bistro(s, X, Y, rot=0, r=.33, seats=2, chairs=True, top="counter"):
        F = s.furn.at(X, Y, rot); F.turned(0, 0, 0, [(0, 0), (.20, 0, 2), (.20, .012, 2), (.035, .03), (.022, .08), (.022, .66), (.05, .70), (.09, .712)], "black", 32); F.turned(0, 0, .712, [(0, 0), (r - .02, 0, 2), (r, .010, 2), (r, .022, 2), (r - .004, .026, 1), (0, .026)], top, 44); s.cup(F, -.10, .05, .738); s.vase(F, .08, -.06, .738, .13)
        F.home(); s.p.lines.append(f"M{X-r:.2f} {Y:.2f}a{r:.2f} {r:.2f} 0 1 0 {2*r:.2f} 0a{r:.2f} {r:.2f} 0 1 0 -{2*r:.2f} 0Z"); a = math.radians(rot)
        if chairs:
            for k in range(seats): q = 2*math.pi*k/seats + a; s.seat(X + math.cos(q)*(r + .20), Y - math.sin(q)*(r + .20), math.degrees(q) - 90)
    def seat(s, X, Y, rot, m="fabric"):
        """Round-backed café chair; faces away from its back. rot 0: back towards +y of the piece, sitter looks to -y."""
        F = s.furn.at(X, Y, rot); F.soft(-.205, -.20, .425, .205, .20, .475, m, .022, (0, 0, .008), 3, 3, (m, 2, "+"), .004)
        for x in (-.17, .17):
            for y in (-.165, .165): F.limb([(x, y, .43), (x*1.12, y*1.14, 0)], (.0135, .0095), "oak", 12)
        P = [(math.sin(t)*.222, math.cos(t)*.205 + .01, .755 + .03*math.cos(t)) for t in [math.radians(-98 + 196*i/12) for i in range(13)]]; F.limb(P, .0145, "oak", 12, 2); [F.limb([(math.sin(t)*.19, math.cos(t)*.18, .45), (math.sin(t)*.220, math.cos(t)*.205 + .01, .765)], .0085, "oak", 10) for t in (-1.35, -.55, 0, .55, 1.35)]; F.home()
    def cup(s, F, x, y, z, m="ceramic"):
        if not kit.LOD: return
        F.turned(x, y, z, [(0, 0), (.045, 0), (.062, .006, 1), (.05, .008), (0, .007)], m, 20, sub=2); F.turned(x, y, z + .007, [(0, 0), (.022, 0), (.034, .03), (.038, .052, .8), (.035, .052, .8), (.031, .03), (0, .044)], m, 20, sub=2)
    def bench(s, X, Y, rot, w, m="sage"):
        """Banquette along a wall, channelled back."""
        F = s.furn.at(X, Y, rot); F.b(-w/2, -.50, 0, w/2, -.03, .30, "oak"); n = max(1, round(w/.75)); [F.soft(-w/2 + w*i/n + .003, -.54, .30, -w/2 + w*(i+1)/n - .003, -.10, .45, m, .035, (.002, .008, .016), 3, 3, (m, 2, "+")) for i in range(n)]; k = max(2, round(w/.16)) if kit.LOD else 0; F.b(-w/2, -.11, .45, w/2, -.01, .96, m) if not k else None
        for i in range(k): a, b = -w/2 + w*i/k, -w/2 + w*(i+1)/k; F.skin([[(a + (b - a)*(1 - math.cos(math.pi*q/6))/2, -.045 - .075*math.sin(math.pi*q/6)**.7 if 0 < q < 6 else -.045, z) for q in range(7)] for z in (.45, .60, .80, .955)] + [[(a + (b - a)*q/6, -.01, .985) for q in range(7)]], m, False, True)
        F.home(); s.f2(X, Y, rot, w, .54)
    def espresso(s, X, Y, rot, z=1.05):
        F = s.furn.at(X, Y, rot); F.soft(-.34, -.42, z + .07, .34, .0, z + .40, "steel", .03, seg=3); F.e(-.32, -.44, z + .02, .32, 0, z + .07, "black", .006); F.e(-.30, -.60, z + .015, .30, -.42, z + .05, "steel", .004); F.b(-.28, -.4215, z + .30, .28, -.42, z + .37, "screen", "nbtew")
        for x in (-.16, .16): F.turned(x, -.50, z + .20, [(.036, 0), (.036, .05, 2), (.02, .06)], "chrome", 20); F.limb([(x, -.53, z + .215), (x, -.68, z + .20)], (.011, .014), "leather", 10); F.b(x - .02, -.50, z + .25, x + .02, -.42, z + .29, "chrome")
        for i in range(5): s.cup(F, -.24 + .12*i, -.2, z + .40)
        F.turned(.52, -.18, z, [(0, 0), (.075, 0, 2), (.08, .02), (.075, .26, 2), (.05, .28), (.09, .45, 1.5), (.085, .45), (0, .44)], "black", 24); F.home()
    def board(s, X, Y, rot, w=1.6, h=.75, z=1.75, n=3):
        """Menu board: dark panels with pale lines, no lettering."""
        F = s.furn.at(X, Y, rot); rr = random.Random(round(w*100) + n)
        for i in range(n):
            a = -w/2 + w*i/n + .012; b = a + w/n - .024; F.e(a, -.03, z, b, 0, z + h, "black", .004); F.b(a + .05, -.0315, z + h - .11, a + .05 + (b - a)*.45, -.030, z + h - .085, "brass", "nbtew")
            for k in range(6): q = z + h - .19 - k*.078; L = rr.uniform(.35, .62); F.b(a + .05, -.0315, q, a + .05 + (b - a)*L, -.030, q + .010, "paper", "nbtew"); F.b(b - .12, -.0315, q, b - .06, -.030, q + .010, "paper", "nbtew")
        F.home()
    def pendants(s, P, z=1.75, m="brass", r=.13, top=2.93):
        if not kit.LOD: return
        F = s.furn
        for X, Y in P: F.at(X, Y); F.cyl(0, 0, z + r*1.1, top, .0028, "black", n=6, caps=False); F.turned(0, 0, top, [(0, -.03), (.035, -.028, 1), (.038, .0)], m, 20); F.turned(0, 0, z, [(r, 0), (r*1.01, .004), (r*.92, r*.45), (r*.62, r*.85), (r*.22, r*1.02, 1.5), (r*.20, r*1.18, 1), (0, r*1.2)], m, 36); F.turned(0, 0, z, [(0, r*.75), (r*.55, r*.72), (r*.86, r*.40), (r*.99, .002)], "plate", 30); ball(F, 0, 0, z + r*.05, r*.33, "lit", 14); F.home()
    # ---- care
    def salon(s, X, Y, rot, m="leather"):
        """Styling chair facing +y of the piece (towards the mirror)."""
        F = s.furn.at(X, Y, rot); F.turned(0, 0, 0, [(0, 0), (.27, 0, 3), (.27, .02, 3), (.08, .04), (.035, .07), (.035, .40)], "chrome", 40); F.soft(-.27, -.26, .40, .27, .26, .53, m, .045, (0, .006, .016), 4, 4, (m, 2, "+")); F.tilt(0, -.24, .5, 9); F.soft(-.26, -.32, .50, .26, -.22, 1.02, m, .042, (0, .022, .006), 4, 4, (m, 1, "-")); F.untilt()
        for q in (-1, 1): F.soft(q*.30 - .035, -.20, .68, q*.30 + .035, .20, .72, m, .018, seg=3); F.limb([(q*.30, -.10, .69), (q*.295, -.05, .47)], .012, "chrome", 10); F.limb([(q*.30, .12, .69), (q*.295, .08, .47)], .012, "chrome", 10)
        F.limb([(-.16, .30, .16), (.16, .30, .16)], .012, "chrome", 10); F.limb([(0, .04, .14), (0, .30, .16)], .012, "chrome", 10); F.home(); s.block4(X, Y, 0, .6, .6)
    def station(s, X, Y, rot, w=1.0, mat="oak"):
        F = s.furn.at(X, Y, rot); F.e(-w/2 + .03, -.30, .78, w/2 - .03, 0, .82, mat, .004); F.e(-w/2 + .05, -.27, .64, w/2 - .05, -.02, .78, "lacq", .003); F.soft(-.30, -.028, .98, .30, -.006, 2.02, "black", .010, seg=2); F.b(-.285, -.0295, .995, .285, -.028, 2.005, "mirror", "nbtew"); F.b(-.27, -.006, 1.01, .27, -.002, 1.99, "lit", "ns"); rr = random.Random(round(X*9)); s.goods(F, "bottle", -w/2 + .06, -.10, -.25, .16, .82, .20, rr); F.limb([(.16, -.20, .85), (.30, -.20, .85)], .035, "black", 14); F.limb([(.23, -.20, .84), (.24, -.27, .84)], .016, "black", 8); F.home(); s.f2(X, Y, rot, w, .30)
    def wash(s, X, Y, rot, m="leather"):
        F = s.furn.at(X, Y, rot); F.soft(-.28, -1.18, .16, .28, -.55, .46, m, .05, (0, 0, .02), 4, 4); F.tilt(0, -.62, .42, 34); F.soft(-.27, -.72, .40, .27, -.60, .98, m, .045, (0, .02, 0), 4, 4); F.untilt(); F.b(-.22, -.62, 0, .22, 0, .82, "lacq"); F.turned(0, -.30, .80, [(0, .02), (.12, .015), (.20, .06), (.235, .15), (.24, .165), (.225, .165), (.19, .07), (.10, .03), (0, .03)], "ceramic", 40, .95); F.limb([(0, -.06, .90), (0, -.06, 1.08), (0, -.12, 1.12), (0, -.18, 1.09)], .010, "chrome", 12, 5); F.home(); s.f2(X, Y, rot, .56, 1.18)
    def dental(s, X, Y, rot):
        """Treatment chair with lamp and instrument tray. Head end at the wall side."""
        F = s.furn.at(X, Y, rot); m = "teal"; F.slab(-.26, -.98, .26, -.36, 0, .05, "plate", .06); F.soft(-.13, -.80, .05, .13, -.52, .42, "plate", .03); F.soft(-.27, -1.16, .42, .27, -.62, .55, m, .05, (0, 0, .015), 4, 4); F.tilt(0, -.66, .48, 52); F.soft(-.26, -.72, .46, .26, -.60, 1.16, m, .05, (0, .015, 0), 4, 4); F.soft(-.12, -.73, 1.18, .12, -.62, 1.40, m, .04, (0, .01, 0), 4, 3); F.untilt(); F.tilt(0, -1.12, .48, -14); F.soft(-.24, -1.78, .42, .24, -1.10, .53, m, .045, (0, 0, .012), 4, 4); F.untilt()
        F.limb([(.42, -.45, 0), (.42, -.45, 1.55), (.36, -.52, 1.78), (.05, -.72, 1.86)], (.030, .024, .018, .016), "plate", 16, 4); F.turned(.0, -.74, 1.72, [(.0, .11), (.05, .10), (.12, .03), (.125, .0, 1), (.10, .008), (0, .012)], "plate", 28); F.turned(0, -.74, 1.725, [(0, 0), (.095, .001)], "lit", 20, sub=1); F.limb([(.42, -.45, .95), (.46, -.85, .98)], .015, "plate", 12); F.slab(.30, -1.12, .62, -.84, .985, 1.0, "steel", .03); [F.limb([(.36 + .05*i, -1.06, 1.006), (.36 + .05*i, -.92, 1.006)], .004, "chrome", 6) for i in range(5)]; F.home(); s.f2(X, Y, rot, .56, 1.75)
    def couch(s, X, Y, rot, m="teal"):
        F = s.furn.at(X, Y, rot); F.soft(-.32, -1.88, .62, .32, -.02, .72, m, .03, (0, 0, .012), 3, 4, (m, 2, "+")); F.tilt(0, -.02, .72, 0); F.pillow(0, -.10, .72, .44, .10, .28, "linen", 88); F.untilt(); F.b(-.28, -1.80, .30, .28, -.10, .62, "lacq"); [F.e(-.27, -1.78 + .56*i, .32, -.284, -1.24 + .56*i, .60, "lacq", .002) for i in range(3)]; [F.limb([(x, y, .30), (x, y, 0)], .018, "steel", 10) for x in (-.24, .24) for y in (-1.74, -.16)]; F.home(); s.f2(X, Y, rot, .64, 1.88)
    # ---- work
    def work(s, X, Y, rot, w=1.4, d=.68, mat="oak", chair=True, two=False):
        """Desk with screen; the sitter is on the +y side and looks to -y. Centre at X, Y."""
        F = s.furn.at(X, Y, rot); F.slab(-w/2, -d/2, w/2, d/2, .715, .742, mat, .02, .006, .003); [F.limb([(x, y, .715), (x*1.03, y*1.06, 0)], (.018, .013), "black", 12) for x in (-w/2 + .08, w/2 - .08) for y in (-d/2 + .08, d/2 - .08)]; F.b(-w/2 + .2, -d/2 + .03, .52, w/2 - .2, -d/2 + .045, .71, "lacq2")
        for q in ((-.33, .33) if two else (0,)): F.soft(q - .27, -d/2 + .12, .86, q + .27, -d/2 + .145, 1.20, "black", .008, seg=2); F.b(q - .26, -d/2 + .1455, .87, q + .26, -d/2 + .147, 1.19, "screen", "s"); F.limb([(q, -d/2 + .115, .95), (q, -d/2 + .10, .745)], .014, "steel", 10); F.slab(q - .10, -d/2 + .03, q + .10, -d/2 + .20, .742, .750, "steel", .03)
        F.e(-.20, .04, .742, .20, .17, .756, "plate", .004); F.soft(.27, .06, .742, .33, .16, .770, "plate", .014); s.cup(F, -w/2 + .18, .02, .742); s.books(F, w/2 - .22, .02, .742, [(.20, .27, .02, "navy", 4), (.19, .26, .018, "mustard", -6)]); F.home(); s.block4(X, Y, rot, w, d)
        if chair: a = math.radians(rot); q = d/2 + .22; s.swivel(X - q*math.sin(a), Y - q*math.cos(a), rot)
    def swivel(s, X, Y, rot, m="headb"):
        """Task chair; the sitter looks to -y of the piece."""
        F = s.furn.at(X, Y, rot)
        for i in range(5): a = 2*math.pi*i/5 + .3; F.limb([(0, 0, .11), (.26*math.cos(a), .26*math.sin(a), .065)], (.022, .012), "black", 10); ball(F, .27*math.cos(a), .27*math.sin(a), 0, .028, "black", 12)
        F.limb([(0, 0, .08), (0, 0, .43)], .022, "chrome", 14); F.soft(-.235, -.23, .43, .235, .23, .505, m, .034, (0, .004, .010), 4, 4, (m, 2, "+")); F.tilt(0, .24, .52, -8); F.soft(-.22, .205, .58, .22, .255, 1.05, m, .024, (0, .012, 0), 4, 4, (m, 1, "+")); F.untilt(); F.limb([(0, .20, .45), (0, .27, .50), (0, .27, .70)], .016, "black", 12, 4); [(F.limb([(q*.25, .06, .46), (q*.285, .06, .52), (q*.285, .06, .66)], .011, "black", 10, 3), F.soft(q*.285 - .028, -.11, .66, q*.285 + .028, .15, .685, "black", .011, seg=2)) for q in (-1, 1)]; F.home()
    def meeting(s, X, Y, rot, L=2.2, W=.95, n=3):
        F = s.furn.at(X, Y, rot); F.slab(-L/2, -W/2, L/2, W/2, .715, .745, "walnut", .10, .03, .004); [F.turned(x, 0, 0, [(0, 0), (.26, 0, 3), (.26, .018, 3), (.07, .05), (.045, .12), (.045, .62), (.12, .70), (.20, .715)], "black", 36) for x in (-L/2 + .5, L/2 - .5)]; s.vase(F, 0, 0, .745, .18); s.books(F, .5, .1, .745, [(.21, .29, .012, "cream", 8), (.21, .29, .010, "navy", -4)]); F.home(); s.block4(X, Y, rot, L, W); a = math.radians(rot)
        for k in range(n):
            x = -L/2 + L*(k + .5)/n
            for sg in (-1, 1): y = sg*(W/2 + .22); s.swivel(X + x*math.cos(a) - y*math.sin(a), Y - (x*math.sin(a) + y*math.cos(a)), rot + (0 if sg > 0 else 180))
    def classdesk(s, X, Y, rot, w=1.1):
        F = s.furn.at(X, Y, rot); F.slab(-w/2, -.22, w/2, .22, .70, .722, "oak", .02, .004); [F.limb([(x, y, .70), (x, y*1.1, 0)], .012, "steel", 10) for x in (-w/2 + .06, w/2 - .06) for y in (-.17, .17)]; s.books(F, -.25, 0, .722, [(.17, .23, .02, "teal", 5)]); s.books(F, .22, .02, .722, [(.17, .23, .016, "brick", -4)]); F.home(); s.block4(X, Y, rot, w, .44); a = math.radians(rot)
        for x in ((-w/4, w/4) if w > .9 else (0,)): s.seat(X + x*math.cos(a) - .44*math.sin(a), Y - (x*math.sin(a) + .44*math.cos(a)), rot)
    def whiteboard(s, X, Y, rot, w=2.0): F = s.furn.at(X, Y, rot); F.soft(-w/2, -.028, .85, w/2, -.002, 2.05, "steel", .006, seg=1); F.b(-w/2 + .025, -.0295, .875, w/2 - .025, -.028, 2.025, "ceramic", "nbtew"); F.e(-.4, -.08, .83, .4, -.02, .85, "steel", .003); [F.limb([(-.25 + .16*i, -.05, .858), (-.13 + .16*i, -.05, .858)], .008, ("navy", "brick", "teal")[i], 8) for i in range(3)]; F.home()
    # ---- fitness
    def treadmill(s, X, Y, rot):
        F = s.furn.at(X, Y, rot); F.soft(-.40, -1.75, .05, .40, -.05, .20, "black", .03, seg=3); F.b(-.24, -1.72, .2005, .24, -.42, .2035, "tyre", "b"); [F.e(q*.32 - .06, -1.72, .20, q*.32 + .06, -.42, .215, "steel", .004) for q in (-1, 1)]; F.soft(-.36, -.42, .20, .36, -.06, .30, "black", .04, seg=3)
        for q in (-1, 1): F.limb([(q*.36, -.14, .20), (q*.37, -.18, .80), (q*.36, -.26, 1.18)], .026, "steel", 14, 4); F.limb([(q*.36, -.26, 1.05), (q*.36, -.70, 1.0)], .018, "black", 12)
        F.tilt(0, -.26, 1.2, 28); F.soft(-.36, -.30, 1.10, .36, -.24, 1.46, "black", .02, seg=3); F.b(-.24, -.3015, 1.20, .24, -.300, 1.42, "screen", "nbtew"); F.untilt(); F.home(); s.f2(X, Y, rot, .8, 1.75)
    def bike(s, X, Y, rot):
        F = s.furn.at(X, Y, rot); [F.limb([(-.25, y, .03), (.25, y, .03)], .028, "black", 12) for y in (-1.02, -.12)]; F.limb([(0, -1.02, .04), (0, -.62, .34), (0, -.12, .04)], .030, "steel", 14, 1, smooth=False); T0 = F.T.copy(); F.T = F.T @ Matrix.Translation((-.035, -.30, .36)) @ Matrix.Rotation(math.radians(90), 4, "Y"); F.turned(0, 0, 0, [(0, 0), (.23, 0, 3), (.24, .035), (.23, .07, 3), (0, .07)], "brick", 44); F.T = T0
        F.limb([(0, -.62, .32), (0, -.80, .88)], .024, "steel", 14); F.soft(-.11, -.98, .88, .11, -.70, .95, "black", .034, (0, 0, .01), 4, 3); F.limb([(0, -.36, .36), (0, -.24, .98)], .024, "steel", 14); F.limb([(-.22, -.42, 1.06), (-.20, -.28, 1.04), (0, -.24, 1.0), (.20, -.28, 1.04), (.22, -.42, 1.06)], .016, "black", 12, 4); F.e(-.09, -.27, 1.05, .09, -.25, 1.18, "screen", .004); [F.limb([(q*.05, -.60, .34), (q*.10, -.60, .34 - q*.17), (q*.20, -.60, .34 - q*.17)], .012, "chrome", 10, 1, smooth=False) for q in (-1, 1)]; F.home(); s.f2(X, Y, rot, .5, 1.1)
    def dumbbells(s, X, Y, rot, w=1.6):
        F = s.furn.at(X, Y, rot); n = int(w/.24)
        for k, (z, y) in enumerate(((.30, -.42), (.62, -.32), (.92, -.22))):
            for yy in (-.07, .07): F.limb([(-w/2, y + yy, z), (w/2, y + yy, z)], .014, "black", 10)
            for i in range(n): x = -w/2 + .12 + i*(w - .1)/n; r = .062 - .008*k; F.limb([(x, y - .09, z + .05), (x, y + .09, z + .05)], .013, "chrome", 10); [F.limb([(x, y + q*.09 - .03, z + .05), (x, y + q*.09 + .03, z + .05)], r, ("black", "teal", "mustard")[k], 14) for q in (-1, 1)]
        for x in (-w/2, w/2): F.limb([(x, -.50, 0), (x, -.10, 1.05)], .022, "black", 12); F.limb([(x, -.02, 0), (x, -.10, 1.05)], .022, "black", 12)
        F.home(); s.f2(X, Y, rot, w, .52)
    def mat_(s, X, Y, rot, m="teal"): F = s.furn.at(X, Y, rot); F.soft(-.31, -.92, .012, .31, .80, .020, m, .003, seg=1); F.limb([(-.31, .84, .055), (.31, .84, .055)], .042, m, 18); F.home()
    def fitball(s, X, Y, r=.30, m="teal"): F = s.furn.at(X, Y); ball(F, 0, 0, .012, r, m, 40); F.home()
    # ---- feature walls
    def slatwall(s, X, Y, rot, w, h=2.9, z=0, m="oak"):
        F = s.furn.at(X, Y, rot); F.b(-w/2, -.012, z, w/2, 0, z + h, "black" if kit.LOD else m, "n"); n = round(w/.062) if kit.LOD else 0; [F.e(-w/2 + w*(i + .5)/n - .019, -.034, z, -w/2 + w*(i + .5)/n + .019, -.012, z + h, m, .003) for i in range(n)]; F.home()
    def panel(s, X, Y, rot, w, h, z=0, m="teal", t=.010):
        F = s.furn.at(X, Y, rot); F.e(-w/2, -t, z, w/2, 0, z + h, m, .003)
        if z == 0 and "skirt" in kit.MATS: F.e(-w/2, -t - .008, .012, w/2, -t + .002, .101, "skirt", .002)      # its own skirting board, over the wall's hidden one
        F.home()
    def disc(s, X, Y, rot, z=2.0, r=.32, m="brass"):
        """Where a sign would hang: a plain lit disc, no name on it."""
        F = s.furn.at(X, Y, rot); T0 = F.T.copy(); F.T = F.T @ Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.radians(90), 4, "X"); F.turned(0, 0, 0, [(r*.94, .004), (r*.94, .012)], "lit", 48, sub=1); F.turned(0, 0, .012, [(r, 0), (r, .018, 2), (0, .018)], m, 56, sub=1); F.T = T0; F.home()
