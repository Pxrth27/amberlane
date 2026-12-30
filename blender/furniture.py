"""Every piece of furniture and fitting. Local coordinates: x across, y = 0 at the wall and negative into the room, z up, metres."""
import math, random
import kit
from mathutils import Matrix, Vector
LOD_ = lambda: kit.LOD
arc = lambda cy, cz, r, a0, a1, n: [(cy + r*math.cos(math.radians(a0 + (a1-a0)*i/n)), cz + r*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]

class Furniture:
    def f2(s, X, Y, rot, w, d, extra=()):
        a = math.radians(rot); c, q = math.cos(a), math.sin(a); t = lambda x, y: (X + x * c - y * q, Y - (x * q + y * c))
        def poly(P): s.p.lines.append("M" + "L".join(f"{t(*p)[0]:.2f} {t(*p)[1]:.2f}" for p in P) + "Z")
        poly([(-w/2, 0), (w/2, 0), (w/2, -d), (-w/2, -d)])
        for e in extra: poly(e)
    # ---- small things
    def books(s, F, x, y, z, items):
        for w, d, h, m, a in items:
            F.tilt(x, y, z, a, "Z"); F.e(x - w/2, y - d/2, z, x + w/2, y + d/2, z + .003, m, .001); F.b(x - w/2 + .003, y - d/2 + .003, z + .003, x + w/2 - .004, y + d/2 - .003, z + h - .003, "paper"); F.e(x - w/2, y - d/2, z + h - .003, x + w/2, y + d/2, z + h, m, .001)
            if LOD_(): F.skin([[(x - w/2 - .0035*math.sin(math.pi*q/5), yy, z + h*q/5) for yy in (y - d/2, y + d/2)] for q in range(6)], m, True)
            else: F.b(x - w/2, y - d/2, z, x - w/2 + .003, y + d/2, z + h, m)
            F.untilt(); z += h
    def bowl(s, F, x, y, z, r=.13, mat="pot"): F.turned(x, y, z, [(0, .003), (r*.40, .0), (r*.46, .0, 1.5), (r*.47, .010), (r*.72, r*.20), (r*.93, r*.42), (r, r*.56, 1.2), (r*.965, r*.56, 1.2), (r*.88, r*.43), (r*.67, r*.22), (r*.36, r*.11), (0, r*.095)], mat, 48)
    def vase(s, F, x, y, z, h=.24, mat="pot", stems=True):
        F.turned(x, y, z, [(0, .0), (h*.20, 0, 1.5), (h*.30, h*.14), (h*.365, h*.36), (h*.30, h*.62), (h*.165, h*.82), (h*.135, h*.92), (h*.170, h, 1), (h*.150, h, 1), (h*.115, h*.92), (h*.12, h*.82)], mat, 40)
        if stems and LOD_():
            r = random.Random(int(h * 1000))
            for i in range(7):
                a = i * .9 + r.random(); t = Vector((x + math.cos(a)*h*.55, y + math.sin(a)*h*.55, z + h*(2.0 + .5*r.random()))); m = Vector((x + math.cos(a)*h*.12, y + math.sin(a)*h*.12, z + h*1.45)); F.limb([(x, y, z + h*.8), m, t], (.0021, .0018, .0011), "bark", 5, 3)
                for k, q in ((.10, 1.2), (.30, -1.2), (.50, 1.), (.70, -1.), (.95, 0)): p = m.lerp(t, k); F.blade(p, (math.cos(a+q), math.sin(a+q), .5), h*.33, h*.15, "leaf2" if i % 2 else "leaf", .6, .22, 4)
    def lampset(s, F, x, y, z, h=.46, r=.15, base="pot"):
        """Table lamp: turned base, brass neck, linen shade with rolled rims."""
        k = h * .52; F.turned(x, y, z, [(0, 0), (r*.50, 0, 2), (r*.52, .010, 2), (r*.40, .016), (r*.46, k*.16), (r*.64, k*.42), (r*.52, k*.70), (r*.20, k*.90), (r*.11, k*.97, 1), (0, k*.975)], base, 32); F.turned(x, y, z, [(.011, k*.96), (.011, k*1.03, 1), (.0055, k*1.05), (.005, h*.80, 1), (0, h*.80)], "brass", 16)
        F.turned(x, y, z, [(r*.982, h*.523), (r*.997, h*.517), (r*1.004, h*.525), (r*.99, h*.545), (r*.81, h*.985), (r*.808, h), (r*.797, h*1.003), (r*.79, h*.99), (r*.975, h*.535)], "lamp", 36)
    # ---- seating
    def sofa(s, X, Y, rot, w=2.1, d=.92, mat="fabric", cush=("throw", "sage")):
        F = s.furn.at(X, Y, rot); aw = .165; F.soft(-w/2+.03, -d+.075, .155, w/2-.03, -.05, .335, mat, .018, seg=2)      # base
        F.soft(-w/2+aw-.03, -.185, .20, w/2-aw+.03, -.012, .735, mat, .055, (0, .006, .006), 3, cord=(mat, 1, "-"))      # back
        for x0, x1 in ((-w/2, -w/2+aw), (w/2-aw, w/2)): F.soft(x0, -d+.005, .15, x1, -.012, .605, mat, .042, (.007, .006, .006), 3, cord=(mat, 1, "-"))
        n = max(2, round((w - .4) / .75)); cw = (w - 2*aw) / n
        for i in range(n):
            x = -w/2 + aw + cw * i; F.soft(x + .003, -d + .0, .328, x + cw - .003, -.175, .468, mat, .040, (.003, .012, .024), 3, 4, (mat, 2, "+-"), seed=i + 11)
            F.tilt(x + cw/2, -.20, .46, -9); F.soft(x + .010, -.365, .462, x + cw - .010, -.185, .865, mat, .060, (.008, .046, .012), 3, 4, (mat, 1, "-"), seed=i + 5); F.untilt()
        for x in (-w/2 + .10, w/2 - .10):
            for y in (-d + .11, -.10): sx = 1 if x > 0 else -1; sy = -1 if y < -.3 else 1; F.limb([(x, y, .157), (x + sx*.012, y + sy*.012, .0)], (.020, .0115), "walnut", 16)
        for i, m in enumerate(cush): F.pillow((-1 if i == 0 else 1) * (w/2 - .41), -.515, .470, .47, .46, .23, m, 21, (12 if i == 0 else -9), seed=i + 3)
        if len(cush) > 1: F.pillow(-w/2 + .70, -.60, .472, .42, .36, .20, "linen", 30, -9, seed=9)
        F.home(); s.f2(X, Y, rot, w, d, [[(-w/2 + .2 + cw*i, -.24), (-w/2 + .2 + cw*(i+1), -.24), (-w/2 + .2 + cw*(i+1), -d), (-w/2 + .2 + cw*i, -d)] for i in range(n)])
    def lounge(s, X, Y, rot, mat="fabric"):
        """Easy chair: tapered walnut frame, paddle arms, two loose cushions."""
        F = s.furn.at(X, Y, rot); F.tilt(0, -.06, .3, -5); F.soft(-.315, -.715, .275, .315, -.10, .415, mat, .042, (.004, .012, .022), 4, 4, (mat, 2, "+-"), seed=3); F.untilt(); F.tilt(0, -.14, .36, -15); F.soft(-.312, -.205, .375, .312, -.055, .875, mat, .052, (.006, .032, .010), 4, 5, (mat, 1, "-"), seed=4); F.untilt()
        for sg in (-1, 1):
            x = sg*.365; F.limb([(x + sg*.010, -.705, .0), (x, -.665, .30), (x, -.655, .545)], (.0115, .019, .015), "walnut", 11); F.limb([(x + sg*.010, .035, .0), (x, -.045, .30), (x, -.075, .53), (x*.97, -.045, .76)], (.0115, .019, .016, .011), "walnut", 11)
            F.limb([(x, -.745, .548), (x, -.60, .560), (x, -.30, .556), (x, -.055, .538)], (.024, .034, .031, .018), "walnut", 14, 4, flat=.36); F.limb([(x, -.668, .245), (x, -.36, .222), (x, -.045, .205)], (.0135, .0165, .0135), "walnut", 12)
        for y, z in ((-.640, .243), (-.090, .212), (-.105, .60)): F.limb([(-.365, y, z), (0, y, z - .004), (.365, y, z)], (.012, .0155, .012), "walnut", 12)
        F.pillow(.02, -.30, .435, .42, .36, .19, "sage" if mat != "linen" else "throw", 21, 4, seed=6); F.home(); s.f2(X, Y, rot, .8, .7)
    def chair(s, x, y, rot, X, Y, R):
        """Dining chair: tapered oak legs that run up into the back, a shaped back rail, an upholstered seat."""
        F = s.furn; F.T = Matrix.Translation((X, -Y, 0)) @ Matrix.Rotation(math.radians(R), 4, "Z") @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
        for sg in (-1, 1):
            F.limb([(sg*.200, -.215, 0), (sg*.190, -.195, .24), (sg*.187, -.190, .425)], (.0105, .0155, .0165), "oak", 10); F.limb([(sg*.200, .245, 0), (sg*.187, .185, .28), (sg*.185, .180, .44), (sg*.183, .200, .62), (sg*.178, .245, .815)], (.0105, .0165, .0175, .0145, .0100), "oak", 10)
            F.soft(sg*.187-.0085, -.185, .372, sg*.187+.0085, .178, .425, "oak", .004, seg=2)
        for yy in (-.190, .180): F.soft(-.185, yy-.0085, .372, .185, yy+.0085, .425, "oak", .004, seg=2)
        F.soft(-.222, -.225, .404, .222, .168, .484, "fabric", .022, (.002, .002, .016), 3, 4, ("fabric", 2, "+"), .0038)
        F.limb([(-.192, .218, .752), (-.120, .262, .756), (0, .284, .758), (.120, .262, .756), (.192, .218, .752)], (.0075, .0098, .0105, .0098, .0075), "oak", 14, 4, flat=6.2); F.home()
    # ---- tables
    def coffee(s, X, Y, rot, w=1.0, d=.55):
        F = s.furn.at(X, Y, rot); F.slab(-w/2, -d, w/2, 0, .362, .390, "walnut", .035, .016); F.slab(-w/2+.075, -d+.065, w/2-.075, -.065, .135, .150, "walnut", .015, .004, .002)
        for sx in (-1, 1):
            for sy in (-1, 1): F.limb([(sx*(w/2-.065), -d/2 + sy*(d/2-.06), .364), (sx*(w/2-.052), -d/2 + sy*(d/2-.047), 0)], (.0185, .0110), "walnut", 18)
            F.soft(sx*(w/2-.065)-.008, -d+.07, .318, sx*(w/2-.065)+.008, -.07, .362, "walnut", .003, seg=1)
        for y in (-d+.06, -.06): F.soft(-w/2+.07, y-.008, .318, w/2-.07, y+.008, .362, "walnut", .003, seg=1)
        s.books(F, -.20, -.29, .39, [(.30, .23, .032, "sage", 6), (.25, .19, .026, "throw", -9)]); s.bowl(F, .20, -.33, .39, .125); s.books(F, .12, -.28, .15, [(.32, .24, .03, "lacq2", 3)]); F.home(); s.f2(X, Y, rot, w, d)
    def rug(s, X, Y, rot, w, d):
        F = s.furn.at(X, Y, rot); F.r(-w/2, -d, .012, w/2, 0, .026, "rug", .006, 2)
        for x0, y0, x1, y1 in ((-w/2, -d, w/2, -d+.035), (-w/2, -.035, w/2, 0), (-w/2, -d+.035, -w/2+.035, -.035), (w/2-.035, -d+.035, w/2, -.035)): F.e(x0, y0, .012, x1, y1, .0285, "headb", .004)
        F.home()
    def tabletop(s, F, r, h, m, t=.024): F.turned(0, 0, 0, [(r-.055, h-t), (r-.022, h-t*.90, 2), (r-.002, h-t*.42, 2), (r, h-.004, 1.5), (r-.004, h, 0)], m, 64, sub=2); P = [(math.cos(2*math.pi*i/64)*(r-.004), math.sin(2*math.pi*i/64)*(r-.004), h) for i in range(64)] if LOD_() else [(math.cos(2*math.pi*i/10)*(r-.004), math.sin(2*math.pi*i/10)*(r-.004), h) for i in range(10)]; F.face(P, m); F.sm.add(len(F.f)-1)
    def side(s, X, Y, lamp=True, sz=.5):
        F = s.furn.at(X, Y); s.tabletop(F, sz/2, .485, "walnut"); F.turned(0, 0, 0, [(.165, 0, 2), (.165, .006, 2), (.150, .011), (.045, .016), (.018, .030), (.0125, .07), (.0125, .40), (.020, .450), (.055, .461)], "black", 44)
        if lamp: s.lampset(F, .02, .02, .485, .50, .17); s.books(F, -.11, -.13, .485, [(.16, .11, .02, "throw", 20)])
        F.home(); s.f2(X, Y - sz/2, 0, sz, sz)
    def round(s, X, Y, r=.24, h=.45, m="walnut"):
        F = s.furn.at(X, Y); s.tabletop(F, r, h, m); F.turned(0, 0, 0, [(r*.62, 0, 2), (r*.62, .006, 2), (r*.56, .011), (.045, .016), (.020, .032), (.0135, .08), (.0135, h-.09), (.022, h-.045), (.06, h-.024)], "black", 44); s.vase(F, r*.25, .02, h, .13) if r < .3 else (s.books(F, -.08, .05, h, [(.28, .21, .03, "sage", 12)]), s.bowl(F, .16, -.10, h, .10)); F.home(); s.p.lines.append(f"M{X-r:.2f} {Y:.2f}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z")
    def tv(s, X, Y, rot, w=2.0, d=.38):
        big = w > 1.7; F = s.furn.at(X, Y, rot)
        if big and LOD_():                          # timber slats on a dark backing, floor to shelf height above the screen
            W = min(w, 2.0); F.b(-W/2, -.012, .02, W/2, 0, 2.45, "black", "n"); m = round(W / .046)
            for i in range(m): x = -W/2 + W*(i+.5)/m; F.c(x-.0155, -.034, .02, x+.0155, -.012, 2.45, "oak", "z", .003, "ntb")
        y1 = -.036 if big else 0; body = "walnut" if big else "oak"; F.e(-w/2, -d, .20, w/2, y1, .482, body, .002); n = max(2, round(w / .55)); F.b(-w/2+.012, -d-.004, .212, w/2-.012, -d+.001, .474, "black", "n")
        for i in range(n): x = -w/2 + w*i/n; F.e(x+.0022, -d-.020, .2025, x+w/n-.0022, -d-.002, .452, "lacq" if not big else "walnut", .002)      # fronts stop short of the top: a finger groove instead of handles
        F.slab(-w/2-.008, -d-.024, w/2+.008, y1, .482, .502, "counter" if big else "oak", .004, .003, .0025); sw = min(.70, w*.42); y = -.045 if big else -.012; z = .88; h = sw * 1.125
        F.soft(-sw, y-.026, z, sw, y, z+h, "black", .006, seg=2); F.b(-sw+.005, y-.0268, z+.010, sw-.005, y-.0258, z+h-.005, "screen", "nbtew"); F.b(-sw*.45, y, z+h*.2, sw*.45, y+.034 if big else 0, z+h*.7, "black", "ns"); F.b(-w/2+.1, -d+.05, 0, w/2-.1, -.05, .20, "black", "tb")
        if big: F.soft(-.45, -.215, .504, .45, -.125, .562, "black", .022, seg=4); F.limb([(-.02, -.2155, .533), (.02, -.2155, .533)], .0022, "steel", 6)
        s.vase(F, w/2-.22, -.2, .502, .22); s.books(F, -w/2+.24, -.2, .502, [(.26, .19, .03, "headb", 4), (.22, .17, .024, "lacq2", -6)]); F.home(); s.f2(X, Y, rot, w, d)
    def dining(s, X, Y, rot, L=1.55, W=.85, seats=6):
        """Centre at X,Y; long side along local x."""
        F = s.furn.at(X, Y, rot); F.slab(-L/2, -W/2, L/2, W/2, .722, .750, "walnut", .045, .022, .003)
        for sy in (-1, 1): F.soft(-L/2+.13, sy*(W/2-.115)-.010, .655, L/2-.13, sy*(W/2-.115)+.010, .722, "walnut", .003, seg=1)
        for sx in (-1, 1):
            F.soft(sx*(L/2-.135)-.010, -W/2+.115, .655, sx*(L/2-.135)+.010, W/2-.115, .722, "walnut", .003, seg=1)
            for sy in (-1, 1): F.limb([(sx*(L/2-.135), sy*(W/2-.115), .722), (sx*(L/2-.128), sy*(W/2-.108), .50), (sx*(L/2-.105), sy*(W/2-.085), 0)], (.0330, .0295, .0155), "walnut", 22, 5)
        F.e(-L/2+.10, -.17, .7502, L/2-.10, .17, .7528, "linen", .0012); s.bowl(F, .02, 0, .7528, .16)
        if LOD_():
            for a, b, q in ((-.035, .030, 0), (.048, .038, 1), (.012, -.048, 2)): F.turned(.02+a, b, .7528+.033, [(0, .002), (.014, .001), (.030, .013), (.0375, .036), (.031, .060), (.014, .072), (.004, .0705), (0, .069)], "fruit", 22); F.turned(.02+a, b, .7528+.033, [(.005, .0700), (.004, .0735), (0, .0745)], "bark", 6)
        s.vase(F, -.36, .03, .7528, .19); F.home(); ch = [(-L/4, W/2+.12, 0), (L/4, W/2+.12, 0), (-L/4, -W/2-.12, 180), (L/4, -W/2-.12, 180)] + ([(-L/2-.12, 0, 90), (L/2+.12, 0, -90)] if seats > 4 else [])
        for c in ch: s.chair(c[0], c[1], c[2], X, Y, rot)
        a = math.radians(rot); hx = L/2 if abs(math.cos(a)) > .5 else W/2; hy = W/2 if abs(math.cos(a)) > .5 else L/2; s.p.rect(X-hx, Y-hy, X+hx, Y+hy)
        for (x, y, r) in ch: cx, cy = X + x*math.cos(a) - y*math.sin(a), Y - (x*math.sin(a) + y*math.cos(a)); s.p.rect(cx-.2, cy-.2, cx+.2, cy+.2)
        F.at(X, Y); F.cyl(0, 0, 1.99, 2.93, .0028, "black", n=8, caps=False); F.turned(0, 0, 0, [(0, 2.905), (.050, 2.907, 1.5), (.055, 2.925, 1.5), (.055, 2.945)], "brass", 32)      # pendant: spun brass dome, white inside, opal globe
        F.turned(0, 0, 1.70, [(.2555, .0005), (.2580, .003), (.2575, .008), (.2520, .040), (.2300, .100), (.1850, .158), (.1200, .202), (.0600, .226), (.0260, .2345, 1.5), (.0230, .2370, 1), (.0230, .2720, 1.5), (.0140, .2800), (.0060, .2830), (.0055, .2960, 1), (0, .2965)], "brass", 64); F.turned(0, 0, 1.70, [(0, .214), (.055, .210), (.115, .188), (.178, .146), (.223, .092), (.246, .038), (.2545, .003), (.2555, .0005)], "plate", 64)
        F.turned(0, 0, 1.755, [(0, 0), (.022, .005), (.040, .024), (.046, .048), (.040, .074), (.022, .092), (.018, .110), (.018, .15)], "lit", 20); F.home()
    # ---- bedroom
    def headboard(s, F, hw, H_, n):
        """Padded headboard: one cloth surface sewn into upright channels."""
        k = 8 if LOD_() else 2; m = n*k; D = .072
        def dep(i): t = abs((i % k)/k*2 - 1) if i % k or 1 else 1; t = 1 if i % k == 0 else t; return .018 + D * (1 - t**3.2)**.5
        rows = [(.10, 1), (.35, 1), (.62, 1), (.90, 1), (H_-.055, 1)] + [(H_-.055 + .055*math.sin(a), math.cos(a)) for a in ((.35, .7, 1.05, 1.35, 1.5708) if LOD_() else (1.5708,))]
        def P(i, z, q): x = -hw/2 + hw*i/m; e = min(1, min(x + hw/2, hw/2 - x)/.03 + .25); return (x, -.02 - (dep(i)*e)*q - .004*(1-q), z)
        F.skin([[P(i, z, q) for i in range(m+1)] for z, q in rows], "headb", False, False); F.e(-hw/2, -.024, .10, hw/2, 0, H_-.002, "headb", .002)
    def bed(s, X, Y, rot, w=1.65, d=2.05, tone="throw"):
        F = s.furn.at(X, Y, rot); H_ = 1.18; n = max(6, round((w + .7) / .19)); hw = w + .7; s.headboard(F, hw, H_, n)
        F.soft(-w/2-.05, -d-.015, .135, w/2+.05, -.09, .300, "oak", .010, seg=3); F.b(-w/2+.08, -d+.12, 0, w/2-.08, -.2, .14, "black", "tb"); F.soft(-w/2, -d+.02, .285, w/2, -.095, .535, "linen", .055, (.006, .006, .008), 4, 4, ("linen", 2, "+"), .0035, skip="z-")
        # the quilt: heavy linen that settles over the sides, rounds the corners and ends in a hem
        r = random.Random(int(X * 31 + Y * 17)); ph = [r.uniform(0, 6) for _ in range(8)]; nx, ny = (38, 28) if LOD_() else (10, 6); B = d - .64; Lx, Ly = w/2 + .235, B + .235; R = .055
        def cloth(a, b, lift=.0, zz=.562):
            ex = max(0, abs(a) - (w/2 - .035)); ey = max(0, b - (B - .035)); e = (ex**9 + ey**9)**(1/9); sg = 1 if a > 0 else -1; q = min(e/R, 1.5708); out = R*math.sin(q); drop = R*(1 - math.cos(q)) + max(0, e - R*1.5708); g = min(1, max(0, e - .03)/.16)
            m = math.hypot(ex, ey) or 1; dx, dy = ex/m, ey/m; al = b if ex > ey else a; out += .012*g*math.sin(8.5*al + ph[3]) + .007*g*math.sin(19*al + ph[4]) + .020*g + .012*g*(2*dx*dy)**2 + lift
            top = 1 - min(1, drop/.06); puff = .016*(1 - (a/(w/2 + .2))**4) + .0065*math.sin(5.2*a + 2.1*b + ph[0])*math.sin(3.4*b - 1.3*a + ph[1]) + .0032*math.sin(10*a - 7*b + ph[2]) + .0022*math.sin(17*b + 5*a + ph[5])
            x = (sg*(w/2 - .035) + sg*dx*out) if ex else a; y = -.64 - ((B - .035) + dy*out if ey else b); return (x, y, zz + puff*top + lift*top - drop)
        roll = [cloth(-Lx + 2*Lx*i/nx, 0) for i in range(nx+1)]; fr = [[(p[0], p[1] + .018*math.sin(q)*(1 if abs(p[0]) < w/2 else .4) , p[2] - .022*(1 - math.cos(q))) for p in roll] for q in ((3.0, 2.3, 1.57, .8) if LOD_() else (1.57,))]
        G = fr + [[cloth(-Lx + 2*Lx*i/nx, Ly*j/ny) for i in range(nx+1)] for j in range(ny+1)]; hem = [(p[0]*.992, p[1] + .010, p[2] + .012) for p in G[-1]]; F.skin(G + [hem], "linen", True, False)
        if LOD_():                                  # the top sheet folded back over the quilt
            G = [[(lambda p: (p[0], p[1], p[2]))(cloth(-Lx*.985 + 2*Lx*.985*i/nx, .002 + .25*j/7, .0085)) for i in range(nx+1)] for j in range(8)]; e = [(p[0], p[1] + .004, p[2] - .007) for p in G[-1]]; f0 = [[(p[0], p[1] + .024*math.sin(q), p[2] - .028*(1 - math.cos(q))) for p in G[0]] for q in (2.6, 1.57, .8)]; F.skin(f0 + G + [e], "linen", True, False)
        a0, a1 = B - .60, B - .10; m = 9 if LOD_() else 2; G = [[cloth(-Lx*.955 + 2*Lx*.955*i/nx, a0 + (a1-a0)*j/m, .013 + .0025*math.sin(j*1.9 + ph[6])) for i in range(nx+1)] for j in range(m+1)]; f = lambda g, k: [(p[0], p[1] + k*.004, p[2] - .010) for p in g]; F.skin([f(G[0], 1)] + G + [f(G[-1], -1)], tone, True, False)
        for x in (-w/4, w/4): F.pillow(x, -.185, .530, .70, .46, .24, "linen", 40, 0, seed=int(x*10)+20); F.pillow(x*.98, -.355, .545, .66, .43, .23, "linen", 46, 2 if x > 0 else -3, seed=int(x*10)+30)
        F.pillow(-w/8, -.520, .565, .46, .44, .22, tone, 34, 5, seed=41); F.pillow(w/8+.05, -.600, .570, .52, .32, .19, "headb", 36, -6, seed=42)
        for x in (-w/2-.4, w/2+.4):                  # bedside tables
            F.e(x-.225, -.415, .17, x+.225, -.03, .484, "walnut", .002); F.b(x-.213, -.420, .182, x+.213, -.414, .478, "black", "n"); F.slab(x-.232, -.440, x+.232, -.028, .484, .500, "walnut", .006, .004, .002); [F.e(x-.2235, -.436, a, x+.2235, -.418, b, "walnut", .002) for a, b in ((.172, .3245), (.3275, .480))]; F.b(x-.2, -.38, 0, x+.2, -.06, .17, "black", "tb")
            if LOD_(): [F.bar((x-.065, -.436, z), (x+.065, -.436, z), (0, -.022, 0), "brass", .0045, 10, .018) for z in (.425, .270)]
            s.lampset(F, x, -.2, .50, .44, .145, "ceramic" if x < 0 else "pot"); s.books(F, x+.12, -.33, .50, [(.17, .12, .022, "sage", 12)]) if x > 0 else None
        F.home(); s.f2(X, Y, rot, w, d, [[(-w/2+.08, -.1), (-.04, -.1), (-.04, -.5), (-w/2+.08, -.5)], [(.04, -.1), (w/2-.08, -.1), (w/2-.08, -.5), (.04, -.5)], [(-w/2, -.72), (w/2, -.72), (w/2, -d), (-w/2, -d)], [(-w/2-.63, 0), (-w/2-.17, 0), (-w/2-.17, -.42), (-w/2-.63, -.42)], [(w/2+.17, 0), (w/2+.63, 0), (w/2+.63, -.42), (w/2+.17, -.42)]])
    def wardrobe(s, X, Y, rot, w=1.8, d=.6, h=2.35):
        F = s.furn.at(X, Y, rot); F.e(-w/2, -d+.022, .08, w/2, 0, h, "oak", .002); F.b(-w/2+.03, -d+.05, 0, w/2-.03, -.02, .08, "black", "tb"); n = round(w / .5); F.b(-w/2+.016, -d+.019, .09, w/2-.016, -d+.0225, h-.018, "black", "n")
        for i in range(n):
            x = -w/2 + w*i/n; m = "oak" if i % 2 else "lacq"; F.e(x+.0018, -d, .083, x + w/n - .0018, -d+.020, h-.003, m, .002); hx = x + (w/n-.042 if i % 2 == 0 else .042)
            if LOD_(): F.bar((hx, -d, .80), (hx, -d, 1.60), (0, -.032, 0), "brass", .0062, 14, .05)
            else: F.b(hx-.007, -d-.035, .80, hx+.007, -d-.02, 1.60, "brass")
        F.home(); s.f2(X, Y, rot, w, d, [[(-w/2, -d/2), (w/2, -d/2), (w/2, -d/2), (-w/2, -d/2)]])
    def curtain(s, X0, Y0, X1, Y1, z=2.6, side=1, amp=.036):
        """A lined drape on a hidden track: even S-folds under a flat heading, loosening towards a weighted hem."""
        F = s.furn; L = math.hypot(X1-X0, Y1-Y0); m = max(2, round(L / .128)); wv = L / m; k = 14 if LOD_() else 3; n = m * k; dx, dy = (X1-X0)/L, (Y1-Y0)/L; rr = random.Random(int(X0*13 + Y0*7)); ph = [rr.uniform(-1, 1) for _ in range(m + 3)]
        def P(i, q):                                # q: 0 floor .. 1 track
            u = L*i/n; c = u/wv; w = int(c); f = c - w; f = f*f*(3 - 2*f); p = ph[w]*(1-f) + ph[w+1]*f; fr = (1-q)**1.3; A = amp*(.74 + .42*fr)*(1 + .10*p + .38*p*fr); a = 2*math.pi*c + .95*p*fr + .25*math.sin(c*2.1 + ph[0]*3); o = A*math.sin(a); sh = wv*.17*math.sin(2*a)*(.8 + .2*fr) + .016*p*fr*min(1, min(u, L-u)/.05); return (X0 + dx*(u+sh) - dy*o, -(Y0 + dy*(u+sh) + dx*o), .010 + (z-.010)*q)
        Q = (0, .045, .16, .33, .52, .72, .88, .955, 1) if LOD_() else (0, 1); G = [[P(i, q) for i in range(n+1)] for q in Q]
        if LOD_(): G = [[(p[0], p[1], p[2] + .02) for p in G[0]]] + G
        F.skin(G, "curtain", False, True)
        if LOD_():                                  # sewn heading tape and the track it hangs from
            t = .016; F.skin([[(P(i, 1 - h/z)[0] + dy*t*.12, P(i, 1 - h/z)[1] + dx*t*.12, z - h) for i in range(n+1)] for h in (.0, .055)], "curtain", True, False)
    # ---- kitchen
    def counter(s, X, Y, rot, w, d=.6, hob=None, sink=None, upper=True, gap=None, blank=99):
        """blank: first front that sits in a corner behind another run, so it stays a plain filler."""
        F = s.furn.at(X, Y, rot); F.b(-w/2, -d+.045, .1, w/2, 0, .84 if sink is None else .67, "oak"); F.b(-w/2, -d+.05, .60, w/2, -d+.062, .85, "black"); [F.b(q0, -d+.05, .66, q1, 0, .85, "oak") for q0, q1 in ((-w/2, -w/2+.018), (w/2-.018, w/2))] if sink is not None else None; F.b(-w/2, -d+.09, 0, w/2, -.02, .1, "black", "tb"); n = max(1, round(w/.5)); zt = .88
        X_ = [-w/2, w/2] if sink is None else [-w/2, sink-.25, sink+.25, w/2]      # stone top, cut out round the sink
        def stone(x0, y0, x1, y1, skip): F.c(x0, y0, .85, x1, y1, zt, "granite", "x", .003, skip) if LOD_() else F.b(x0, y0, .85, x1, y1, zt, "granite", skip)
        for k, (a, b) in enumerate(zip(X_, X_[1:])):
            if sink is not None and k == 1: stone(a, -d, b, -d+.10, "ew"); stone(a, -.14, b, 0, "ew"); continue
            stone(a, -d, b, 0, "" if sink is None else ("" if a == -w/2 else "w") + ("" if b == w/2 else "e"))
        for i in range(n):
            x = -w/2 + w*i/n; W = w/n; dr = i % 3 == 1 and LOD_() and i < blank
            for z0, z1 in (((.105, .42), (.4235, .64), (.6435, .822)) if dr else ((.105, .822),)):
                F.e(x+.0014, -d+.02, z0, x+W-.0014, -d+.042, z1, "lacq", .002)
                if i >= blank: continue
                if LOD_(): F.bar((x+W*.27, -d+.02, z1-.045), (x+W*.73, -d+.02, z1-.045), (0, -.026, 0), "brass", .0048, 8, .02)
                else: F.b(x+W*.3, -d, z1-.05, x+W*.7, -d+.02, z1-.04, "brass")
        if hob is not None:
            F.slab(hob-.31, -d+.085, hob+.31, -.10, zt, zt+.0065, "screen", .008, .0, .002)
            for a, R in ((-.16, .052), (.16, .04)):
                for b in (-.21, -.40):
                    F.turned(hob+a, b, zt+.0065, [(R+.014, 0), (R+.013, .004, 1), (R+.002, .006, 1), (R, .012, 1), (R*.62, .0135), (R*.60, .0205, 1), (0, .0215)], "black", 24)
                    if LOD_(): [F.limb([(hob+a+math.cos(q)*.105, b+math.sin(q)*.088, zt+.0065), (hob+a+math.cos(q)*.103, b+math.sin(q)*.086, zt+.030), (hob+a+math.cos(q)*.092, b+math.sin(q)*.077, zt+.0365), (hob+a+math.cos(q)*.026, b+math.sin(q)*.023, zt+.0365)], .0044, "black", 6, 2) for q in (.785, 2.356, 3.927, 5.498)]
            if LOD_():
                [(F.turned(hob-.09+.06*k, -d+.115, zt+.0065, [(.0165, 0), (.0160, .003, .8), (.0130, .004), (.0122, .019, 1.2), (0, .0195)], "steel", 28), F.b(hob-.0915+.06*k, -d+.103, zt+.0255, hob-.0885+.06*k, -d+.117, zt+.0263, "black", "b")) for k in range(4)]
                F.turned(hob+.16, -.21, zt+.0365, [(0, 0), (.082, 0), (.0895, .006), (.0905, .020), (.0905, .100), (.0935, .1045, .8), (.0935, .1060, .8), (.0880, .1050), (.0870, .098), (.0868, .02), (.080, .008), (0, .007)], "steel", 40); F.limb([(hob+.248, -.21, zt+.122), (hob+.275, -.212, zt+.128), (hob+.34, -.22, zt+.132), (hob+.42, -.232, zt+.136)], (.0065, .0075, .0092, .0085), "black", 14, 4); F.limb([(hob+.236, -.209, zt+.118), (hob+.262, -.211, zt+.125)], .0055, "steel", 10)
        if sink is not None:
            a, b, y0, y1, zb = sink-.25, sink+.25, -d+.10, -.14, zt-.20; rk = 5 if LOD_() else 1
            [F.face(P, "granite") for P in ([(a, y0, .85), (a, y1, .85), (a, y1, zt), (a, y0, zt)], [(b, y1, .85), (b, y0, .85), (b, y0, zt), (b, y1, zt)])]
            def ring(i, z, R):
                P = []
                for cx, cy, a0 in ((b-i-R, y1-i-R, 0), (a+i+R, y1-i-R, 90), (a+i+R, y0+i+R, 180), (b-i-R, y0+i+R, 270)): P += [(cx + R*math.cos(math.radians(a0 + 90*q/rk)), cy + R*math.sin(math.radians(a0 + 90*q/rk)), z) for q in range(rk+1)]
                return P + P[:1]
            G = [ring(-.012, .850, .012), ring(.0, .850, .022), ring(.0015, .846, .022), ring(.003, zb+.03, .024), ring(.009, zb+.010, .028), ring(.022, zb+.002, .032), ring(.04, zb, .034)]; F.skin(G, "steel", False, False); F.face(G[-1][:-1], "steel"); F.sm.add(len(F.f)-1)
            F.turned(sink, (y0+y1)/2, zb, [(.046, .0), (.045, .0025, .8), (.036, .0015), (.034, -.004), (0, -.004)], "chrome", 32); F.turned(sink, (y0+y1)/2, zb, [(.020, -.004), (.020, .002, .8), (0, .003)], "chrome", 20)
            F.turned(sink, -.075, zt, [(.029, 0), (.028, .005, 1), (.0175, .009), (.0165, .11), (.0150, .115)], "chrome", 32); F.limb([(sink, -.075, zt+.10), (sink, -.075, zt+.22), (sink, -.075, zt+.30), (sink, -.095, zt+.365), (sink, -.155, zt+.400), (sink, -.225, zt+.385), (sink, -.262, zt+.325), (sink, -.268, zt+.255)], .0112, "chrome", 16, 6); F.turned(sink, -.268, zt+.225, [(0, 0), (.0125, 0, 1), (.0135, .012), (.0128, .035, 1), (.011, .037)], "chrome", 24); F.limb([(sink+.014, -.075, zt+.070), (sink+.040, -.075, zt+.076), (sink+.092, -.077, zt+.098)], (.0062, .0052, .0040), "chrome", 12, 3)
        if LOD_():                                  # what a used counter carries
            q = [x for x in (-w/2+.22, w/2-.25, -w/2+.62) if (sink is None or abs(x-sink) > .42) and (hob is None or abs(x-hob) > .5)]
            if q: x = q[0]; [(F.turned(x+k*.115, -.11, zt, [(0, .001), (.040, .0), (.0455, .004), (.0470, .012), (.0470, h-.004), (.0455, h, .8), (.041, h+.001)], m, 28), F.turned(x+k*.115, -.11, zt+h, [(.0415, .0005), (.0455, .001, .8), (.0460, .013), (.0440, .0175), (0, .0185)], "oak", 28)) for k, h, m in ((-1, .15, "ceramic"), (0, .115, "pot"), (1, .085, "ceramic"))]
            if len(q) > 1: F.tilt(q[1], -.03, zt, -10); F.soft(q[1]-.12, -.046, zt, q[1]+.12, -.028, zt+.34, "walnut", .006, seg=3); F.untilt()
        if upper:
            F.face([(w/2, -.006, zt), (-w/2, -.006, zt), (-w/2, -.006, 1.5), (w/2, -.006, 1.5)][::-1], "splash") if gap is None else [F.face([(a, -.006, zt), (b, -.006, zt), (b, -.006, zz), (a, -.006, zz)], "splash") for a, b, zz in ((-w/2, gap[0], 1.5), (gap[0], gap[1], .985), (gap[1], w/2, 1.5))]
            for a, b in ([(-w/2, w/2)] if gap is None else [(-w/2, gap[0]), (gap[1], w/2)]):
                if b - a > .3:
                    k = max(1, round((b-a)/.45)); F.b(a, -.32, 1.5, b, 0, 2.25, "oak")
                    for i in range(k): F.e(a+(b-a)*i/k+.0014, -.342, 1.482, a+(b-a)*(i+1)/k-.0014, -.321, 2.25, "lacq", .002)
                    F.b(a+.03, -.06, 1.488, b-.03, -.035, 1.4995, "lit", "tns")
            if hob is not None and gap is None: F.soft(hob-.30, -.40, 1.432, hob+.30, -.02, 1.485, "steel", .008, seg=3); F.b(hob-.25, -.36, 1.4305, hob+.25, -.08, 1.4325, "black", "t"); [F.b(hob-.24+.12*q, -.36, 1.4295, hob-.235+.12*q, -.08, 1.431, "steel", "t") for q in range(5)] if LOD_() else None
        F.home(); ex = []
        if hob is not None: ex.append([(hob-.3, -.12), (hob+.3, -.12), (hob+.3, -d+.1), (hob-.3, -d+.1)])
        if sink is not None: ex.append([(sink-.24, -.14), (sink+.24, -.14), (sink+.24, -d+.12), (sink-.24, -d+.12)])
        s.f2(X, Y, rot, w, d, ex)
    def fridge(s, X, Y, rot):
        F = s.furn.at(X, Y, rot); F.soft(-.33, -.592, .035, .33, 0, 1.785, "steel", .010, seg=2); F.b(-.318, -.603, .06, .318, -.590, 1.775, "black", "n"); F.soft(-.33, -.667, .055, .33, -.602, 1.166, "steel", .018, (0, .005, 0), 4, 3); F.soft(-.33, -.667, 1.171, .33, -.602, 1.782, "steel", .018, (0, .005, 0), 4, 3); F.b(-.31, -.60, 0, .31, -.03, .05, "black", "t")
        for a, b in ((.56, 1.11), (1.225, 1.62)): F.bar((-.272, -.667, a), (-.272, -.667, b), (0, -.042, 0), "chrome", .0095, 18, .05)
        F.home(); s.f2(X, Y, rot, .66, .66)
    def washer(s, X, Y, rot):
        F = s.furn.at(X, Y, rot); F.soft(-.30, -.60, .012, .30, 0, .86, "plate", .014, seg=3); T0 = F.T.copy(); F.T = F.T @ Matrix.Translation((0, -.60, .41)) @ Matrix.Rotation(math.radians(90), 4, "X"); F.turned(0, 0, 0, [(.215, -.004), (.215, .008, 1.5), (.206, .022), (.188, .028), (.170, .024, 1), (.163, .010)], "chrome", 64); F.turned(0, 0, 0, [(.164, .010), (.140, .024), (.085, .036), (0, .040)], "screen", 48); F.T = T0
        F.b(-.285, -.6015, .725, .285, -.599, .7265, "black", "n"); F.e(-.275, -.603, .745, -.09, -.599, .838, "plate", .002)      # drawer and controls
        F.e(-.02, -.6025, .762, .135, -.599, .822, "screen", .001); T0 = F.T.copy(); F.T = F.T @ Matrix.Translation((.215, -.60, .792)) @ Matrix.Rotation(math.radians(90), 4, "X"); F.turned(0, 0, 0, [(.033, 0), (.032, .004, 1), (.026, .005), (.0245, .022, 1.5), (0, .0235)], "chrome", 40); F.T = T0; F.home()
    # ---- bathroom
    def wc(s, X, Y, rot):
        """Close-coupled suite with a full skirt and a slim, closed seat."""
        F = s.furn.at(X, Y, rot); F.soft(-.188, -.165, .392, .188, -.004, .790, "ceramic", .032, (.004, .006, 0), 5, 3); F.soft(-.194, -.171, .788, .194, 0, .818, "ceramic", .010, (0, 0, .003), 3); F.turned(0, -.085, .8195, [(.024, 0), (.0235, .004, 1), (0, .0052)], "chrome", 32)
        F.turned(0, -.405, 0, [(.118, .0), (.121, .006), (.120, .10), (.124, .20), (.146, .30), (.172, .362), (.180, .388), (.176, .398), (.15, .400)], "ceramic", 56, 1.30); F.soft(-.108, -.42, .0, .108, -.02, .398, "ceramic", .03, seg=4)
        F.turned(0, -.405, .401, [(.15, .0), (.184, .0005), (.1885, .004), (.1885, .0085), (.186, .011, .8), (.1865, .0125, .8), (.189, .015), (.1885, .022), (.182, .0275), (.12, .0315), (0, .0325)], "plate", 56, 1.27); [F.limb([(x-.022, -.172, .417), (x+.022, -.172, .417)], .009, "chrome", 14) for x in (-.075, .075)]
        F.home(); s.f2(X, Y, rot, .4, .17); a = math.radians(rot); cx, cy = X + .38*math.sin(a), Y + .38*math.cos(a); s.p.lines.append(f"M{cx-.2:.2f} {cy:.2f}a.2 .2 0 1 0 .4 0a.2 .2 0 1 0 -.4 0Z")
    def basin(s, X, Y, rot, w=.62):
        F = s.furn.at(X, Y, rot); F.e(-w/2+.004, -.438, .50, w/2-.004, 0, .800, "walnut", .002); F.b(-w/2+.014, -.441, .510, w/2-.014, -.437, .797, "black", "n"); [F.e(-w/2+.0055, -.456, a, w/2-.0055, -.439, b, "walnut", .002) for a, b in ((.502, .6445), (.6475, .790))]; F.slab(-w/2-.008, -.464, w/2+.008, 0, .802, .824, "counter", .006, .003, .0025)
        if LOD_(): [F.bar((-.075, -.456, z), (.075, -.456, z), (0, -.022, 0), "brass", .0045, 10, .02) for z in (.600, .748)]
        F.turned(0, -.251, .824, [(0, .0), (.095, 0), (.103, .003), (.150, .024), (.184, .064), (.1995, .114), (.2005, .1185), (.1985, .1205), (.1955, .1185), (.180, .068), (.147, .032), (.098, .0135), (.03, .0095), (0, .0095)], "ceramic", 56); F.turned(0, -.251, .8335, [(.0225, 0), (.0215, .003, .8), (.010, .0036), (0, .0036)], "chrome", 28)
        F.turned(0, -.0245, .824, [(.0215, 0), (.0210, .004, 1), (.0150, .0070), (.0145, .115), (.0135, .119), (0, .1195)], "brass", 32); F.limb([(0, -.0245, .93), (0, -.0245, .990), (0, -.031, 1.030), (0, -.060, 1.061), (0, -.105, 1.066), (0, -.142, 1.048), (0, -.156, 1.015)], .0098, "brass", 18, 6); F.limb([(.012, -.0245, .912), (.030, -.0245, .918), (.068, -.0255, .934)], (.0055, .0046, .0036), "brass", 12, 3)
        F.soft(-w/2+.02, -.026, 1.08, w/2-.02, -.008, 1.95, "black", .005, seg=2); F.b(-w/2+.0275, -.0268, 1.0875, w/2-.0275, -.0255, 1.9425, "mirror", "nbtew"); F.b(-w/2+.035, -.008, 1.1, w/2-.035, -.001, 1.93, "lit", "ns")
        if LOD_():                                  # soap pump and tumbler
            x = w/2-.07; F.turned(x, -.10, .824, [(0, .0005), (.024, 0), (.0275, .004), (.0280, .085), (.0250, .102), (.0130, .110, .8), (.0125, .116)], "throw" if w > .55 else "ceramic", 32); F.turned(x, -.10, .934, [(.0145, .0), (.0145, .013, 1), (.0045, .015), (.0042, .038), (0, .038)], "brass", 24); F.limb([(x, -.100, .971), (x, -.112, .973), (x, -.135, .968)], (.0062, .0055, .0032), "brass", 10, 3)
            F.turned(-w/2+.07, -.09, .824, [(0, .001), (.026, 0), (.0300, .004), (.0325, .080), (.0330, .0855), (.0315, .0865), (.0300, .080), (.0275, .010), (0, .009)], "pot", 32)
        F.home(); s.f2(X, Y, rot, w, .45)
    def towel(s, X, Y, rot, m="linen", z=1.28):
        """A folded bath towel over a rail, thick, with a woven band near the hem."""
        F = s.furn.at(X, Y, rot); F.limb([(-.255, -.062, z), (.255, -.062, z)], .0075, "chrome", 16); [(F.limb([(x, -.002, z), (x, -.062, z)], .0065, "chrome", 12), F.limb([(x, -.0005, z), (x, -.007, z)], .017, "chrome", 24)) for x in (-.235, .235)]; n = 16 if LOD_() else 3
        prof = [(-.0745, -.515), (-.0800, -.520), (-.0835, -.512), (-.0838, -.455), (-.0825, -.450), (-.0825, -.425), (-.0838, -.420), (-.0830, -.28), (-.0815, -.12), (-.0790, -.02), (-.0740, .010), (-.0620, .0185), (-.0500, .010), (-.0450, -.02), (-.0425, -.12), (-.0410, -.36), (-.0440, -.372)]
        G = [[(-.19 + .38*i/n, y + (.0045*math.sin(i*.95 + zz*5) + .002*math.sin(i*2.3))*min(1, abs(min(0, zz))*5), z + zz) for i in range(n+1)] for y, zz in prof]; F.skin(G, m, False, False); F.home()
    def tiles(s, *walls):
        for w in walls: s.int.box(*w, .012, 2.1, "bathtile", t="cap")
    def shower(s, X, Y, rot, w=.9, screen=0):
        F = s.furn.at(X, Y, rot); F.limb([(0, -.047, 1.0), (0, -.047, 1.5), (0, -.047, 2.08), (0, -.060, 2.155), (0, -.110, 2.185), (0, -.24, 2.185), (0, -.36, 2.185)], .0098, "brass", 16, 6); F.limb([(0, -.36, 2.186), (0, -.36, 2.150)], .010, "brass", 16); F.turned(0, -.36, 2.134, [(0, .0), (.110, 0, 1), (.1135, .004), (.1125, .010, 1), (.030, .015), (.016, .024), (0, .024)], "brass", 64)
        F.limb([(-.135, -.047, .995), (.135, -.047, .995)], .0215, "brass", 28)
        for x, sg in ((-.137, -1), (.137, 1)): F.limb([(x, -.047, .995), (x + sg*.034, -.047, .995)], .0238, "brass", 28); F.limb([(x - sg*.03, -.002, .995), (x - sg*.03, -.047, .995)], .013, "brass", 20)
        F.limb([(0, -.002, 1.86), (0, -.047, 1.86)], .008, "brass", 14)
        if LOD_():
            F.limb([(.045, -.050, .975), (.050, -.075, .86), (.085, -.105, .74), (.140, -.095, .76), (.162, -.070, .95), (.150, -.062, 1.18), (.140, -.062, 1.40)], .0062, "steel", 10, 7); F.limb([(.140, -.060, 1.385), (.140, -.066, 1.46), (.140, -.080, 1.55)], (.0095, .0115, .0125), "brass", 16, 4); F.tilt(.140, -.082, 1.565, -62); F.turned(.140, -.082, 1.555, [(0, 0), (.020, .002), (.046, .012), (.049, .019, 1), (.045, .023), (0, .024)], "brass", 40); F.untilt(); F.limb([(.02, -.050, 1.42), (.135, -.055, 1.42)], .0075, "brass", 12)
            F.slab(-.43, -.115, -.18, -.006, 1.098, 1.108, "black", .008, 0, .002)
            for x, m in ((-.375, "pot"), (-.305, "ceramic"), (-.240, "sage")): F.turned(x, -.060, 1.108, [(0, .001), (.0235, 0), (.0265, .004), (.0265, .118), (.0240, .132), (.0125, .142, .8), (.0122, .148)], m, 32); F.turned(x, -.060, 1.256, [(.0138, .0), (.0138, .020, 1), (0, .021)], "black", 24)
        if screen:                                  # one sheet of glass in a slim black channel, tied back to the wall
            x = screen * w/2; G = s.glass; T0 = G.T; G.T = F.T.copy(); G.face([(x, -.01, .02), (x, -.72, .02), (x, -.72, 2.0), (x, -.01, 2.0)], "railglass"); G.T = T0; F.e(x-.008, -.735, .012, x+.008, -.718, 2.0, "black", .002); F.e(x-.008, -.72, .012, x+.008, 0, .024, "black", .002); F.e(x-.010, -.016, .012, x+.010, 0, 2.0, "black", .002); F.limb([(x, -.700, 2.0), (0, -.012, 2.0)], .0055, "black", 12)
        F.home()
    # ---- decor and services
    def art(s, X, Y, rot, w=.8, h=1.0, z=1.2, m="art"):
        """Framed print: walnut moulding with a stepped face, a bevelled mount, the print set back."""
        F = s.furn.at(X, Y, rot); g = .020
        for a, b, c, d in ((-w/2, z, w/2, z+g), (-w/2, z+h-g, w/2, z+h), (-w/2, z+g, -w/2+g, z+h-g), (w/2-g, z+g, w/2, z+h-g)): F.e(a, -.034, b, c, 0, d, "walnut", .002)
        q = g + .005; F.b(-w/2+g, -.024, z+g, w/2-g, -.020, z+q, "brass", "nb"); F.b(-w/2+g, -.024, z+h-q, w/2-g, -.020, z+h-g, "brass", "nt"); F.b(-w/2+g, -.024, z+q, -w/2+q, -.020, z+h-q, "brass", "nw"); F.b(w/2-q, -.024, z+q, w/2-g, -.020, z+h-q, "brass", "ne")
        a, b = w/2-.10, .10; k = .004; o = [(-w/2+g, z+g), (w/2-g, z+g), (w/2-g, z+h-g), (-w/2+g, z+h-g)]; i = [(-a, z+b), (a, z+b), (a, z+h-b), (-a, z+h-b)]; j = [(-a+k, z+b+k), (a-k, z+b+k), (a-k, z+h-b-k), (-a+k, z+h-b-k)]
        for n in range(4): m2 = (n+1) % 4; F.face([(o[n][0], -.0185, o[n][1]), (o[m2][0], -.0185, o[m2][1]), (i[m2][0], -.0185, i[m2][1]), (i[n][0], -.0185, i[n][1])], "paper"); F.face([(i[n][0], -.0185, i[n][1]), (i[m2][0], -.0185, i[m2][1]), (j[m2][0], -.0155, j[m2][1]), (j[n][0], -.0155, j[n][1])], "ceramic")
        F.face([(x, -.0155, zz) for x, zz in j], m, [(0, 0), (1, 0), (1, 1), (0, 1)] if h >= w else [(0, .1), (1, .1), (1, .9), (0, .9)]); F.home()
    def ac(s, X, Y, rot, z=2.32):
        """Split AC: one curved shell, an air flap just open, a fine seam and a small display."""
        F = s.furn.at(X, Y, rot); T0 = F.T.copy(); F.T = F.T @ Matrix.Translation((0, 0, z)); L = .445; k = 4 if LOD_() else 1
        front = kit.spline([Vector((a, b, 0)) for a, b in ((-.150, .004), (-.182, .020), (-.202, .052), (-.2125, .110), (-.2130, .180), (-.2020, .240), (-.176, .276), (-.130, .290))], [0]*8, k)[0]; prof = [(p.x, p.y) for p in front] + [(-.012, .290), (0, .284), (0, .010), (-.012, .004)]; F.extrude(prof, -L, L, "plate", .014)
        F.b(-L+.05, -.150, .0025, L-.05, -.062, .0052, "black", "t"); fl = [(-.189, .0165), (-.176, .0035), (-.150, -.0085), (-.115, -.0175), (-.080, -.0215)]; fl = [(p.x, p.y) for p in kit.spline([Vector((a, b, 0)) for a, b in fl], [0]*5, k)[0]]; F.extrude([(a - .001, b - .0045) for a, b in fl[::-1]] + [(a + .001, b + .0010) for a, b in fl], -L+.045, L-.045, "plate", .004)
        F.limb([(-L+.004, -.2095, .078), (L-.004, -.2095, .078)], .0011, "black", 6); [F.limb([(L-.105+.011*i, -.2085, .062), (L-.099+.011*i, -.2085, .062)], .0014, "lit", 6) for i in range(2)]; F.b(-L+.05, -.122, .2885, L-.05, -.03, .2912, "black", "b")
        if LOD_(): [F.b(-L+.05, -.120+.018*i, .2910, L-.05, -.112+.018*i, .2935, "plate", "b") for i in range(5)]
        F.T = T0; F.home()
    def plant(s, X, Y, h=1.4, r=.32, seed=1):
        F = s.furn.at(X, Y); k = min(1., .62 + h * .25); F.turned(0, 0, 0, [(0, .002), (.115*k, 0), (.128*k, .004), (.142*k, .04*k), (.188*k, .29*k), (.196*k, .345*k), (.1975*k, .362*k), (.193*k, .367*k), (.186*k, .362*k), (.176*k, .33*k), (.172*k, .31*k)], "pot", 56); F.cyl(0, 0, .3*k, .332*k, .175*k, "soil", n=24); rr = random.Random(seed); z0 = .33*k; kind = seed % 3; Lf = s.leaf; mm = ("leaf", "leaf2"); cx, cy = X, -Y; F.home()
        if not LOD_(): Lf.cards(cx, cy, h*.68, r*.8, r*.8, h*.22, 12, .62, "foliage", seed); return
        if kind == 0:                               # fiddle-leaf fig: bent trunk, broad leaves spiralling up it
            P = [Vector((cx, cy, z0)), Vector((cx + rr.uniform(-.03, .03), cy + rr.uniform(-.03, .03), h*.5)), Vector((cx + rr.uniform(-.06, .06), cy + rr.uniform(-.06, .06), h*.86))]; Lf.tube(P, .012, "bark", 7); n = 26
            for i in range(n): t = .28 + .72*i/n; q = P[0].lerp(P[1], t*2) if t < .5 else P[1].lerp(P[2], t*2-1); a = i*2.39996 + rr.uniform(-.3, .3); up = .25 + 1.1*t*t; Lf.blade(q, (math.cos(a), math.sin(a), up), r*rr.uniform(.72, .98), r*rr.uniform(.46, .60), mm[rr.random() < .35], .75, .22, 5)
        elif kind == 1:                             # kentia palm: arching stems with narrow leaflets
            for i in range(8):
                a = i*2.39996 + rr.uniform(-.2, .2); q = Vector((cx + math.cos(a)*.03, cy + math.sin(a)*.03, z0)); d = Vector((math.cos(a)*.30, math.sin(a)*.30, 1)).normalized(); P = [q.copy()]; L = h*rr.uniform(.70, .95)
                for j in range(9): d = (d + Vector((math.cos(a)*.07, math.sin(a)*.07, -.045*j*.55))).normalized(); q = q + d*L/9; P.append(q.copy())
                Lf.tube(P, .0045, "leaf2", 4); sd = Vector((-math.sin(a), math.cos(a), 0))
                for j in range(4, 10):
                    for sg in (-1, 1):
                        for o in (0, .5): t = min(9, j+o); e = P[int(t)].lerp(P[min(9, int(t)+1)], t-int(t)); Lf.blade(e, sd*sg + (P[min(9, j)]-P[j-1]).normalized()*.75, .30*r/.32*(1-.4*(j-4)/6), .028, mm[(i+j) % 2], .55, .35, 3)
        else:                                       # rubber plant: several upright stems, thick oval leaves
            for k_ in range(3):
                a0 = k_*2.1 + rr.random(); P = [Vector((cx + math.cos(a0)*.04, cy + math.sin(a0)*.04, z0)), Vector((cx + math.cos(a0)*r*.35, cy + math.sin(a0)*r*.35, h*(.72 + .1*k_)))]; Lf.tube(P, .009, "bark", 6)
                for i in range(12): t = .22 + .78*i/12; a = i*2.39996 + k_; Lf.blade(P[0].lerp(P[1], t), (math.cos(a), math.sin(a), .35 + t), r*rr.uniform(.55, .75), r*rr.uniform(.27, .34), mm[rr.random() < .25], .45, .18, 4)
