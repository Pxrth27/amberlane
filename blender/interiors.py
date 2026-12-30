"""blender -b --factory-startup -P interiors.py -- <outdir> <test|final> [names...]   Interior stills from the same homes used on the site."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *
a = sys.argv[sys.argv.index("--") + 1:]; OUT, q, want = a[0], a[1], a[2:]; os.makedirs(OUT, exist_ok=True); clean(); sc = bpy.context.scene; print("GPU", gpu()); t = time.time()
# name: (home, camera x, y, z, target x, y, z, lens)
V = {"u3-living": ("U3", 3.45, .55, 1.45, 1.2, 6.0, .95, 19), "u3-kitchen": ("U3", 7.35, 3.6, 1.5, 5.2, 7.9, 1.0, 18), "u3-bedroom3": ("U3", 4.25, 2.95, 1.45, 6.7, .6, .85, 18), "u3-bedroom": ("U3", 11.35, 4.25, 1.45, 14.1, 2.2, .85, 18), "u3-bedroom2": ("U3", 13.4, 7.75, 1.45, 11.2, 5.5, .85, 18), "u3-bath": ("U3", 13.95, 5.3, 1.5, 14.75, 7.4, .85, 16), "u3-balcony": ("U3", .4, 6.05, 1.45, 4.3, 7.2, .8, 17),
 "u2-living": ("U2", 2.9, 4.5, 1.45, 1.1, .3, .95, 19), "u2-dining": ("U2", 2.6, 4.7, 1.45, 5.0, 1.9, .9, 19), "u2-kitchen": ("U2", 5.25, 4.75, 1.5, 3.2, 7.2, 1.0, 17), "u2-bedroom2": ("U2", 8.75, 2.95, 1.45, 6.5, .4, .85, 18), "u2-bedroom": ("U2", 9.45, 3.2, 1.45, 11.3, .8, .85, 18), "u2-bath": ("U2", 9.6, 4.7, 1.5, 7.6, 5.4, .85, 15), "u2-balcony": ("U2", 5.35, 1.3, 1.45, 3.6, .1, .8, 16),
 "pu-lounge": ("PU", 7.4, 3.6, 1.45, 5.0, 7.8, .9, 18), "pu-bedroom": ("PU", 8.0, 5.0, 1.45, 10.5, 6.9, .85, 18), "pu-bath": ("PU", 10.55, 3.2, 1.5, 8.2, 2.0, .9, 17), "pu-terrace": ("PU", 11.4, 8.0, 1.6, 14.2, 2.6, .7, 19)}
HOMES = {"U3": flats.flat3(), "U2": flats.flat2(), "PU": flats.flat3upper()}; built = {}; WTOP = 2.95
for i, (n, f) in enumerate(HOMES.items()):
    o = flat_objs(f, ("ext", "int", "furn", "glass", "leaf")); g = Mod("ceil" + n); c = [(0, .02, 7.7, 7.45), (7.7, 1.56, 15.25, 8.3), (4.65, 7.45, 7.7, 8.3)] if n == "U3" else [(0, .02, 12.25, 4.45), (0, 4.45, 9.8, 5.8), (1.3, 5.8, 7.2, 7.5)] if n == "U2" else [(4.65, 3.3, 7.7, 8.3), (7.7, 1.56, 10.93, 8.3)]
    for r in c: g.box(*r, WTOP, WTOP + .1, "white")
    o["ceil"] = g.build(); built[n] = list(o.values())
dress()
E = "E:/5.3/datafiles/studiolights/world/"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); im = nt.nodes.new("ShaderNodeTexEnvironment"); im.image = bpy.data.images.load(E + "city.exr"); mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], im.inputs[0]); nt.links.new(im.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 2.6
# cameras see a plain hazy sky: the photo above only lights the room, it is not the view from the homes
sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position = 0; e[0].color = lin("#e9ddc9"); e[1].position = .55; e[1].color = lin("#8fb4d3"); m1 = e.new(.12); m1.color = lin("#d5dfe2")
b2 = nt.nodes.new("ShaderNodeBackground"); b2.inputs[1].default_value = 1.7; nt.links.new(rp.outputs[0], b2.inputs[0]); lp = nt.nodes.new("ShaderNodeLightPath"); mxs = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"], mxs.inputs[0]); nt.links.new(bg.outputs[0], mxs.inputs[1]); nt.links.new(b2.outputs[0], mxs.inputs[2]); nt.links.new(mxs.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_WORLD").inputs[0])
sun = bpy.data.lights.new("s", "SUN"); sun.energy = 5; sun.angle = .03; sun.color = (1, .86, .68); so = bpy.data.objects.new("s", sun); sc.collection.objects.link(so)
fl = bpy.data.lights.new("f", "AREA"); fl.energy = 34; fl.size = 2.2; fl.color = (1, .93, .84); fo = bpy.data.objects.new("f", fl); sc.collection.objects.link(fo); fo.visible_camera = False; fo.visible_glossy = False
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; cam.clip_start = .05
fin = q == "final"; sc.cycles.samples = 56 if fin else 10; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 7; sc.cycles.sample_clamp_indirect = 4; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.use_persistent_data = True
for n in want or V:
    wide = n.endswith("-wide"); k = n.replace("-wide", ""); h, x, y, z, X, Y, Z, L = V[k]
    for m, os_ in built.items():
        for o in os_: o.hide_render = m != h
    co.location = (x, -y, z); d = Vector((x, -y, z)) - Vector((X, -Y, Z)); d.z *= .55; co.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); cam.lens = L
    out = Vector((X - 7, -(Y - 4.5), 0)); s = {"u3-living": (-.35, -.9), "u3-balcony": (.5, -.9), "u3-kitchen": (.3, -.9), "u3-bedroom": (.9, .3), "u3-bedroom3": (.9, .25), "u3-bedroom2": (.3, -.9), "u3-bath": (.9, -.3), "pu-lounge": (.3, -.9), "pu-bedroom": (.6, -.8), "pu-bath": (.8, .3), "pu-terrace": (-.4, -.9)}.get(k, (.35, .9)); so.rotation_euler = Vector((s[0], s[1], .62)).to_track_quat("Z", "Y").to_euler()
    terr = k in ("pu-terrace", "u3-balcony", "u2-balcony"); fl.energy = 0 if terr else 34; fo.location = ((x + X) / 2, -(y + Y) / 2, 2.85); sc.view_settings.exposure = -.5 if terr else .55
    sc.render.resolution_x, sc.render.resolution_y = ((2000, 1125) if wide else (800, 500)) if fin else (640, 400); sc.render.filepath = f"{OUT}/{n}.png"; bpy.ops.render.render(write_still=True); print(n, round(time.time() - t, 1), flush=True)
