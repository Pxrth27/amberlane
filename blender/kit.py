"""Modelling kit. Plan coordinates: X right, Y down the page (metres). World: x = X, y = -Y, z up."""
import bpy, bmesh, math, random, os
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
H = 3.1            # floor to floor
SL = .15           # slab
WT = H - SL        # wall top
DET = 1.           # detail of small shapes: shop goods use less
# name: (texture, tint, roughness, metallic, texture size in metres, normal strength)
MATS = {
 "terracotta": ("clay", "#8f7261", .86, 0, 1.6, .8), "beige": ("stucco", "#f1ebe0", .94, 0, 2.0, .9), "bronze": ("flamed", "#77706a", .82, 0, .9, .8), "frame": (None, "#2a2725", .42, .5, 1, 0), "groove": (None, "#3b2a22", .95, 0, 1, 0),
 "teakpanel": ("teakpanel", "#ffffff", .62, 0, 1.4, .9), "steel": (None, "#c3c1bc", .28, 1, 1, 0), "louver": (None, "#8b7f72", .5, .3, 1, 0), "sill": ("flamed", "#d8d2c8", .7, 0, .9, .4),
 "glass": (None, "#8fa6b2", .06, 0, 1, 0), "railglass": (None, "#a9c0c8", .05, 0, 1, 0), "glow": (None, "#ffcf94", .8, 0, 1, 0),
 "white": ("paint", "#efebe3", .88, 0, 1.0, .6), "accent": ("paint", "#b5a693", .88, 0, 1.0, .6), "cap": (None, "#e3dccf", .9, 0, 1, 0), "slab": ("concrete", "#e4dfd6", .9, 0, 1.8, .6), "lacq": ("paint", "#e2dbcf", .42, 0, .7, .08), "lacq2": ("paint", "#8b8c7d", .42, 0, .7, .08),
 "vitrified": ("vitrified", "#ffffff", .3, 0, 2.4, 1), "floorwood": ("floorwood", "#ffffff", .5, 0, 1.8, 1), "bathtile": ("bathtile", "#ffffff", .38, 0, 1.2, 1), "bathfloor": ("bathfloor", "#ffffff", .55, 0, 1.2, 1), "splash": ("splash", "#ffffff", .2, 0, 1.0, 1), "marble": ("marble", "#ffffff", .2, 0, 1.6, 0),
 "deck": ("deck", "#ffffff", .68, 0, 1.4, 1), "oak": ("oak", "#ffffff", .5, 0, 1.2, 1), "walnut": ("walnut", "#ffffff", .46, 0, 1.2, 1),
 "granite": ("granite", "#ffffff", .2, 0, .6, .5), "counter": ("marble", "#f4f1eb", .25, 0, 1.6, 0), "ceramic": (None, "#f8f7f3", .1, 0, 1, 0),
 "fabric": ("fabric", "#d9cfbf", .97, 0, .30, 1), "linen": ("linen", "#f6f2ea", .96, 0, .34, 1), "throw": ("fabric", "#a3654a", .97, 0, .26, 1), "sage": ("linen", "#8a917a", .97, 0, .34, 1), "headb": ("fabric", "#b6a893", .97, 0, .30, 1),
 "rug": ("rug", "#ffffff", 1, 0, .9, 1), "black": (None, "#1b1a19", .4, .2, 1, 0), "screen": (None, "#08090a", .08, 0, 1, 0), "brass": (None, "#d3b078", .27, 1, 1, 0), "plate": (None, "#f3f1ec", .35, 0, 1, 0), "mirror": (None, "#eef0f0", .03, 1, 1, 0),
 "lamp": ("linen", "#fff0d6", .85, 0, .34, .6), "art": ("art", "#ffffff", .9, 0, 1, 0), "art2": ("art2", "#ffffff", .9, 0, 1, 0), "curtain": ("linen", "#e6ddcd", .97, 0, .34, 1), "paper": (None, "#f1ece0", .95, 0, 1, 0), "fruit": (None, "#c8742c", .5, 0, 1, 0),
 "navy": (None, "#33485a", 0.5, 0, 1, 0), "mustard": (None, "#cf9c45", 0.5, 0, 1, 0), "blush": (None, "#d7a08e", 0.5, 0, 1, 0), "teal": (None, "#5c857d", 0.5, 0, 1, 0), "brick": (None, "#a9503c", 0.5, 0, 1, 0), "cream": (None, "#efe5d2", 0.5, 0, 1, 0), "crust": (None, "#c08a4e", 0.75, 0, 1, 0), "leather": (None, "#7a4b30", 0.42, 0, 1, 0),
 "chrome": (None, "#d8dadb", .09, 1, 1, 0), "leaf": (None, "#4d6b34", .55, 0, 1, 0), "leaf2": (None, "#6c8a48", .55, 0, 1, 0), "flower": (None, "#d98fb0", .7, 0, 1, 0), "foliage": ("sprig", "#ffffff", .8, 0, 1, 0), "bloom": ("sprig2", "#ffffff", .8, 0, 1, 0), "shade": (0, "#3f3a36", 1, 0, 1, 0), "soil": (None, "#4a3a2c", 1, 0, 1, 0), "bark": (None, "#6a5a4a", .95, 0, 1, 0),
 "pot": ("concrete", "#d6c8b4", .8, 0, .6, .8), "terrazzo": ("terrazzo", "#ffffff", .42, 0, 1.0, 0), "lawn": ("grass", "#ffffff", 1, 0, 1.6, 1.0),
 "asphalt": ("asphalt", "#ffffff", .95, 0, 1.6, .8), "pavers": ("pavers", "#ffffff", .9, 0, 1.6, .9), "kerb": ("concrete", "#d5d0c6", .9, 0, 1.8, .8), "paintline": (None, "#d9d5c8", .85, 0, 1, 0),
 "carwhite": (None, "#dcdcd9", .28, .1, 1, 0), "carsilver": (None, "#9a9c9d", .3, .5, 1, 0), "cardark": (None, "#33373c", .28, .4, 1, 0), "carglass": (None, "#14181b", .06, .1, 1, 0), "tyre": (None, "#1a1918", .9, 0, 1, 0),
 "tail": (None, "#7d1512", .3, 0, 1, 0), "tactile": (None, "#b08d3e", .85, 0, 1, 0),
 "city": (None, "#e9e7e1", .95, 0, 1, 0), "citydark": (None, "#d2cfc8", .95, 0, 1, 0), "cityroad": (None, "#d9d6cf", 1, 0, 1, 0), "cityground": (None, "#e6e4dd", 1, 0, 1, 0), "cityline": (None, "#f4f2ed", 1, 0, 1, 0),
 "lit": (None, "#ffdca8", .8, 0, 1, 0), "water": (None, "#8fb3bd", .08, 0, 1, 0), "yellow": (None, "#c99a3a", .7, 0, 1, 0),
}
LOD = 1            # 1: walk-through detail. 0: seen from the street or above (fewer facets, no eased furniture edges)
WOOD = {"teakpanel", "oak", "walnut", "deck", "floorwood"}
def lin(h):
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)) + (1,)
def material(n):
    m = bpy.data.materials.get(n)
    if m: return m
    t, c, r, me, sz, ns = MATS[n]; m = bpy.data.materials.new(n); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = lin(c); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
    m.diffuse_color = lin(c); return m

