"""blender -b --factory-startup -P shoptest.py -- <outdir> <shop ...>   Quick test photos of the shops, before the long bake."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *
import shops
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; flats.WALK = True; MATS.update({"skirt": ("paint", "#f3efe7", .6, 0, 1., .2), "ceil": ("paint", "#f6f3ed", .95, 0, 1., .5)})
for n in a[1:]:
    clean(); s = shops.make(int(n)); I = s.int; I.home(); r = s.ceil[0]; I.face([(r[0], -r[1], 2.945), (r[2], -r[1], 2.945), (r[2], -r[3], 2.945), (r[0], -r[3], 2.945)], "ceil"); dress(); sc = bpy.context.scene; print("dev", gpu())
    for m in (s.ext, s.int, s.furn, s.leaf, s.hw, s.glass):
        if m.f: m.build(smooth=m in (s.furn, s.hw))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND"); b.inputs[0].default_value = (.75, .86, 1, 1); b.inputs[1].default_value = 1.6
    for x, y, p in s.spots: l = bpy.data.lights.new("l", "AREA"); l.shape = "DISK"; l.size = .1; l.spread = math.radians(130); l.energy = 26*p; l.color = (1, .86, .70); o = bpy.data.objects.new("l", l); o.location = (x, -y, 2.90); sc.collection.objects.link(o)
    c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; c.angle = math.radians(82); c.clip_start = .02; sc.render.resolution_x, sc.render.resolution_y = 480, 300; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.image_settings.file_format = "JPEG"; sc.view_settings.exposure = .4
    for k, z in enumerate(s.zones[:2]): x, y, X, Y = z["v"]; co.location = (x, -y, 1.56); co.rotation_euler = (Vector((X, -Y, 1.0)) - co.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f"{OUT}/t{n}_{k}.jpg"; bpy.ops.render.render(write_still=True)
    print("photo", n, len(s.furn.f), flush=True)
