"""blender -b --factory-startup -P export.py -- <outdir> <group>   group: homes | shell | site. Bakes AO and writes GLB + JSON."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *
import kit
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; OUT, group = a[0], a[1]; os.makedirs(OUT, exist_ok=True); t = time.time(); clean(); sc = bpy.context.scene; print("GPU", gpu()); sc.cycles.device = "CPU" if os.environ.get("CPU") else sc.cycles.device      # CPU=1 when the graphics card is busy
w = bpy.data.worlds.new("w"); sc.world = w; sc.cycles.samples = 48; sc.render.bake.margin = 3; sc.render.bake.use_clear = True
try: w.light_settings.distance = 1.6
except Exception as e: print(e)
def bake_tex(o, res, name):
    img = bpy.data.images.new(name, res, res, float_buffer=False); img.colorspace_settings.name = "Non-Color"; nodes = []
    for m in o.data.materials: n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = img; m.node_tree.nodes.active = n; nodes.append((m, n))
    o.data.uv_layers.active = o.data.uv_layers["UV1"]; sel(o); bpy.ops.object.bake(type="AO", target="IMAGE_TEXTURES"); [m.node_tree.nodes.remove(n) for m, n in nodes]; o.data.uv_layers.active = o.data.uv_layers["UVMap"]
    img.filepath_raw = f"{OUT}/{name}.png"; img.file_format = "PNG"; img.save(); print("ao", name, round(time.time() - t, 1), flush=True)
def bake_vc(o):
    """Soft shading stored on the corners. It is measured a little inside and above every face: a corner itself often sits under the next piece and would read black."""
    import numpy as np
    me = o.data; nl = len(me.loops); lv = np.zeros(nl, np.int32); me.loops.foreach_get("vertex_index", lv); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[lv]; lt = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); f = np.repeat(np.arange(len(lt)), lt); N = np.zeros(len(lt) * 3, np.float32); me.polygons.foreach_get("normal", N)
    c = np.stack([np.bincount(f, co[:, k], len(lt)) for k in range(3)], 1) / lt[:, None]; P = c[f] + (co - c[f]) * .7 + N.reshape(-1, 3)[f] * .004; ls = np.concatenate([[0], np.cumsum(lt)[:-1]]); m2 = bpy.data.meshes.new("ao"); m2.from_pydata(P.tolist(), [], [tuple(range(i, i + n)) for i, n in zip(ls, lt)]); m2.materials.append(material("white")); t = bpy.data.objects.new("ao", m2); sc.collection.objects.link(t)
    q = m2.color_attributes.new("Color", "FLOAT_COLOR", "CORNER"); m2.color_attributes.active_color = q; sel(t); bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
    v = np.zeros(nl * 4, np.float32); q.data.foreach_get("color", v); v = v.reshape(-1, 4); v[:, :3] = .24 + .76 * v[:, :3]; v[:, 3] = 1; print(o.name, "shade median", round(float(np.median(v[:, 0])), 2), flush=True)
    ca = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER"); ca.data.foreach_set("color", v.reshape(-1)); me.color_attributes.active_color = ca; bpy.data.objects.remove(t)
def sel(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
def only(objs):
    for o in bpy.data.objects: o.hide_render = o not in objs
data = {}; objs_all = []; kit.LOD = 1 if group == "site" else 0; dress()
DENS = lambda n: {"cap": .2, "groove": .1, "frame": .5, "steel": .3, "lit": .1, "soil": .3}.get(n, 1.)
def do(f, res_ext=1024, res_int=1024, planes=True):
    o = {}
    for p in PARTS:
        m = getattr(f, p)
        if m.f: o[p] = m.build(smooth=(p == "furn"), uv1={"ext": res_ext, "int": res_int}.get(p, 0), packer=DENS)
    if "furn" in o and "CH" in o["furn"].data.uv_layers: o["furn"].data.uv_layers.remove(o["furn"].data.uv_layers["CH"])      # only walk.py needs the flat patterns
    solid = [v for k, v in o.items() if k in ("ext", "int", "furn")]; only(solid)
    if "ext" in o: bake_tex(o["ext"], res_ext, f"{f.name}_ext")
    if "int" in o: bake_tex(o["int"], res_int, f"{f.name}_int")
    if "furn" in o: sc.cycles.samples = 24; bake_vc(o["furn"]); sc.cycles.samples = 48
    data[f.name] = f.p.json(); objs_all.extend(o.values())
if group == "homes":
    do(flats.flat3()); do(flats.flat2()); do(flats.flat3("PL", True)); do(flats.flat3upper())
elif group == "shops":      # every shop's furniture, light version, in place on the two shop floors
    import shops
    for lv, nm in ((0, "G"), (1, "F1")):
        M = Mod(nm + "_furn")
        for n in shops.SHOPS:
            if shops.RECT[n][0] != lv: continue
            s = shops.make(n); ox, oy = s.site
            for f, m, uv, sh in zip(s.furn.f, s.furn.m, s.furn.uv, s.furn.sh):
                P = [s.furn.v[k] + Vector((ox, -oy, 0)) for k in f]
                if m == "lit" or max(p.z for p in P) > 2.45 or max((p - P[0]).length for p in P) < .035: continue          # nothing that hangs from the ceiling
                i = len(M.v); M.v += P; M.f.append(tuple(range(i, i + len(P)))); M.m.append(m); M.uv.append(uv); M.sh.append(None)
        o = M.build(smooth=True); sc.cycles.samples = 16; only([o]); bake_vc(o); objs_all.append(o); print("shops floor", nm, len(M.f), flush=True)
elif group == "shell":
    do(estate.core("CA", -7.65, 5.2, -3.2, 2.95), 512, 512); do(estate.core("CB", -7.2, 4.3, -2.8, 2.1, 1.05), 512, 512); g, f1 = estate.podium(); do(g, 2048, 1024); do(f1, 2048, 1024); do(estate.terraces(), 512); do(estate.roofA()); do(estate.roofB(False), 512); do(estate.roofB(True), 512)
else:
    estate.podium() if not estate.POOLS else None      # collects the lamp positions of the shop fronts
    s, P = estate.site(); objs_all.append(s.build())
    for n, m in {"tierA": estate.tree("tierA", 7, "tier", 1), "tierB": estate.tree("tierB", 6, "tier", 2), "round": estate.tree("round", 6.5, "round", 3), "shrub": estate.shrub("shrub"), "bloom": estate.shrub("bloom", 22, .46, .46, True, 9), "carwhite": estate.car("carwhite", "carwhite"), "carsilver": estate.car("carsilver", "carsilver"), "cardark": estate.car("cardark", "cardark"), "suv": estate.car("suv", "carsilver", True)}.items(): objs_all.append(m.build(smooth=n.startswith("car") or n == "suv"))
    m, gr, L, tr = estate.city(); objs_all += [m.build(), gr.build()]; R = lambda l: [[round(v, 2) for v in q] for q in l]; P["citytree"] = tr; data = {"place": {k: R(v) for k, v in P.items()}, "blocks": R(L), "levels": [round(lvl(i), 3) for i in range(12)], "B": [BX, BY], "H": H}
json.dump(data, open(f"{OUT}/{group}.json", "w"), separators=(",", ":"))
bpy.ops.object.select_all(action="DESELECT")
for o in objs_all: o.hide_render = False; o.select_set(True)
props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys(); kw = dict(filepath=f"{OUT}/{group}.glb", export_format="GLB", use_selection=True, export_apply=True, export_yup=True, export_animations=False, export_skins=False, export_morph=False, export_cameras=False, export_lights=False, export_image_format="NONE")
if "export_vertex_color" in props: kw["export_vertex_color"] = "ACTIVE"
if "export_all_vertex_colors" in props: kw["export_all_vertex_colors"] = False
if group == "homes":        # furnished interiors go in a file of their own, loaded after the building is on screen
    inner = [o for o in objs_all if o.name.endswith(("_int", "_furn"))]; [o.select_set(o in inner) for o in objs_all]; bpy.ops.export_scene.gltf(**{**kw, "filepath": f"{OUT}/rooms.glb"}); [o.select_set(o not in inner) for o in objs_all]
bpy.ops.export_scene.gltf(**kw); print("exported", group, round(time.time() - t, 1), os.path.getsize(f"{OUT}/{group}.glb") // 1024, "KB")