class Mod:
    """Accumulates geometry; build() makes one object. quads=True keeps it bakeable to a packed lightmap."""
    def __init__(s, name): s.name = name; s.v = []; s.f = []; s.m = []; s.uv = []; s.T = Matrix.Identity(4); s.col = {}; s.sh = []; s.inv = []; s.redo = []; s.ch = {}; s.sm = set(); s.gs = set(); s.nch = 0      # gs: guests, slim faces that take their light from the surface they sit on; ch: a face's place on its own flat pattern (metres); sm: faces that shade as one smooth skin; inv: faces to turn round once built; redo: faces PATCH lights again
    def at(s, X, Y, rot=0, z=0): s.T = Matrix.Translation((X, -Y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z"); return s
    def home(s): s.T = Matrix.Identity(4); return s
    def face(s, pts, mat, uv=None):
        i = len(s.v); s.v += [s.T @ Vector(p) for p in pts]; s.f.append(tuple(range(i, i + len(pts)))); s.m.append(mat); s.sh.append(None)
        if uv is None:
            a, b, c = Vector(pts[0]), Vector(pts[1]), Vector(pts[2]); n = (b - a).cross(c - a); n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)); k = 1 / MATS[mat][4]
            ax = max(range(3), key=lambda q: abs(n[q])); P = [Vector(p) for p in pts]
            uv = [(p.x, p.y) if ax == 2 else (p.y, p.z) if ax == 0 else (p.x, p.z) for p in P]
            if mat in WOOD and mat not in ("floorwood",):
                w = max(u[0] for u in uv) - min(u[0] for u in uv); h = max(u[1] for u in uv) - min(u[1] for u in uv)
                if h > w: uv = [(u[1], u[0]) for u in uv]
            o = (s.T.translation.x * .37 + s.T.translation.y * .61, s.T.translation.x * .53 + s.T.translation.y * .29) if mat in ("oak", "walnut") else (0, 0)      # every piece cut from another part of the board
            uv = [(u[0] * k + o[0], u[1] * k + o[1]) for u in uv]
        s.uv.append(uv)
    def b(s, x0, y0, z0, x1, y1, z1, mat, skip="", /, **fm):
        """Axis box in local coords. fm: t,b,n,s,e,w = per-face material. skip: faces to leave out."""
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        F = {"t": [(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)], "b": [(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)],
             "s": [(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)], "n": [(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],
             "e": [(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)], "w": [(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)]}
        for k, p in F.items():
            if k not in skip: s.face(p, fm.get(k, mat))
    def c(s, x0, y0, z0, x1, y1, z1, mat, ax="a", e=.012, skip="", /, **fm):
        """Box with eased edges, local coords. ax: which edges, those running along z, x or y, or a = all. The narrow strips borrow the light-map edge of a big face, so they cost no light-map space."""
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1)); e = min(e, (x1 - x0) * .4, (y1 - y0) * .4, (z1 - z0) * .4); lo, hi = (x0, y0, z0), (x1, y1, z1); al = "xyz" if ax == "a" else ax
        def pt(sx, sy, sz, f):        # corner on face f (axis index): pulled in along every other axis whose edge is eased
            q = [hi[k] if g > 0 else lo[k] for k, g in enumerate((sx, sy, sz))]; sg = (sx, sy, sz)
            for k in range(3):
                if k == f: continue
                other = "xyz"[3 - k - f]            # edge between face f and face k runs along the third axis
                if other in al: q[k] -= sg[k] * e
            return tuple(q)
        N = {"t": (2, 1), "b": (2, -1), "e": (0, 1), "w": (0, -1), "n": (1, 1), "s": (1, -1)}; C = {"t": [(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)], "b": [(-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)], "s": [(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)], "n": [(1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)], "e": [(1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)], "w": [(-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1)]}
        idx = {}
        for k, cs in C.items():
            if k not in skip: idx[k] = len(s.f); s.face([pt(*q, N[k][0]) for q in cs], fm.get(k, mat))
        for k, cs in C.items():
            for a in range(4):
                p, q = cs[a], cs[(a + 1) % 4]; d = [n for n in range(3) if p[n] == q[n] and n != N[k][0]]
                if len(d) != 1: continue
                o = d[0]; run = "xyz"[3 - o - N[k][0]]; k2 = {(2, 1): "t", (2, -1): "b", (0, 1): "e", (0, -1): "w", (1, 1): "n", (1, -1): "s"}[(o, p[o])]
                if run not in al or "tbensw".index(k) > "tbensw".index(k2) or k in skip and k2 in skip or k in skip or k2 in skip: continue
                P = [pt(*q, N[k][0]), pt(*p, N[k][0]), pt(*p, o), pt(*q, o)]; s.face(P, fm.get(k, mat)); me = len(s.f) - 1; b = (a + 1) % 4; s.sh[me] = (idx[k] - me, (b, a, a, b))
        if len(al) == 3:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        ks = ("t" if sz > 0 else "b", "e" if sx > 0 else "w", "n" if sy > 0 else "s")
                        if any(k in skip for k in ks): continue
                        P = [pt(sx, sy, sz, 2), pt(sx, sy, sz, 0), pt(sx, sy, sz, 1)]
                        if sx * sy * sz < 0: P = [P[0], P[2], P[1]]
                        s.face(P, fm.get(ks[0], mat)); me = len(s.f) - 1; a = C[ks[0]].index((sx, sy, sz)); s.sh[me] = (idx[ks[0]] - me, (a, a, a))
    def cbox(s, X0, Y0, X1, Y1, z0, z1, mat, ax="a", e=.012, skip="", /, **fm): s.c(X0, -Y1, z0, X1, -Y0, z1, mat, ax, e, skip, **fm)
    def abox(s, X0, Y0, X1, Y1, z0, z1, mat, skip="", /, **fm):
        """Facade piece: plain box, or with eased long edges where it stands free of the wall."""
        dx, dy, dz = abs(X1 - X0), abs(Y1 - Y0), abs(z1 - z0)
        if mat in ("terracotta", "bronze", "beige", "teakpanel", "kerb") and min(dx, dy, dz) > .055 and not (mat == "beige" and min(dx, dy) < .16): s.cbox(X0, Y0, X1, Y1, z0, z1, mat, "z" if dz > 1.4 and dz > max(dx, dy) * .5 else "x" if dx > dy else "y", .016, skip, **fm)
        else: s.box(X0, Y0, X1, Y1, z0, z1, mat, skip, **fm)
    def e(s, x0, y0, z0, x1, y1, z1, mat, e=.003, skip="", /, **fm): (s.c(x0, y0, z0, x1, y1, z1, mat, "a", e, skip, **fm) if LOD else s.b(x0, y0, z0, x1, y1, z1, mat, skip, **fm))
    def tilt(s, x, y, z, deg, axis="X"):
        """Turn everything that follows about a local point; undo with untilt()."""
        s.keep = s.T.copy(); s.T = s.T @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation((-x, -y, -z)); return s
    def untilt(s): s.T = s.keep
    def skin(s, G, mat, flip=False, turn=None, scale=1.):
        """Skin a grid of points as one smooth surface. Cloth and grain run along the surface, and the whole piece keeps one patch of the light map.
        turn: True puts the grain along i, False along j, None along the longer way."""
        G = [[Vector(p) for p in g] for g in G]; a, b = len(G), len(G[0]); U = [0.]; V = [0.]
        for j in range(1, b): U.append(U[-1] + max(1e-4, sum((G[i][j] - G[i][j-1]).length for i in range(a)) / a))
        for i in range(1, a): V.append(V[-1] + max(1e-4, sum((G[i][j] - G[i-1][j]).length for j in range(b)) / b))
        t = s.T.translation; k = scale / MATS[mat][4]; along = (V[-1] > U[-1]) if turn is None else turn; o = (t.x * .37 + t.y * .61 + s.nch * .137, t.x * .53 + t.y * .29 + s.nch * .211); s.nch += 1
        for i in range(a - 1):
            for j in range(b - 1):
                q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]; q = q[::-1] if flip else q; q = [c for n, c in enumerate(q) if (G[c[0]][c[1]] - G[q[n-1][0]][q[n-1][1]]).length > 1e-6]
                if len(q) < 3: continue
                uv = [(V[c[0]] * k + o[0], U[c[1]] * k + o[1]) if along else (U[c[1]] * k + o[0], V[c[0]] * k + o[1]) for c in q]; s.face([G[c[0]][c[1]] for c in q], mat, uv); n = len(s.f) - 1; s.sm.add(n); s.ch[n] = (s.nch, [(U[c[1]] * (-1 if flip else 1), V[c[0]]) for c in q])
    def soft(s, x0, y0, z0, x1, y1, z1, mat, rad=.04, crown=(0, 0, 0), seg=3, n=3, cord=None, cr=.0050, seed=0, skip="", low=0.):
        """A tailored, padded box: true round edges, each side slightly crowned, a sewn cord round the top. crown: fullness across x, y and z faces. low: how much the bottom edge rounds less."""
        c = Vector(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); d = Vector((abs(x1-x0)/2, abs(y1-y0)/2, abs(z1-z0)/2)); R = min(rad, min(d) * .98); seg, n = (seg if R > .012 else min(seg, 2) if R > .006 else 1, n) if LOD else (1, 1); seg, n = (seg, n) if DET == 1 else (1, 2); rr = random.Random(seed or int(abs(c.x*37 + c.y*91 + c.z*13)*100) + 1); f = [rr.uniform(0, 6) for _ in range(6)]
        def line(h, m):
            i = h - R; a = [i + R * math.tan(math.pi/4 * k/seg) for k in range(seg, 0, -1)]; m = max(1, m if i > .06 else 1); return [-x for x in a] + [-i + 2*i*k/m for k in range(m + 1)] + a[::-1]
        def P(q, ax):
            i = Vector([max(-(d[k]-R), min(d[k]-R, q[k])) for k in range(3)]); v = q - i; v = v.normalized() if v.length > 1e-9 else Vector([(1 if q[k] > 0 else -1) if k == ax else 0 for k in range(3)]); p = i + v * R; a, b = [k for k in range(3) if k != ax]; u, w = min(1, abs(p[a])/(d[a] - R*.2929)), min(1, abs(p[b])/(d[b] - R*.2929))      # nothing moves on the edge itself, so neighbouring sides stay joined
           
            g = max(0, 1 - u**2.6) * max(0, 1 - w**2.6); wr = math.sin(p[a]*9 + f[0]) * math.sin(p[b]*11 + f[1]) * .10 + math.sin(p[a]*21 + p[b]*15 + f[2]) * .04; p[ax] += (1 if q[ax] > 0 else -1) * crown[ax] * g**.8 * (1 + wr); return c + p
        L = [line(d[k], max(n - 1, round(d[k]*2/.26)) if any(crown) else 1) for k in range(3)]
        for ax in range(3):
            a, b = (ax+1) % 3, (ax+2) % 3
            for sg in (-1, 1):
                if "xyz"[ax] + ("-" if sg < 0 else "+") in skip: continue
                G = []
                for u in L[a]:
                    g = []
                    for w in L[b]: q = Vector((0, 0, 0)); q[ax] = sg * d[ax]; q[a] = u; q[b] = w; g.append(P(q, ax))
                    G.append(g)
                s.skin(G, mat, sg > 0, None if mat in WOOD else (a == 2 if ax != 2 else False))
        if cord and LOD:                    # cord: material, or (material, axis, sides)
            cm, cx, cs = cord if isinstance(cord, tuple) else (cord, 2, "+"); a, b = (cx+1) % 3, (cx+2) % 3
            for sg in [1 if q == "+" else -1 for q in cs]:
                A, B = L[a], L[b]; loop = [(u, -d[b]) for u in A[:-1]] + [(d[a], w) for w in B[:-1]] + [(u, d[b]) for u in A[:0:-1]] + [(-d[a], w) for w in B[:0:-1]]; Q = []
                for u, w in loop: q = Vector((0, 0, 0)); q[cx] = sg*d[cx]; q[a] = u; q[b] = w; p = P(q, cx); o = p - c; o[cx] = 0; e = Vector((0, 0, 0)); e[cx] = sg; Q.append(p + (o.normalized() + e) * cr * .55)
                n0 = len(s.f); s.limb(Q, cr, cm, 5, close=True, smooth=False); s.gs |= set(range(n0, len(s.f)))
    def limb(s, P, rad, mat, n=12, sub=4, close=False, smooth=True, caps=True, flat=1.):
        """A rod along a path, smooth and with its own thickness at each point: chair legs, rails, taps, handles. flat: squash across."""
        P = [Vector(p) for p in P]; r = list(rad) if hasattr(rad, "__len__") else [rad] * len(P); n = (n if close else min(n, max(6, round(5.5 + max(r) * (460 if flat <= 1 else 700))))) if LOD else 5; n = max(5, round(n*DET)) if DET < 1 else n; sub = (sub if DET == 1 else 1) if LOD else 1
        if smooth and len(P) > 2 and sub > 1: P, r = spline(P, r, sub)
        if len(P) > 4: k = thin(P, max(.0003, max(r)*.028), [q*max(1, flat*.6) for q in r]); P, r = [P[i] for i in k], [r[i] for i in k]
        m = len(P); T = []
        for i in range(m): a = P[(i-1) % m] if close or i else P[0]; b = P[(i+1) % m] if close or i < m-1 else P[-1]; T.append((b - a).normalized())
        up = T[0].orthogonal().normalized() if abs(T[0].z) > .9 else Vector((0, 0, 1)); G = []
        for i in range(m): up = (up - T[i] * up.dot(T[i])).normalized(); v = T[i].cross(up); G.append([P[i] + (up * math.cos(2*math.pi*k/n) * flat + v * math.sin(2*math.pi*k/n)) * r[i] for k in range(n + 1)])
        if close: G.append([p.copy() for p in G[0]])
        elif caps:
            q = lambda i, e, k: [P[i] + (p - P[i]) * k + T[i] * e for p in G[i]]; a, b = min(.0025, r[0]*.4), min(.0025, r[-1]*.4); tiny = max(r) < .0085; A, B = ([q(0, -a, .0), q(0, -a, .74)], [q(m-1, b, .74), q(m-1, b, .0)]) if tiny else ([q(0, -a, .0), q(0, -a, .72), q(0, -a*.7, .93)], [q(m-1, b*.7, .93), q(m-1, b, .72), q(m-1, b, .0)]); G = A + G + B
        s.skin(G, mat, False, True)
    def turned(s, x, y, z, prof, mat, n=36, sy=1., sub=4, scale=1.):
        """A turned piece. prof: (radius, height) from bottom outside round to the end; a third value marks a crisp edge, eased by that many millimetres."""
        n = min(n, max(10, round(17 + max(q[0] for q in prof) * 145))) if LOD else 10; n = max(8, round(n*DET)) if DET < 1 else n; sub = sub if LOD else 1; Q = []; run = [prof[0][:2]]; runs = []
        for q in prof[1:]:
            run.append(q[:2])
            if len(q) > 2 and q[2]: runs.append((run, q[2] / 1000)); run = [q[:2]]
        runs = runs + [(run, 0)] if len(run) > 1 else runs[:-1] + [(runs[-1][0], 0)]; K = []; big = max(q[0] for q in prof)
        for k, (g, e) in enumerate(runs):
            pts = [Vector((a, b, 0)) for a, b in g]; pts = spline(pts, [0]*len(pts), sub)[0] if len(pts) > 2 and sub > 1 else pts; pts = [pts[i] for i in thin(pts, max(.00025, big*.0018) if DET == 1 else max(.0015, big*.03))]; K.append((pts, e))
        for k, (pts, e) in enumerate(K):
            if k: e0 = min(K[k-1][1], (pts[1]-pts[0]).length*.4); pts = [pts[0] + (pts[1]-pts[0]).normalized()*e0] + pts[1:]
            if e: e1 = min(e, (pts[-1]-pts[-2]).length*.4); c = pts[-1].copy(); pts = pts[:-1] + [c + (pts[-2]-c).normalized()*e1]; nx = K[k+1][0]; d2 = (nx[1]-nx[0]).normalized()*min(e, (nx[1]-nx[0]).length*.4); pts.append(c + ((pts[-1]-c) + d2)*.29)
            Q += pts
        G = [[(x + q.x*math.cos(2*math.pi*i/n), y + q.x*math.sin(2*math.pi*i/n)*sy, z + q.y) for i in range(n + 1)] for q in Q]; s.skin(G, mat, False, False if mat in WOOD else None, scale)
    def extrude(s, prof, x0, x1, mat, ease=.006, sub=1, caps=True):
        """A closed outline in y, z pushed along x, with softened ends: AC covers, mouldings, worktops. Outline runs clockwise seen from +x."""
        q = [Vector((0, a, b)) for a, b in prof]; c = sum(q, Vector())/len(q); S = [(x0, ease), (x0 + ease*.3, ease*.3), (x0 + ease, 0), (x1 - ease, 0), (x1 - ease*.3, ease*.3), (x1, ease)] if LOD and ease else [(x0, 0), (x1, 0)]; ins = lambda p, e: p + (c - p).normalized()*e
        G = [[ins(p, e) + Vector((x, 0, 0)) for p in q + q[:1]] for x, e in S]; s.skin(G, mat, True, True)
        if caps: s.face(G[0][:-1], mat); s.sm.add(len(s.f)-1); s.face(G[-1][:-1][::-1], mat); s.sm.add(len(s.f)-1)
    def slab(s, x0, y0, x1, y1, z0, z1, mat, corner=.02, under=.0, edge=.003, top=None):
        """A table top or panel lying flat: rounded corners, eased edge, underside cut back by `under` so it looks light."""
        k = (5 if corner > .012 else 3 if corner > .005 else 1) if LOD else 1; t = z1 - z0; e = min(edge, t*.3)
        def ring(i, z):
            R = max(.001, corner - i); P = []
            for cx, cy, a0 in ((x1-i-R, y1-i-R, 0), (x0+i+R, y1-i-R, 90), (x0+i+R, y0+i+R, 180), (x1-i-R, y0+i+R, 270)): P += [(cx + R*math.cos(math.radians(a0 + 90*q/k)), cy + R*math.sin(math.radians(a0 + 90*q/k)), z) for q in range(k+1)]
            return P + P[:1]
        lv = [(under + e*.8, z0), (under*.97, z0 + e*.6)] + ([(0., z1 - max(e*2.2, t*.35))] if under else []) + [(0., z1 - e), (e*.3, z1 - e*.3), (e, z1)]; G = [ring(i, z) for i, z in lv]; s.skin(G, mat, False, False); s.face(G[-1][:-1], top or mat); s.sm.add(len(s.f)-1); s.face(G[0][:-1][::-1], mat); s.sm.add(len(s.f)-1)
    def bar(s, a, b, off, mat="brass", r=.006, n=10, inset=.06):
        """A pull handle: bar from a to b held off the door on two posts. off: vector from door to bar."""
        a, b, off = Vector(a), Vector(b), Vector(off); d = (b - a).normalized(); s.limb([a + off, b + off], r, mat, n)
        for p in (a + d*inset, b - d*inset): s.limb([p, p + off], r*.72, mat, 6); s.limb([p, p + off.normalized()*.003], r*1.35, mat, 8)
    def quads(s, G, mat, uv=None, close=False):
        """Skin a grid of points G[i][j]."""
        for i in range(len(G) - 1):
            for j in range(len(G[0]) - (0 if close else 1)):
                k = (j + 1) % len(G[0]); P = [G[i][j], G[i][k], G[i + 1][k], G[i + 1][j]]; s.face(P, mat, uv and [uv[i][j], uv[i][j + 1], uv[i + 1][j + 1], uv[i + 1][j]])
    def puff(s, x0, y0, z0, x1, y1, z1, mat, p=7., n=None, crown=.0, seed=0, pipe=None):
        """A filled cushion: a box softened towards an egg (p: higher is boxier), slightly crowned."""
        n = n or (7 if LOD else 3); c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); d = Vector((abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2)); r = random.Random(seed or int(abs(c.x * 37 + c.y * 91 + c.z * 13) * 100) + 1); w = [(r.uniform(2, 4), r.uniform(0, 6), r.uniform(2, 4), r.uniform(0, 6)) for _ in range(2)]
        def P(a, b, g):
            q = Vector((a, b, g)); q /= (abs(a) ** p + abs(b) ** p + abs(g) ** p) ** (1 / p); k = (1 - min(1, abs(q.x)) ** 2) * (1 - min(1, abs(q.y)) ** 2); q.z *= 1 + crown / max(d.z, .01) * k; u = sum(math.sin(q.x * f1 + o1) * math.sin(q.y * f2 + o2) for f1, o1, f2, o2 in w) * .004; return c + Vector((q.x * d.x, q.y * d.y, q.z * d.z + u * (1 if g > .3 else 0)))
        t = [math.sin((-1 + 2 * i / n) * math.pi / 2) * .5 + (-1 + 2 * i / n) * .5 for i in range(n + 1)]
        for ax in range(3):
            for sg in (-1, 1):
                G = [[P(*[(sg if k == ax else (t[i] if k == (ax + 1) % 3 else t[j])) for k in range(3)]) for j in range(n + 1)] for i in range(n + 1)]; s.quads(G if sg < 0 else [r_[::-1] for r_ in G], mat)
        if pipe and LOD:                    # the sewn seam round the edge
            m = 40; L = [Vector((math.cos(2 * math.pi * k / m), math.sin(2 * math.pi * k / m), 0)) for k in range(m)]; L = [Vector((v.x, v.y, 0)) / (abs(v.x) ** p + abs(v.y) ** p) ** (1 / p) for v in L]; s.tube([c + Vector((v.x * d.x * 1.004, v.y * d.y * 1.004, d.z * .52)) for v in L], .005, pipe, 4, True)
    def pillow(s, x, y, z, w, h, t, mat, deg=0, turn=0, seed=1, cord=True):
        """A filled pillow standing on its edge at x, y, z, leaning back by deg: full in the middle, sides drawn in, creases running into the corners, a sewn edge."""
        n = (9 if DET == 1 else 5) if LOD else 5; r = random.Random(seed); T0 = s.T.copy(); s.T = s.T @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(-deg), 4, "X"); f = [r.uniform(0, 6) for _ in range(6)]; K = [math.sin(math.pi/2 * (-1 + 2*i/n)) * .55 + (-1 + 2*i/n) * .45 for i in range(n + 1)]
        def edge(u, v): m = 1 - .060*(1 - v*v)*abs(u)**3; q = 1 - .060*(1 - u*u)*abs(v)**3; return Vector((u*w/2*m, 0, h/2 + v*h/2*q))
        def P(u, v, sg):
            k = max(0, 1 - u*u) * max(0, 1 - v*v); th = t/2 * k**.46 * (1 - .10*v) * (1 + .07*math.sin(2.6*u + f[0])*math.sin(2.2*v + f[1])); cr = 0
            for a, b, o in ((1, 1, f[2]), (-1, 1, f[3]), (1, -1, f[4]), (-1, -1, f[5])): dx, dy = a - u, b - v; e = math.hypot(dx, dy); an = math.atan2(abs(dy), abs(dx)); cr += math.sin(an*9 + o) * math.exp(-e*2.1) * min(1, e*3) * min(1, k*14)
            p = edge(u, v); p.y = sg * max(0, th + cr*t*.030); return p
        for sg in (-1, 1): s.skin([[P(u, v, sg) for u in K] for v in K], mat, sg > 0, False)
        if cord and LOD: L = [(u, -1) for u in K[:-1]] + [(1, v) for v in K[:-1]] + [(u, 1) for u in K[:0:-1]] + [(-1, v) for v in K[:0:-1]]; n0 = len(s.f); s.limb([edge(u, v) for u, v in L], 0.0034, mat, 4, close=True, smooth=False); s.gs |= set(range(n0, len(s.f)))
        s.T = T0
    def tube(s, P, rad, mat, n=8, close=False, caps=False):
        P = [Vector(p) for p in P]; R = []; m = len(P); up = None
        for i in range(m):
            a = P[(i - 1) % m] if close or i else P[0]; b = P[(i + 1) % m] if close or i < m - 1 else P[-1]; d = (b - a).normalized(); up = (d.orthogonal() if up is None else up - d * up.dot(d)).normalized(); v = d.cross(up); R.append([P[i] + (up * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * rad for k in range(n)])
        s.quads(R + ([R[0]] if close else []), mat, None, True)
        if caps: s.face(R[-1], mat); s.face(R[0][::-1], mat)
    def cards(s, cx, cy, cz, rx, ry, rz, n, size, mat="foliage", seed=1, base=.1):
        """Foliage: sprigs drawn on cards, fanned around a centre."""
        r = random.Random(seed)
        for i in range(n):
            a = i * 2.39996 + r.uniform(-.3, .3); f = math.sqrt((i + .5) / n); h = r.uniform(-1, 1) * math.sqrt(1 - f * f * .8); o = Vector((cx + math.cos(a) * rx * f, cy + math.sin(a) * ry * f, cz + rz * h)); L = size * r.uniform(.75, 1.2); out = Vector((math.cos(a), math.sin(a), 0)); up = (Vector((0, 0, 1)) * r.uniform(.55, 1.1) + out * r.uniform(.15, .95) * f).normalized(); sd = up.cross(out).normalized(); sd.rotate(Matrix.Rotation(r.uniform(-.9, .9), 3, up)); b = o - up * L * .5
            s.face([b - sd * L * .5, b + sd * L * .5, b + sd * L * .5 + up * L, b - sd * L * .5 + up * L], mat, [(0, base * .5), (1, base * .5), (1, 1), (0, 1)])
    def blade(s, o, d, L, W, mat, droop=.5, fold=.25, n=4):
        """One real leaf: a folded, drooping blade starting at o along d."""
        o = Vector(o); d = Vector(d).normalized(); side = d.cross(Vector((0, 0, 1))); side = side.normalized() if side.length > .05 else d.orthogonal().normalized(); A, M, B = [], [], []; p = o.copy()
        for i in range(n + 1):
            t = i / n; w = W * math.sin(math.pi * min(1, .06 + .94 * t ** .85)) ** .8 * .5; u = side.cross(d).normalized(); M.append(p.copy()); A.append(p + side * w + u * w * fold); B.append(p - side * w + u * w * fold); d = (d + Vector((0, 0, -droop / n))).normalized(); p = p + d * L / n
        for i in range(n): s.face([M[i], A[i], A[i + 1], M[i + 1]], mat); s.face([B[i], M[i], M[i + 1], B[i + 1]], mat)
    def box(s, X0, Y0, X1, Y1, z0, z1, mat, skip="", /, **fm):
        """Same box in plan coordinates."""
        s.b(X0, -Y1, z0, X1, -Y0, z1, mat, skip, **fm)
    def bm(s, bm, mat):
        bm.verts.ensure_lookup_table()
        for f in bm.faces: s.face([v.co.copy() for v in f.verts], mat)
        bm.free()
    def r(s, x0, y0, z0, x1, y1, z1, mat, rad=.04, seg=2):
        """Rounded box, local coords."""
        seg = seg if LOD else 1; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); d = Vector((abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))); c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        for v in bm.verts: v.co = Vector((v.co.x * d.x, v.co.y * d.y, v.co.z * d.z)) + c
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(rad, min(d) * .49), segments=seg, profile=.5, affect="EDGES"); s.bm(bm, mat)
    def cyl(s, x, y, z0, z1, rad, mat, rad2=None, n=16, caps=True):
        r2 = rad if rad2 is None else rad2; P = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]; s.face([(x + a[0]*rad, y + a[1]*rad, z0), (x + b[0]*rad, y + b[1]*rad, z0), (x + b[0]*r2, y + b[1]*r2, z1), (x + a[0]*r2, y + a[1]*r2, z1)], mat)
        if caps:
            s.face([(x + p[0]*r2, y + p[1]*r2, z1) for p in P], mat); s.face([(x + p[0]*rad, y + p[1]*rad, z0) for p in reversed(P)], mat)
    def lathe(s, x, y, z, prof, mat, n=0, sy=1.):
        n = (n or 24) if LOD else 10
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            for i in range(n):
                a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n; q = [(x+r0*math.cos(a), y+r0*math.sin(a)*sy, z+h0), (x+r0*math.cos(b), y+r0*math.sin(b)*sy, z+h0), (x+r1*math.cos(b), y+r1*math.sin(b)*sy, z+h1), (x+r1*math.cos(a), y+r1*math.sin(a)*sy, z+h1)]
                if r0 < 1e-5: q = [q[0], q[2], q[3]]
                elif r1 < 1e-5: q = q[:3]
                s.face(q, mat)
    def leaves(s, cx, cy, cz, rx, ry, rz, n, size, mats=("leaf", "leaf2"), seed=0, up=.35):
        r = random.Random(seed or hash((round(cx, 2), round(cy, 2), n)))
        for _ in range(n):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * (r.random() ** .4); c = Vector((cx + d.x*rx, cy + d.y*ry, cz + d.z*rz))
            nrm = (d + Vector((r.uniform(-.6,.6), r.uniform(-.6,.6), up + r.uniform(-.2,.6)))).normalized(); t = nrm.orthogonal().normalized(); t.rotate(Matrix.Rotation(r.uniform(0, 6.28), 3, nrm)); u = nrm.cross(t)
            L, W = size * r.uniform(.7, 1.3), size * r.uniform(.3, .5); m = mats[0] if r.random() < .55 else mats[-1] if r.random() < .9 or len(mats) < 3 else mats[2]
            s.face([c - t*L*.5, c + u*W*.5, c + t*L*.5, c - u*W*.5], m)
    # ---- build ----
    def build(s, coll=None, smooth=False, uv1=0, packer=None, turn=True):
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.v, [], s.f); names = sorted(set(s.m)); ix = {n: i for i, n in enumerate(names)}
        for n in names: me.materials.append(material(n))
        me.polygons.foreach_set("material_index", [ix[m] for m in s.m]); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", [c for f in s.uv for p in f for c in p])
        if uv1: pack(me, uv1, s.sh, packer)
        if s.inv or s.redo: k = me.attributes.new("inv", "INT", "FACE"); iv, rd = set(s.inv), set(s.redo); k.data.foreach_set("value", [1 if i in iv else 2 if i in rd else 0 for i in range(len(s.f))])      # welding may renumber faces, a tag survives it
        if s.gs: k = me.attributes.new("guest", "INT", "FACE"); k.data.foreach_set("value", [int(i in s.gs) for i in range(len(s.f))])
        if s.sm: k = me.attributes.new("skin", "INT", "FACE"); k.data.foreach_set("value", [int(i in s.sm) for i in range(len(s.f))])
        if s.ch and smooth:
            cu = me.uv_layers.new(name="CH"); arr = [0.] * (2 * len(me.loops)); li = 0; ck = me.attributes.new("chart", "INT", "FACE"); ck.data.foreach_set("value", [s.ch[i][0] if i in s.ch else 0 for i in range(len(s.f))])
            for i, f in enumerate(s.f):
                q = s.ch.get(i)
                if q:
                    for n, (a, b) in enumerate(q[1]): arr[(li+n)*2] = a; arr[(li+n)*2+1] = b
                li += len(f)
            cu.data.foreach_set("uv", arr); me.uv_layers.active = me.uv_layers["UVMap"]
        o = bpy.data.objects.new(s.name, me); (coll or bpy.context.scene.collection).objects.link(o)
        if smooth or any(s.sh):
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4 if smooth else 2e-5); bm.to_mesh(me); bm.free()
            if turn and (s.inv or s.redo): turn_faces(me)
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(50))
            if s.sm: smooth_skins(me)
            w = o.modifiers.new("wn", "WEIGHTED_NORMAL"); w.keep_sharp = True; w.weight = 90
        me.update(); return o

