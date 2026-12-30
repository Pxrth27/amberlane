"""blender -b --factory-startup -P walk.py -- <outdir> <U3|U2|PH|S1..S115> [shell px] [furniture px] [samples]
Complete interior of one home type for the walk-through: ceilings, lights, trims, stairs. Bakes sky light and lamp light, writes GLB, light maps and a walkable grid."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *
import numpy as np, base64
a = sys.argv[sys.argv.index("--") + 1:]; OUT, name = a[0], a[1]; RS, RF, SPP = (int(a[2]), int(a[3]), int(a[4])) if len(a) > 4 else (2048, 1536, 96)
os.makedirs(OUT, exist_ok=True); t0 = time.time(); clean(); sc = bpy.context.scene; gpu(); sc.cycles.device = "CPU"      # the processor bakes faster than a small graphics card; GPU=1 overrides
MATS.update({"skirt": ("paint", "#f3efe7", .6, 0, 1., .2), "ceil": ("paint", "#f6f3ed", .95, 0, 1., .5), "cove": (None, "#ffe2b8", .8, 0, 1, 0)}); flats.WALK = True; CZ = 2.945
# ---- extra detail
_cur = flats.Flat.curtain
def curtain(s, *k, **q): s.cur = getattr(s, "cur", []) + [k[:4]]; _cur(s, *k, **q)
flats.Flat.curtain = curtain
def trims(s):
    I = s.int; I.home(); sk = s.sk = Mod("sk"); dry = [f for f in s.fl_mat if f[4] in ("vitrified", "floorwood")] + ([f for f in s.fl_mat[:1] if f[4] not in ("vitrified", "floorwood")] if hasattr(s, "spots") else [])
    for x0, y0, x1, y1 in s.p.walls:
        hz = x1 - x0 > y1 - y0
        for side in (-1, 1):
            for a, b, c, d, m in dry:
                if hz:
                    y = y0 if side < 0 else y1; p, q = max(x0, a), min(x1, c)
                    if q - p > .05 and b - .02 < y + side * .1 < d + .02: ys = sorted((y, y + side * .014)); sk.cbox(p, ys[0], q, ys[1], .012, .10, "skirt", "x", .005, "b")
                else:
                    x = x0 if side < 0 else x1; p, q = max(y0, b), min(y1, d)
                    if q - p > .05 and a - .02 < x + side * .1 < c + .02: xs = sorted((x, x + side * .014)); sk.cbox(xs[0], p, xs[1], q, .012, .10, "skirt", "y", .005, "b")
    for w in s.p.win:                                   # door linings and architraves
        if w[4] != "door": continue
        x0, y0, x1, y1 = w[:4]; e = .016; f = .062
        if x1 - x0 > y1 - y0:
            for q in (y0 - e, y1): I.cbox(x0 - f, q, x0, q + e, 0, 2.1 + f, "oak", "z", .004, "b"); I.cbox(x1, q, x1 + f, q + e, 0, 2.1 + f, "oak", "z", .004, "b"); I.cbox(x0, q, x1, q + e, 2.1, 2.1 + f, "oak", "x", .004)
            I.box(x0, y0, x0 + e, y1, 0, 2.1, "oak", "b"); I.box(x1 - e, y0, x1, y1, 0, 2.1, "oak", "b"); I.box(x0, y0, x1, y1, 2.088, 2.1, "oak")
        else:
            for q in (x0 - e, x1): I.cbox(q, y0 - f, q + e, y0, 0, 2.1 + f, "oak", "z", .004, "b"); I.cbox(q, y1, q + e, y1 + f, 0, 2.1 + f, "oak", "z", .004, "b"); I.cbox(q, y0, q + e, y1, 2.1, 2.1 + f, "oak", "y", .004)
            I.box(x0, y0, x1, y0 + e, 0, 2.1, "oak", "b"); I.box(x0, y1 - e, x1, y1, 0, 2.1, "oak", "b"); I.box(x0, y0, x1, y1, 2.088, 2.1, "oak")
    switches(s)
    rods = {}
    for x0, y0, x1, y1 in getattr(s, "cur", []): k = ("x", x0) if abs(x0 - x1) < .01 else ("y", y0); r = rods.setdefault((k, round((y0 if k[0] == "x" else x0) / 9)), [9e9, -9e9]); lo, hi = sorted((y0, y1) if k[0] == "x" else (x0, x1)); r[0] = min(r[0], lo); r[1] = max(r[1], hi)
    for (k, _), (lo, hi) in rods.items(): c = k[1]; a_, b_ = ((c, lo - .1, 2.615), (c, hi + .1, 2.615)) if k[0] == "x" else ((lo - .1, c, 2.615), (hi + .1, c, 2.615)); s.furn.home(); A_, B_ = Vector((a_[0], -a_[1], a_[2])), Vector((b_[0], -b_[1], b_[2])); D_ = (B_ - A_).normalized(); s.furn.limb([A_, B_], .0125, "black", 18); [s.furn.limb([q_ - e_ * .002, q_ + e_ * .003, q_ + e_ * .014, q_ + e_ * .026, q_ + e_ * .034], (.0125, .0165, .0225, .0165, .004), "black", 22, 4) for q_, e_ in ((A_, -D_), (B_, D_))]
def switches(s):
    """A switch plate by the handle side of each door, on both faces of the wall, and a socket lower down."""
    F = s.furn; F.home()
    def free(x, y): return any(a - .001 <= x <= c + .001 and b - .001 <= y <= d + .001 for a, b, c, d in s.p.walls)
    def clear(x, y): return not any(a < x < c and b < y < d for a, b, c, d in s.block)
    for w in s.p.win:
        if w[4] != "door": continue
        x0, y0, x1, y1 = w[:4]; hz = x1 - x0 > y1 - y0
        for sd in (-1, 1):
            for end in (1, -1):
                u = (x1 + .17 if end > 0 else x0 - .17) if hz else (y1 + .17 if end > 0 else y0 - .17); m = (y0 + y1) / 2 if hz else (x0 + x1) / 2; cx, cy = (u, m) if hz else (m, u)
                if not all(free(cx + (o if hz else 0), cy + (0 if hz else o)) for o in (-.08, .08)): continue
                f = (y1 if sd > 0 else y0) if hz else (x1 if sd > 0 else x0); px, py = (u, f + sd * .05) if hz else (f + sd * .05, u)
                if not clear(px, py): continue
                rot = (0 if sd > 0 else 180) if hz else (90 if sd > 0 else -90); F.at(u if hz else f, f if hz else u, rot); F.soft(-.074, -.0075, 1.102, .074, 0, 1.188, "plate", .0030, seg=2); F.b(-.0555, -.0079, 1.1165, .0555, -.0074, 1.1735, "black", "n")
                for q in (-.037, 0, .037): F.tilt(q, -.0085, 1.145, 2.2 if q else -2.2); F.soft(q - .0178, -.0108, 1.1178, q + .0178, -.0070, 1.1722, "plate", .0014, seg=1); F.untilt()
                F.home(); break
def handrail(I, P):
    """Steel rail over a run of points (x, y, floor height)."""
    for (x0, y0, z0), (x1, y1, z1) in zip(P, P[1:]):
        d = Vector((x1 - x0, y1 - y0, 0)).normalized(); n = Vector((-d.y, d.x, 0)) * .02
        for zz, th in ((.9, .04), (.5, .014), (.2, .014)):
            A = [Vector((x0, y0, z0 + zz)) + n, Vector((x0, y0, z0 + zz)) - n, Vector((x1, y1, z1 + zz)) - n, Vector((x1, y1, z1 + zz)) + n]; up = Vector((0, 0, th)); B_ = [v + up for v in A]; f = lambda *v: I.face([(q.x, -q.y, q.z) for q in v], "steel")
            f(*B_[::-1]); f(*A); f(A[0], A[3], B_[3], B_[0]); f(A[2], A[1], B_[1], B_[2])
        m = max(1, round(math.hypot(x1 - x0, y1 - y0) / .66))
        for i in range(m + 1): t = i / m; x, y, z = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t; I.box(x - .013, y - .013, x + .013, y + .013, z - .02, z + .92, "steel", "b")
_floor = flats.Flat.floor
def floor(s, X0, Y0, X1, Y1, mat): s.fl_mat = getattr(s, "fl_mat", []) + [(X0, Y0, X1, Y1, mat)]; _floor(s, X0, Y0, X1, Y1, mat)
flats.Flat.floor = floor
if name == "PH": parts = [(flats.flat3("PL", True), 0), (flats.flat3upper(), H)]
elif name == "M": import mall; parts = mall.make()
elif name[0] == "S": import shops; parts = [(shops.make(int(name[1:])), 0)]
else: parts = [(flats.flat3() if name == "U3" else flats.flat2(), 0)]
CEIL = {"U3": [(.06, .06, 7.69, 5.74), (4.66, 5.74, 7.69, 8.29), (7.69, 1.59, 15.24, 8.29), (0, 5.8, 4.6, 8.35)], "U2": [(.06, 0, 12.24, 4.43), (.06, 4.43, 9.79, 5.77), (.06, 5.77, 7.21, 6.44), (1.36, 6.44, 7.21, 7.49)],
        "PL": [(3.83, 3.2, 7.69, 5.74), (4.66, 5.74, 7.69, 8.29), (7.69, 1.59, 15.24, 8.29)], "PU": [(.06, .06, 7.69, 5.74), (4.66, 5.74, 7.69, 8.29), (7.69, 1.59, 10.89, 8.29)]}
if name[0] == "S": CEIL[name] = parts[0][0].ceil
if name == "M": CEIL.update({s.name: s.ceil for s, _ in parts})
lamps, fans = [], []; ST = (3.95, .12, 7.63, 3.2)
def spot(s, x, y, zc, p):
    s.furn.home(); s.furn.at(x, y); n = 14; c = [(.045 * math.cos(-2 * math.pi * i / n), .045 * math.sin(-2 * math.pi * i / n), CZ - .004) for i in range(n)]; s.furn.face(c, "lit"); s.furn.turned(0, 0, CZ, [(.0445, -.0005), (.0455, -.0045, .6), (.0600, -.0060, .8), (.0625, -.0020), (.0625, .0005)], "plate", 28, sub=1); s.furn.home(); lamps.append((x, y, zc - .02, p))
def lights(s, z):
    if hasattr(s, "spots"):      # a shop brings its own lighting plan
        for x, y, p in s.spots: spot(s, x, y, z + CZ, p)
        return
    for r in s.p.rooms:
        x0, y0, x1, y1 = r["r"]; w, d = x1 - x0, y1 - y0; k = r["key"]; zc = z + CZ
        if k in ("terrace",) or r["name"] == "Open to below" and 0: continue
        if k == "balcony": P = [((x0 + x1) / 2, (y0 + y1) / 2)] if s.name != "PL" else []
        else:
            ax = lambda a, b: [(a + b) / 2] if b - a < 1.9 else [a + .6 + (b - a - 1.2) * i / max(1, round((b - a - 1.2) / 1.7)) for i in range(max(1, round((b - a - 1.2) / 1.7)) + 1)]
            P = [(x, y) for x in ax(x0, x1) for y in ax(y0, y1)]
        if s.name == "PL" and k == "living": P = []
        for x, y in P:
            s.furn.home(); s.furn.at(x, y); n = 14; c = [(.045 * math.cos(-2 * math.pi * i / n), .045 * math.sin(-2 * math.pi * i / n), CZ - .004) for i in range(n)]; s.furn.face(c, "lit"); s.furn.turned(0, 0, CZ, [(.0445, -.0005), (.0455, -.0045, .6), (.0600, -.0060, .8), (.0625, -.0020), (.0625, .0005)], "plate", 28, sub=1); s.furn.home()
            lamps.append((x, y, zc - .02, 1.0 if k in ("living", "bedroom", "kitchen", "lounge") else .8))
        if k in ("living", "bedroom", "bedroom2", "bedroom3", "lounge") and s.name != "PL" or s.name == "PL" and k in ("bedroom", "bedroom2"): fans.append([round((x0 + x1) / 2, 2), round((y0 + y1) / 2 if k != "living" or s.name != "U3" else 3.0, 2), round(zc, 3)])
    if s.name == "PL": lamps.extend([(4.5, 4.4, z + CZ - .02, .9), (7.0, 4.4, z + CZ - .02, .9)]) if 0 else None
# ---- one shell and one furniture mesh; the upper level carries "@1" in its material names
def tall(s):
    """Footprints of furniture that covers a wall at switch height."""
    out = []
    for f in s.furn.f:
        P = [s.furn.v[k] for k in f]
        if max(p.z for p in P) > 1.05 and min(p.z for p in P) < 1.25: out.append([(p.x, -p.y) for p in P])
    return out
shell, furn, glass, skirt = Mod("shell"), Mod("furn"), Mod("glass"), Mod("skirt"); solid = []   # solid: (level, points) for the walkable grid
def take(dst, src, z, lv, block=True):
    dst.inv += [len(dst.f) + i for i in src.inv]; dst.redo += [len(dst.f) + i for i in src.redo]; b0 = len(dst.f); dst.sm |= {b0 + i for i in src.sm}; dst.gs |= {b0 + i for i in src.gs}; dst.ch.update({b0 + i: (c[0] + dst.nch, c[1]) for i, c in src.ch.items()}); dst.nch += src.nch + 1
    for f, m, uv, sh in zip(src.f, src.m, src.uv, src.sh):
        i = len(dst.v); P = [src.v[k] + Vector((0, 0, z)) for k in f]; dst.v += P; dst.f.append(tuple(range(i, i + len(P)))); n = m + ("@1" if lv else "")
        if n not in MATS: MATS[n] = MATS[m]
        dst.m.append(n); dst.uv.append(uv); dst.sh.append(sh)
        if block and m not in ("curtain", "leaf", "leaf2", "flower", "lit", "foliage", "bloom"): solid.append((lv, m, [(p.x, -p.y, p.z - z) for p in P]))
def cove(s):
    """A dropped border round the main rooms with light washing the ceiling from behind it."""
    if hasattr(s, "spots"): return
    I = s.int; I.home()
    for q in s.p.rooms:
        if q["key"] not in ("living", "bedroom", "bedroom2", "bedroom3", "lounge") or s.name == "PL" and q["key"] == "living": continue
        x0, y0, x1, y1 = q["r"]; w = .34; z0, z1 = CZ - .105, CZ - .055; e = .05
        if s.name == "PL" and q["key"] == "bedroom3": continue
        for a, b, c, d, ax in ((x0, y0, x1, y0 + w, "x"), (x0, y1 - w, x1, y1, "x"), (x0, y0 + w, x0 + w, y1 - w, "y"), (x1 - w, y0 + w, x1, y1 - w, "y")): I.box(a, b, c, d, z0, z1, "ceil")
        for a, b, c, d, ax in ((x0 + w - .012, y0 + w - .012, x1 - w + .012, y0 + w, "x"), (x0 + w - .012, y1 - w, x1 - w + .012, y1 - w + .012, "x"), (x0 + w - .012, y0 + w, x0 + w, y1 - w, "y"), (x1 - w, y0 + w, x1 - w + .012, y1 - w, "y")): I.box(a, b, c, d, z1, z1 + .018, "ceil", "b")
        for a, b, c, d in ((x0 + w - e, y0 + w - e, x1 - w + e, y0 + w - .02), (x0 + w - e, y1 - w + .02, x1 - w + e, y1 - w + e), (x0 + w - e, y0 + w - .02, x0 + w - .02, y1 - w + .02), (x1 - w + .02, y0 + w - .02, x1 - w + e, y1 - w + .02)): I.box(a, b, c, d, z1, z1 + .006, "cove", "b")
for lv, (s, z) in enumerate(parts):
    s.block = [(min(v[0] for v in P), min(v[1] for v in P), max(v[0] for v in P), max(v[1] for v in P)) for P in tall(s)]; lights(s, z); cove(s)
    if s.name == "PL":
        x0, y0, x1, y1 = ST; w = 1.15; run = (y1 - y0 - 1.1) / 9; s.plant(5.8, 2.35, 2.3, .4, 41)
        handrail(s.int, [(x1 - w - .03, y1 + .02, .12), (x1 - w - .03, y0 + 1.1, H / 2), (x0 + w + .03, y0 + 1.1, H / 2), (x0 + w + .03, y1, H)])
    if s.name == "PL":                                  # walls around the double-height room run up to meet the level above
        for v in s.ext.v + s.int.v:
            if abs(v.z - WT) < .001 and (v.x < .13 or 5.6 < -v.y < 5.85 and v.x < 4.73): v.z = H
    trims(s)
    for r in CEIL[s.name]: s.int.face([(r[0], -r[1], CZ), (r[2], -r[1], CZ), (r[2], -r[3], CZ), (r[0], -r[3], CZ)], "slab" if r[1] == 5.8 else "ceil")
    take(shell, s.ext, z, lv); take(shell, s.int, z, lv); take(skirt, s.sk, z, lv); take(furn, s.furn, z, lv); take(furn, s.leaf, z, lv, False); take(furn, s.hw, z, lv, False); take(glass, s.glass, z, lv)
# ---- light map space. Outside faces get fewer pixels.
DENS = {"terrazzo": .6, "terracotta": .3, "beige": .35, "bronze": .3, "teakpanel": .3, "cap": .06, "groove": .08, "frame": .35, "soil": .2, "steel": .3, "slab": .6, "black": .3, "louver": .25, "lawn": .7, "sill": .4, "marble": .8, "vitrified": 1.45, "floorwood": 1.45, "bathfloor": 1.3, "deck": 1.1, "ceil": .75, "skirt": .5, "oak": .7, "walnut": .7, "cove": .05, "brass": .3, "white": 1., "accent": 1.}
DENS.update({n: .05 for n in MATS if n.startswith("pic")})
up = [n for n in MATS if "@" in n]; keep = {n: MATS.pop(n) for n in up}; dress(); MATS.update(keep)
for n in up: c = material(n.split("@")[0]).copy(); c.name = n      # the upper level uses copies, so the page can hide it
O = {"shell": shell.build(uv1=RS, packer=lambda n: DENS.get(n, 1.)), "furn": furn.build(smooth=True, turn=False), "glass": glass.build()}; SK = skirt.build(); SK.data.uv_layers.new(name="UV1")
def sel(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
# furniture: each smooth skin keeps its own flat pattern as one patch; the rest is unwrapped by angle
me = O["furn"].data; O["furn"].modifiers.clear(); u = me.uv_layers.new(name="UV1"); me.uv_layers.active = u; sel(O["furn"]); ck = np.zeros(len(me.polygons), np.int32); me.attributes["chart"].data.foreach_get("value", ck); me.polygons.foreach_set("select", ck == 0)
bpy.context.tool_settings.mesh_select_mode = (False, False, True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, area_weight=0, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
me = O["furn"].data; lt = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); lc = np.repeat(ck, lt); A = np.zeros(2 * len(me.loops), np.float32); B_ = A.copy(); me.uv_layers["UV1"].data.foreach_get("uv", A); me.uv_layers["CH"].data.foreach_get("uv", B_); A, B_ = A.reshape(-1, 2), B_.reshape(-1, 2); k = lc > 0; A[k] = B_[k] + np.stack([(lc[k] % 97) * 20. + 10, (lc[k] // 97) * 20. + 10], 1); me.uv_layers["UV1"].data.foreach_set("uv", A.reshape(-1))
me.uv_layers.remove(me.uv_layers["CH"]); me.attributes.remove(me.attributes["chart"]); gst = np.zeros(len(me.polygons), np.int32); (me.attributes["guest"].data.foreach_get("value", gst), me.attributes.remove(me.attributes["guest"])) if "guest" in me.attributes else None; gl_ = np.repeat(gst, lt) > 0; me.uv_layers.active = me.uv_layers["UV1"]
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
# curtain folds need pixels across, hardly any along the drop. Guests are left out: they borrow light once it is baked
me = O["furn"].data; dr = np.array([m.name.split("@")[0] == "curtain" for m in me.materials]); mi_ = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi_); dl = np.repeat(dr[mi_], lt); me.uv_layers["UV1"].data.foreach_get("uv", A.reshape(-1)); A[dl] *= (2.2, .5); A[gl_] = -3; me.uv_layers["UV1"].data.foreach_set("uv", A.reshape(-1)); me.polygons.foreach_set("select", gst == 0)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=1.6 / RF, shape_method="AABB"); bpy.ops.object.mode_set(mode="OBJECT")
w_ = O["furn"].modifiers.new("wn", "WEIGHTED_NORMAL"); w_.keep_sharp = True; w_.weight = 90
turned = turn_faces(O["furn"].data); me = O["furn"].data      # after unwrapping, so the light map keeps its layout
print("faces", {k: len(o.data.polygons) for k, o in O.items()}, "prepared", round(time.time() - t0, 1), flush=True)
# ---- walkable grid, 5 cm cells
C = .1 if name == "M" else .05; W_, D_ = (13.0, 8.0) if name == "U2" else parts[0][0].size if name[0] in "SM" else (15.6, 9.0); OX = OY = -.2; NX, NY = round((W_ + .2) / C), round((D_ + .2) / C); grids = []
for lv, (s, z) in enumerate(parts):
    g = np.ones((NY, NX), bool); cx = OX + (np.arange(NX) + .5) * C; cy = OY + (np.arange(NY) + .5) * C
    def rect(x0, y0, x1, y1, v): g[np.ix_((cy > y0) & (cy < y1), (cx > x0) & (cx < x1))] = v
    for x0, y0, x1, y1, m in s.fl_mat: rect(x0 - .07, y0 - .07, x1 + .07, y1 + .07, False)
    st = s.name == "PL"
    for q in getattr(s, "blocks", []): rect(*q, True)
    if st: rect(ST[0] - .07, ST[1] - .07, ST[2] + .07, ST[3] + .15, False)
    if s.name == "PU": rect(ST[0] - .07, ST[3] - .6, ST[0] + 1.15, ST[3] + .2, False)      # the top steps, reached from upstairs
    fr = getattr(s, "free", []); [rect(*q, False) for q in fr]
    for l2, m, P in solid:
        if l2 != lv: continue
        zz = [p[2] for p in P]
        if any(all(q[0] - .02 <= p[0] <= q[2] + .02 and q[1] - .02 <= p[1] <= q[3] + .02 for p in P) for q in fr): continue
        if max(zz) < .22 or min(zz) > 1.85: continue
        if st and all(ST[0] - .001 <= p[0] <= ST[2] + .001 and ST[1] - .001 <= p[1] <= ST[3] + .03 for p in P): continue
        A = np.array(P)[:, :2]
        for i in range(1, len(A) - 1):
            p, q, r = A[0], A[i], A[i + 1]; n = int(max(np.abs(q - p).max(), np.abs(r - p).max(), np.abs(r - q).max()) / .025) + 2; k = np.linspace(0, 1, n); U_, V_ = np.meshgrid(k, k); ok = U_ + V_ <= 1.0001; X = p[0] + (q[0] - p[0]) * U_[ok] + (r[0] - p[0]) * V_[ok]; Y = p[1] + (q[1] - p[1]) * U_[ok] + (r[1] - p[1]) * V_[ok]
            ix = ((X - OX) / C).astype(int); iy = ((Y - OY) / C).astype(int); k2 = (ix >= 0) & (iy >= 0) & (ix < NX) & (iy < NY); g[iy[k2], ix[k2]] = True
    for q in getattr(s, "blocks", []): rect(*q, True)
    if st: rect(ST[0] + 1.15, ST[1] + 1.1, ST[2] - 1.15, ST[3] + .02, True)
    grids.append(g); print("free cells", s.name, int((~g).sum()))
meta = {"cell": C, "ox": OX, "oy": OY, "nx": NX, "ny": NY, "grids": [base64.b64encode(np.packbits(g.reshape(-1)).tobytes()).decode() for g in grids], "fans": fans, "lamps": [[round(v, 2) for v in l] for l in lamps], "ceil": CZ, "caps": [[round(v, 3) for v in (r[0] - .05, r[1] - .05, r[2] + .05, r[3] + .05, l * 3.1 + CZ + .002, l * 3.1 + 3.097)] for l, k in enumerate(("PL", "PU") if name == "PH" else ("M0", "M1") if name == "M" else (name,)) for r in CEIL[k]], "stair": list(ST) if name == "PH" else getattr(parts[0][0], "stair_meta", None)}
if name == "M": meta["gates"] = [g for s, _ in parts for g in s.gates]; meta["rooms"] = [{**z, "lv": lv} for lv, (s, _) in enumerate(parts) for z in s.zones]; meta["plan"] = [s.p.json() for s, _ in parts]
json.dump(meta, open(f"{OUT}/{name}.json", "w"), separators=(",", ":"))
# ---- light
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = (.36, .33, .29, 1); e[1].position = 1; e[1].color = (.62, .78, 1, 1); k = e.new(.49); k.color = (.47, .43, .38, 1); k = e.new(.52); k.color = (1.10, 1.07, 1.02, 1)
LO = []
for x, y, z, p in lamps:
    l = bpy.data.lights.new("l", "AREA"); l.shape = "DISK"; l.size = .1; l.spread = math.radians(125); l.color = (1, .80, .58); o = bpy.data.objects.new("l", l); o.location = (x, -y, z); sc.collection.objects.link(o); LO.append((l, p))
# daylight is aimed through the real openings, which cleans up the calculation many times over
PT = []
for s, z in parts if not os.environ.get("NOPORTAL") else ():
    for p, q, c, z0, z1, hz, o_ in getattr(s, "holes", []):
        l = bpy.data.lights.new("portal", "AREA"); l.shape = "RECTANGLE"; l.size = q - p; l.size_y = z1 - z0; l.cycles.is_portal = True; o = bpy.data.objects.new("portal", l); d = {"n": Vector((0, -1, 0)), "s": Vector((0, 1, 0)), "w": Vector((1, 0, 0)), "e": Vector((-1, 0, 0))}[o_]; e_ = c - .09 * (1 if o_ in "nw" else -1); m = (p + q) / 2
        o.location = (m, -e_, z + (z0 + z1) / 2) if hz else (e_, -m, z + (z0 + z1) / 2); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); PT.append(o)
# the gap between ceiling and slab is closed while baking, so no daylight slips in behind the ceiling (those pixels stay black and walkmaps.py fills them from their neighbours)
cap = Mod("cap")
for s, z in parts:
    for r in CEIL[s.name]: cap.box(r[0] - .05, r[1] - .05, r[2] + .05, r[3] + .05, z + CZ + .002, z + 3.097, "white")
cap = cap.build()
sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = False; sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 5; sc.cycles.sample_clamp_indirect = 6; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.render.bake.margin = 0; sc.render.bake.use_clear = True; sc.render.use_persistent_data = True; sc.cycles.use_light_tree = True
if os.environ.get("GPU"):      # bake on an NVIDIA card: GPU=1 blender ...
    bpy.ops.preferences.addon_enable(module="cycles"); cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = "OPTIX"; cp.get_devices()
    for d in cp.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"; print("GPU", [d.name for d in cp.devices if d.use], flush=True)
def set_light(day):
    bg.inputs[1].default_value = 4.2 if day else .10
    for o in PT: o.hide_render = not day
    for l, p in LO: l.energy = (1.6 if day else 15) * p
    for m in bpy.data.materials:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None); n = m.name.split("@")[0]
        if b: b.inputs["Metallic"].default_value = 0      # metal has no plain colour to light, so it would bake black
        if b and n in ("lamp", "lit", "cove"): b.inputs["Emission Color"].default_value = lin("#ffc98a"); b.inputs["Emission Strength"].default_value = {"lamp": (.15, 16), "lit": (0, 5), "cove": (0, 9)}[n][0 if day else 1]
def bake(o, res, tag, what, spp):
    """what: DIRECT or INDIRECT light, or MASK = which pixels belong to a surface."""
    f_ = f"{OUT}/{name}_{tag}.npy"
    if os.environ.get("RESUME") and os.path.exists(f_) and np.load(f_, mmap_mode="r").shape[0] == res: print("kept", name, tag, flush=True); return      # RESUME=1 carries on after an interruption
    sc.cycles.samples = spp; img = bpy.data.images.new(tag, res, res, float_buffer=True, alpha=False); img.colorspace_settings.name = "Non-Color"; nodes = []
    for m in {s.material for s in o.material_slots}: n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = img; m.node_tree.nodes.active = n; nodes.append((m, n))
    o.data.uv_layers.active = o.data.uv_layers["UV1"]; sel(o); sc.render.bake.use_clear = what != "MASK"; bpy.ops.object.bake(**({"type": "NORMAL"} if what == "MASK" else {"type": "DIFFUSE", "pass_filter": {what}}), target="IMAGE_TEXTURES"); [m.node_tree.nodes.remove(n) for m, n in nodes]; o.data.uv_layers.active = o.data.uv_layers["UVMap"]
    px = np.empty(res * res * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(res, res, 4)[:, :, :3]; np.save(f"{OUT}/{name}_{tag}.npy", px.max(2) > 0 if what == "MASK" else px); bpy.data.images.remove(img); print("baked", name, tag, round(time.time() - t0, 1), flush=True)
bpy.ops.object.select_all(action="DESELECT")
for o in O.values(): o.select_set(True)
SK.hide_render = True      # the wall behind a skirting board is lit as if it were bare, and the board takes that light
if os.environ.get("MASKS"):
    for k, r in (("shell", RS), ("furn", RF)): bake(O[k], r, k + "_mask", "MASK", 1)
if os.environ.get("PATCH"):       # light only the turned faces again and drop them into the finished maps
    me2 = O["furn"].data.copy(); p2 = bpy.data.objects.new("patch", me2); sc.collection.objects.link(p2); inv = set(turned); bm = bmesh.new(); bm.from_mesh(me2); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in inv], context="FACES"); bm.to_mesh(me2); bm.free()
    keep = O["furn"].data.copy(); bm = bmesh.new(); bm.from_mesh(keep); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in inv], context="FACES"); bm.to_mesh(keep); bm.free(); whole = O["furn"].data; O["furn"].data = keep; IN = OUT; OUT = OUT + "/patch"; os.makedirs(OUT, exist_ok=True)
    for r in (RF, RF * 2 // 3 // 64 * 64): bake(p2, r, f"m{r}", "MASK", 1)
    for day in (True, False):
        set_light(day); e = "_day" if day else "_eve"
        for w_, r, n_ in (("dir", RF, SPP // 2), ("ind", RF * 2 // 3 // 64 * 64, SPP)):
            bake(p2, r, "furn" + e + "_" + w_, "DIRECT" if w_ == "dir" else "INDIRECT", n_); a_ = np.load(f"{IN}/{name}_furn{e}_{w_}.npy"); q_ = np.load(f"{OUT}/{name}_furn{e}_{w_}.npy"); k_ = np.load(f"{OUT}/{name}_m{r}.npy"); a_[k_] = q_[k_]; assert k_.mean() < .05, "patch mask covers too much"; np.save(f"{IN}/{name}_furn{e}_{w_}.npy", a_); print("patched", name, e, w_, int(k_.sum()), "pixels", flush=True)
    OUT = IN; O["furn"].data = whole; bpy.data.objects.remove(p2); SPP = 0
if os.environ.get("MASKS"): SPP = 0
if SPP > 0:       # direct light is sharp and quick; bounced light is soft, so it gets two thirds of the pixels and most of the samples
    for k, r in (("shell", RS), ("furn", RF)): bake(O[k], r, k + "_mask", "MASK", 1)
    for day in ((True,) if os.environ.get("DAY") else (True, False)):      # DAY=1 redoes only the daylight
        set_light(day); e = "_day" if day else "_eve"
        for k, r in (("shell", RS), ("furn", RF)): bake(O[k], r, k + e + "_dir", "DIRECT", max(8, SPP // 3)); bake(O[k], r * 2 // 3 // 64 * 64, k + e + "_ind", "INDIRECT", SPP if day else max(8, SPP * 2 // 3))
def borrow(me, faces, src, only=None, chart=None):
    """Give these faces the light of the nearest surface of the same kind."""
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import barycentric_transform, closest_point_on_tri
    fs = set(faces); own = {}; mid = {}; src.calc_loop_triangles(); V = [v.co.copy() for v in src.vertices]; W = {}; U = src.uv_layers["UV1"].data; D_ = me.uv_layers["UV1"].data
    for t in src.loop_triangles:
        if src is me and t.polygon_index in fs or t.area < 1e-9: continue
        n = src.materials[t.material_index].name
        if only and n.split("@")[0] not in only: continue
        W.setdefault("" if only else n, []).append(t)
    host = {}; [host.setdefault(t.polygon_index, []).append(t) for L in W.values() for t in L]; B = {n: (BVHTree.FromPolygons(V, [tuple(t.vertices) for t in L]), L) for n, L in W.items()}; far = 0
    for i in faces:
        p = me.polygons[i]; n = "" if only else me.materials[p.material_index].name; b, L = B[n]; at = b.find_nearest(p.center)[2]; f0 = L[at].polygon_index
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; q, _, j, d = b.find_nearest(co); t = L[j]
            if not only and chart[t.polygon_index] != chart[f0]:                                     # every corner stays on the patch the middle sits on
                c = chart[f0]
                if c not in own: L2 = [t2 for t2 in L if chart[t2.polygon_index] == c]; own[c] = (BVHTree.FromPolygons(V, [tuple(t2.vertices) for t2 in L2]), L2)
                q, _, j2, _ = own[c][0].find_nearest(co); t = own[c][1][j2]
            if only: q, t = min(((closest_point_on_tri(co, *[V[v] for v in t.vertices]), t) for t in host[f0]), key=lambda c: (c[0] - co).length_squared)      # stay on one piece of wall
            far = max(far, d); P = [V[v] for v in t.vertices]; Q = [Vector((*U[l].uv, 0)) for l in t.loops]; u = barycentric_transform(q, *P, *Q)
            if not only:                                                                             # step in from the rim, where cushion halves shade each other
                c = chart[t.polygon_index]
                if c not in mid: E = [U[l].uv for t2 in L if chart[t2.polygon_index] == c for l in t2.loops]; mid[c] = Vector((sum(e.x for e in E) / len(E), sum(e.y for e in E) / len(E), 0))
                g = mid[c] - u; u += g * min(.35, 6 / RF / max(g.length, 1e-6))
            D_[li].uv = (u.x, u.y)
    print("borrowed light for", len(faces), "faces, furthest", round(far, 3), flush=True)
borrow(O["furn"].data, [int(i) for i in np.flatnonzero(gst)], O["furn"].data, chart=ck) if gst.any() else None; borrow(SK.data, list(range(len(SK.data.polygons))), O["shell"].data, ("white", "accent", "beige", "bathtile", "splash", "terracotta"))
def drop(o, faces):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in faces], context="FACES"); bm.to_mesh(o.data); bm.free(); return len(faces)
def crosses(a, b, r):
    """Does the line a-b touch the rectangle r?"""
    t0, t1 = 0., 1.
    for i in (0, 1):
        d = b[i] - a[i]; lo, hi = r[i] - a[i], r[i + 2] - a[i]
        if abs(d) < 1e-9:
            if lo > 0 or hi < 0: return False
            continue
        lo, hi = sorted((lo / d, hi / d)); t0, t1 = max(t0, lo), min(t1, hi)
    return t0 <= t1
# leaves that grow through a wall are cut, measured from their own pot. Done after lighting, so the layout stays as it was
me = O["furn"].data; nm = [m.name.split("@")[0] for m in me.materials]; up_ = ["@" in m.name for m in me.materials]; pots = {0: [], 1: []}; cut = []
for p in me.polygons:
    if nm[p.material_index] == "soil": pots[int(up_[p.material_index])].append((p.center.x, -p.center.y))
for p in me.polygons:
    if nm[p.material_index] not in ("leaf", "leaf2"): continue
    lv = int(up_[p.material_index]); c = (p.center.x, -p.center.y)
    if not pots[lv]: continue
    a = min(pots[lv], key=lambda q: math.dist(q, c))
    if .02 < math.dist(a, c) < 1.1 and any(crosses(a, c, w) for w in parts[lv][0].p.walls): cut.append(p.index)
print("leaves cut", drop(O["furn"], cut), "grooves cut", drop(O["shell"], [p.index for p in O["shell"].data.polygons if O["shell"].data.materials[p.material_index].name == "groove@1" and p.center.x > 15.25 and p.center.z > H + 1.7]), flush=True)
SK.hide_render = False; bpy.ops.object.select_all(action="DESELECT"); SK.select_set(True); O["shell"].select_set(True); bpy.context.view_layer.objects.active = O["shell"]; bpy.ops.object.join()
bpy.ops.object.select_all(action="DESELECT")
for o in O.values(): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_animations=False, export_materials="EXPORT", export_image_format="NONE"); print("done", name, round(time.time() - t0, 1), os.path.getsize(f"{OUT}/{name}.glb") // 1024, "KB")
