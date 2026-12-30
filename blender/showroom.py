"""blender -b --factory-startup -P showroom.py -- <outdir> <pieces,comma separated> [samples]   One studio photo per piece, to judge shape and finish before baking a home."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *; import flats
a = sys.argv[sys.argv.index("--") + 1:]; OUT, want = a[0], a[1].split(","); SPP = int(a[2]) if len(a) > 2 else 10; os.makedirs(OUT, exist_ok=True); flats.WALK = True
# piece: (how to place it, camera, look at, field of view)
P = {
 "sofa": (lambda s: s.sofa(0, 0, 0), (1.5, -2.5, 1.35), (0, -.45, .42), 46), "arm": (lambda s: s.sofa(0, 0, 0), (-1.75, -1.7, 1.0), (-.75, -.6, .5), 34), "lounge": (lambda s: s.lounge(0, 0, 0), (1.0, -1.75, 1.15), (0, -.35, .42), 40),
 "chair": (lambda s: s.dining(0, 0, 0, seats=4), (1.9, -2.2, 1.35), (.25, -.35, .55), 40), "chairback": (lambda s: s.chair(0, 0, 0, 0, 0, 0), (.75, 1.15, .95), (0, 0, .48), 40), "pendant": (lambda s: s.dining(0, 0, 0, seats=4), (.6, -.9, 1.62), (0, 0, 1.80), 40),
 "coffee": (lambda s: s.coffee(0, 0, 0), (.8, -1.35, 1.0), (0, -.28, .26), 42), "side": (lambda s: s.side(0, 0), (.7, -1.0, .95), (0, 0, .55), 42), "tv": (lambda s: s.tv(0, 0, 0, 2.2), (1.4, -2.2, 1.2), (0, -.1, .85), 48),
 "bed": (lambda s: s.bed(0, 0, 0), (1.9, -3.1, 1.7), (0, -1.0, .5), 46), "pillows": (lambda s: s.bed(0, 0, 0), (.9, -1.9, 1.25), (-.05, -.4, .72), 44), "wardrobe": (lambda s: s.wardrobe(0, 0, 0), (1.6, -2.6, 1.5), (0, -.3, 1.15), 48),
 "curtain": (lambda s: s.curtain(-.5, .1, .5, .1), (.7, -1.9, 1.3), (0, -.1, 1.25), 60), "counter": (lambda s: s.counter(0, 0, 0, 2.7, .6, hob=0., sink=-1.05), (.6, -1.75, 1.55), (-.25, -.3, .95), 52), "sink": (lambda s: s.counter(0, 0, 0, 2.7, .6, hob=0., sink=-.95), (-.45, -1.15, 1.55), (-.95, -.28, .92), 40),
 "fridge": (lambda s: s.fridge(0, 0, 0), (-1.3, -2.0, 1.45), (0, -.3, .95), 48), "washer": (lambda s: s.washer(0, 0, 0), (.8, -1.6, 1.1), (0, -.3, .45), 42), "wc": (lambda s: s.wc(0, 0, 0), (.85, -1.45, 1.1), (0, -.3, .42), 42),
 "basin": (lambda s: s.basin(0, 0, 0), (.55, -1.1, 1.35), (0, -.2, .93), 46), "towel": (lambda s: s.towel(0, 0, 0), (.4, -1.0, 1.25), (0, 0, 1.05), 46), "shower": (lambda s: s.shower(0, 0, 0, .9, 1), (-.8, -1.6, 1.5), (0, -.2, 1.45), 60), "art": (lambda s: s.art(0, 0, 0), (.5, -1.2, 1.7), (0, 0, 1.7), 50),
 "ac": (lambda s: s.ac(0, 0, 0), (-.7, -1.2, 1.95), (0, -.1, 2.46), 44), "plant": (lambda s: s.plant(0, 0, 1.4, .3, 3), (.9, -1.6, 1.2), (0, 0, .7), 50), "acside": (lambda s: s.ac(0, 0, 0), (-.85, -.65, 2.22), (-.35, -.1, 2.45), 40)}
if want == ["all"]: want = list(P)
t = time.time()
if SPP == 0:                 # samples 0: every piece side by side in one file, for the page's own renderer
    import json; clean(); s = flats.Flat("X"); M = {}
    for i, n in enumerate(want):
        k = i * 6.; s0 = flats.Flat("Y"); P[n][0](s0); M[n] = {"x": k, "cam": P[n][1], "at": P[n][2], "fov": P[n][3], "faces": len(s0.furn.f)}
        for d, m in ((s.furn, s0.furn), (s.furn, s0.leaf), (s.glass, s0.glass)):
            b = len(d.f)
            for f, mt, uv in zip(m.f, m.m, m.uv): j = len(d.v); d.v += [m.v[q] + Vector((k, 0, 0)) for q in f]; d.f.append(tuple(range(j, j + len(f)))); d.m.append(mt); d.uv.append(uv); d.sh.append(None)
            d.sm |= {b + q for q in m.sm}
    s.furn.build(smooth=True).name = "furn"; g = s.glass.build() if s.glass.f else None
    bpy.ops.export_scene.gltf(filepath=OUT + "/show.glb", export_format="GLB", export_apply=True, export_image_format="NONE", export_yup=True); json.dump(M, open(OUT + "/show.json", "w")); print("exported", {k: v["faces"] for k, v in M.items()}, round(time.time() - t, 1)); sys.exit()
for n in want:
    clean(); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; dress(); s = flats.Flat("X"); s.fl = getattr(s, "fl", []); P[n][0](s)
    for m, c in ((s.furn, 1), (s.leaf, 0), (s.glass, 0)):
        if m.f: o = m.build(smooth=bool(c))
    if s.furn.f: print(n, "faces", len(s.furn.f), flush=True)
    r = Mod("room"); r.face([(-6, -6, 0), (6, -6, 0), (6, .02, 0), (-6, .02, 0)], "floorwood"); r.face([(-6, .02, 0), (6, .02, 0), (6, .02, 3.2), (-6, .02, 3.2)], "white"); r.build()
    for q, e, z, l in (((-2.6, -3.0, 2.9), 170, 2.4, (0, -.3, .5)), ((3.2, -2.4, 1.6), 46, 1.6, (0, -.3, .6))):
        L = bpy.data.lights.new("k", "AREA"); L.energy = e; L.size = z; o = bpy.data.objects.new("k", L); sc.collection.objects.link(o); o.location = q; o.rotation_euler = (Vector(l) - Vector(q)).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.85, .9, 1, 1); b.inputs[1].default_value = .55
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); o.location = P[n][1]; o.rotation_euler = (Vector(P[n][2]) - Vector(P[n][1])).to_track_quat("-Z", "Y").to_euler(); c.angle = math.radians(P[n][3]); c.clip_start = .05; sc.camera = o
    sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .1; sc.render.resolution_x, sc.render.resolution_y = 600, 430; sc.render.filepath = f"{OUT}/{n}.png"; bpy.ops.render.render(write_still=True); print(n, round(time.time() - t, 1), flush=True)
