"""blender -b --factory-startup -P malltest.py -- <outdir> [view ...]   Quick test photos of the way to the shops. The camera sees little of the building, so far lamps are left out."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *
import mall
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; want = a[1:]; flats.WALK = True; clean(); MATS.update({"skirt": ("paint", "#f3efe7", .6, 0, 1., .2), "ceil": ("paint", "#f6f3ed", .95, 0, 1., .5)}); parts = mall.make(); P = 'E:/web project/home web/public/images/shops/'
dress(); sc = bpy.context.scene; print("dev", gpu()); LA = []
for n in mall.shops.SHOPS:
    m = material(f"pic{n}"); b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
    if os.path.exists(f"{P}S{n}.webp"): i = m.node_tree.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{P}S{n}.webp"); m.node_tree.links.new(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.1
for s, z in parts:
    I = s.int; I.home(); [I.face([(r[0], -r[1], 2.945), (r[2], -r[1], 2.945), (r[2], -r[3], 2.945), (r[0], -r[3], 2.945)], "ceil") for r in s.ceil]
    for m in (s.ext, s.int, s.furn, s.leaf, s.hw, s.glass):
        if m.f: o = m.build(smooth=m in (s.furn, s.hw)); o.location.z = z
    LA += [(x, y, z + 2.90, p) for x, y, p in s.spots]
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND"); b.inputs[0].default_value = (.70, .84, 1, 1); b.inputs[1].default_value = 1.5
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; c.angle = math.radians(80); c.clip_start = .02; sc.render.resolution_x, sc.render.resolution_y = 480, 300; sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.render.image_settings.file_format = "JPEG"; sc.view_settings.exposure = .5; X, Y = mall.OX, mall.OY
V = {"street": (17.0, -1.6, 1.56, 11.5, -5.8, 1.3), "stairs": (14.2, -4.65, 1.56, 8, -4.6, 2.2), "landing": (7.2, -4.6, 3.1, 11.5, -6.3, 4.0), "top": (12.4, -6.2, 4.66, 17, -5.2, 4.5), "to101": (6.5, 9.2, 4.66, -3.9, 8.7, 4.4), "gate101": (-1.4, 8.8, 4.66, -4.2, 8.75, 4.45), "to115": (14.0, -22, 4.66, 13.5, -32, 4.4), "west": (-8.6, 12.2, 1.56, -14.6, 9.6, 1.4), "round": (13.9, 1.0, 4.66, 11.6, 9, 4.4)}
for k in want or V:
    x, y, z, tx, ty, tz = V[k]; co.location = (x + X, -(y + Y), z); co.rotation_euler = (Vector((tx + X, -(ty + Y), tz)) - co.location).to_track_quat("-Z", "Y").to_euler(); L = []
    for p in LA:
        if math.hypot(p[0] - x - X, p[1] - y - Y) < 11 and abs(p[2] - z) < 3.6: l = bpy.data.lights.new("l", "AREA"); l.shape = "DISK"; l.size = .1; l.spread = math.radians(130); l.energy = 26*p[3]; l.color = (1, .86, .70); o = bpy.data.objects.new("l", l); o.location = (p[0], -p[1], p[2]); sc.collection.objects.link(o); L.append(o)
    sc.render.filepath = f"{OUT}/m_{k}.jpg"; bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in L]; print("photo", k, flush=True)
