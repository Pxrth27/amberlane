import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *
clean(); t = time.time(); out = sys.argv[sys.argv.index("--") + 1]; which = sys.argv[sys.argv.index("--") + 2]
sc = bpy.context.scene; print("GPU:", gpu()); 
stats = {}
def mk(f): o = flat_objs(f); stats[f.name] = {k: len(getattr(f, k).f) for k in PARTS}; park(o); return o
if which == "unit":
    for i, f in enumerate((flats.flat3(), flats.flat2(), flats.flat3upper())):
        o = mk(f); inst({k: v for k, v in o.items() if k != "glow"}, (0, 18, 32.5)[i], 0, 0)
    c = (24, -3.2, 0); size = 50; el, az = 62, -90; res = (1800, 700)
else:
    U3, U2, PL, PU, CA, CB = [mk(x) for x in (flats.flat3(), flats.flat2(), flats.flat3("PL", True), flats.flat3upper(), estate.core("CA", -7.65, 5.2, -3.2, 2.95), estate.core("CB", -7.2, 4.3, -2.8, 2.1, 1.05))]
    g, f1 = [mk(x) for x in estate.podium()]; T2 = mk(estate.terraces()); RA = mk(estate.roofA()); R1 = mk(estate.roofB(False)); R2 = mk(estate.roofB(True))
    inst(g, 0, 0, 0); inst(f1, 0, 0, G); inst(T2, 0, 0, P0)
    sh = lambda o: {k: v for k, v in o.items() if k in ("ext", "glass", "glow", "leaf")}
    for n in range(2, 11):
        z = lvl(n)
        for sx, sy, y in QA: inst(sh(U3 if n < 9 else PL if n == 9 else PU), 0, y, z, sx, sy)
        inst(sh(CA), 0, 0, z)
        if n < 10:
            for sx, sy, y in QB:
                if n < 9 or sx < 0: inst(sh(U2), BX, y, z, sx, sy)
        if n < 11: inst(sh(CB), BX, BY, z) if n < 10 else None
    inst(RA, 0, 0, lvl(11)); inst(R1, BX, BY, lvl(9)); inst(R2, BX, BY, lvl(10))
    for sx, sy, y in (QA[2],): inst(sh(U3), 0, y, G, sx, sy)
    for q in QB[2:]: inst(sh(U2), BX, q[2], G, q[0], q[1])
    s, P = estate.site(); s.build(); lib = {"tierA": estate.tree("tierA", 7, "tier", 1), "tierB": estate.tree("tierB", 6, "tier", 2), "round": estate.tree("round", 6.5, "round", 3), "shrub": estate.shrub("shrub"), "bloom": estate.shrub("bloom", 170, .5, .5, True, 9), "carwhite": estate.car("carwhite", "carwhite"), "carsilver": estate.car("carsilver", "carsilver"), "cardark": estate.car("cardark", "cardark"), "suv": estate.car("suv", "carsilver", True)}
    for k, m in lib.items():
        o = m.build(smooth=k.startswith("car") or k == "suv"); o.hide_render = True; stats[k] = len(m.f)
        for x, y, z, a, sc_ in P[k]: c = bpy.data.objects.new(k, o.data); c.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Scale(sc_, 4); sc.collection.objects.link(c)
    if which != "front":
        m, gr, L, tr = estate.city(); m.build(); gr.build(); stats["city"] = len(m.f); stats["blocks"] = len(L); stats["citytrees"] = len(tr)
    c = (0, 0, 17); size = 60; el, az = (30, -48) if which == "iso" else (3, -90); res = (900, 900)
dress(); print(json.dumps(stats))
import mathutils
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; d = Vector((math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
if which == "corner": co.location = (46, -52, 4); d = Vector((46, -52, 4)) - Vector((2, 6, 17)); cam.lens = 26
elif which == "front": co.location = (0, -75, 9); d = Vector((0, -75, 9)) - Vector((0, 0, 16)); cam.lens = 45; cam.shift_y = 0
else: cam.type = "ORTHO"; cam.ortho_scale = size; co.location = Vector(c) + d * 300; cam.clip_end = 2000
co.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
sun = bpy.data.lights.new("s", "SUN"); sun.energy = 3.6; sun.angle = .02; sun.color = (1, .93, .82); so = bpy.data.objects.new("s", sun); so.rotation_euler = Vector((-.45 if which != "unit" else -.4, -.75, .8)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(so)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.62, .74, .9, 1); bg.inputs[1].default_value = .75
sc.render.resolution_x, sc.render.resolution_y = res; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.filepath = out; print("built", round(time.time() - t, 1)); bpy.ops.render.render(write_still=True); print("done", round(time.time() - t, 1))