def spline(P, r, sub):
    """Catmull-Rom through the points, radius carried along."""
    A, R = [], []; m = len(P)
    for i in range(m - 1):
        p0, p1, p2, p3 = P[i-1] if i else P[0]*2 - P[1], P[i], P[i+1], P[i+2] if i < m-2 else P[-1]*2 - P[-2]
        for k in range(sub): t = k/sub; A.append((p1*2 + (p2-p0)*t + (p0*2 - p1*5 + p2*4 - p3)*t*t + (p1*3 - p0 - p2*3 + p3)*t**3)*.5); R.append(r[i] + (r[i+1]-r[i])*t)
    return A + [P[-1]], R + [r[-1]]
def thin(P, tol, w=None):
    """Drop points a curve does not need (w: thickness at each point, kept true as well)."""
    keep = {0, len(P)-1}; st = [(0, len(P)-1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        d = P[b] - P[a]; L = d.length_squared; best, k = 0, None
        for i in range(a+1, b):
            t = max(0, min(1, (P[i]-P[a]).dot(d)/L)) if L > 1e-12 else 0; e = (P[i] - (P[a] + d*t)).length
            if w: e = max(e, abs(w[i] - (w[a] + (w[b]-w[a])*t))*1.5)
            if e > best: best, k = e, i
        if best > tol: keep.add(k); st += [(a, k), (k, b)]
    return sorted(keep)
def smooth_skins(me):
    """No hard edges inside a smooth skin."""
    import numpy as np
    k = me.attributes.get("skin"); v = np.zeros(len(me.polygons), np.int32); k.data.foreach_get("value", v); le = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("edge_index", le); lt = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); hard = np.bincount(le, np.repeat(1 - v, lt), len(me.edges)) > 0
    a = me.attributes.get("sharp_edge")
    if a: q = np.zeros(len(me.edges), bool); a.data.foreach_get("value", q); q &= hard; a.data.foreach_set("value", q)
    me.attributes.remove(me.attributes.get("skin"))
def turn_faces(me):
    """Turn the tagged faces round; returns their numbers."""
    k = me.attributes.get("inv"); tag = [d.value for d in k.data] if k else []; idx = [i for i, t in enumerate(tag) if t]; me.attributes.remove(k) if k else None; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for i in idx:
        if tag[i] == 1: bm.faces[i].normal_flip()
    bm.to_mesh(me); bm.free(); return idx
def pack(me, res, share=(), weight=None):
    """Shelf-pack every face into a second UV layer. weight(material name): more or fewer pixels per metre. Eased edges reuse the edge of their big face."""
    L = me.uv_layers.new(name="UV1"); Q = []; share = share or [None] * len(me.polygons); nm = [m.name.split("@")[0] for m in me.materials]
    for p in me.polygons:
        if share[p.index]: continue
        c = [me.vertices[i].co for i in p.vertices]; ex = max(((c[(k + 1) % len(c)] - c[k]) for k in range(len(c))), key=lambda v: v.length); n = p.normal; ex = ex.normalized() if ex.length > 1e-9 else n.orthogonal(); ey = n.cross(ex); g = weight(nm[p.material_index]) if weight else 1.; P = [((v - c[0]).dot(ex) * g, (v - c[0]).dot(ey) * g) for v in c]
        a, b = min(q[0] for q in P), min(q[1] for q in P); P = [(q[0] - a, q[1] - b) for q in P]; w, h = max(q[0] for q in P), max(q[1] for q in P)
        if h > w: P = [(q[1], q[0]) for q in P]; w, h = h, w
        Q.append((h, w, p.index, P))
    Q.sort(key=lambda q: (-q[0], -q[1])); pad = (2. if weight else 2.5) / res
    def attempt(k, write=False):
        x = y = pad; sh = 0
        for h, w, i, P in Q:
            W, HH = w * k + pad * 2, h * k + pad * 2
            if W > 1: return False
            if x + W > 1: x = pad; y += sh; sh = 0
            if y + HH > 1: return False
            if write:
                for li, q in zip(me.polygons[i].loop_indices, P): L.data[li].uv = (x + q[0] * k, y + q[1] * k)
            x += W; sh = max(sh, HH)
        return True
    lo, hi = 0, 1.
    for _ in range(22):
        m = (lo + hi) / 2
        if attempt(m): lo = m
        else: hi = m
    attempt(lo, True)
    for p in me.polygons:
        q = share[p.index]
        if q:
            src = me.polygons[p.index + q[0]].loop_indices
            for li, k in zip(p.loop_indices, q[1]): L.data[li].uv = L.data[src[k]].uv
    return lo * res
