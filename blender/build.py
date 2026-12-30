"""blender -b --factory-startup -P build.py -- <step>   steps: check | export"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import flats, estate
from estate import lvl, BX, BY, G, F1, P0
def clean():
    for c in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras): [c.remove(x) for x in list(c)]
def dress():
    """Textured materials for Cycles."""
    for n, (t, c, r, me, sz, ns) in MATS.items():
        m = material(n); nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
        if t:
            i = nt.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{HERE}/tex/{t}.png", check_existing=True); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = lin(c); nt.links.new(i.outputs[0], mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
            if t.startswith("sprig"): nt.links.new(i.outputs[1], b.inputs["Alpha"]); continue
            j = nt.nodes.new("ShaderNodeTexImage"); j.image = bpy.data.images.load(f"{HERE}/tex/{t}_n.png", check_existing=True); j.image.colorspace_settings.name = "Non-Color"; k = nt.nodes.new("ShaderNodeNormalMap"); k.inputs[0].default_value = ns; nt.links.new(j.outputs[0], k.inputs[1]); nt.links.new(k.outputs[0], b.inputs["Normal"])
        if n in ("glass", "railglass", "carglass"):
            if n != "carglass":
                nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); a = nt.nodes.new("ShaderNodeBsdfTransparent"); g = nt.nodes.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = .02; f = nt.nodes.new("ShaderNodeFresnel"); f.inputs[0].default_value = 1.5; x = nt.nodes.new("ShaderNodeMixShader"); a.inputs[0].default_value = (.93, .96, .96, 1); nt.links.new(f.outputs[0], x.inputs[0]); nt.links.new(a.outputs[0], x.inputs[1]); nt.links.new(g.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0])
        if n in ("lamp", "lit", "glow"): b.inputs["Emission Color"].default_value = lin("#ffc98a"); b.inputs["Emission Strength"].default_value = {"lamp": 5, "lit": 9, "glow": 1.1}[n]
PARTS = ("ext", "int", "furn", "glass", "glow", "leaf")
def flat_objs(f, parts=PARTS, uv1=0):
    return {p: getattr(f, p).build(smooth=(p == "furn"), uv1=uv1 if p in ("ext", "int") else 0) for p in parts if getattr(f, p).f}
def inst(objs, x, y, z, sx=1, sy=1):
    out = []
    for o in objs.values(): c = bpy.data.objects.new(o.name + "_i", o.data); c.matrix_world = Matrix.Translation((x, -y, z)) @ Matrix.Diagonal((sx, sy, 1, 1)); bpy.context.scene.collection.objects.link(c); [c.modifiers.new(m.name, m.type) for m in o.modifiers]; out.append(c)
    return out
def park(objs): 
    for o in objs.values(): o.hide_render = True; o.hide_viewport = True
# level -> what stands where. A flats at (0,+-2.2); B flats at (BX, BY +-9.75) with the plan flipped
QA = [(1, 1, 2.2), (-1, 1, 2.2), (-1, -1, -2.2), (1, -1, -2.2)]
QB = [(1, 1, BY - 9.75), (1, -1, BY + 9.75), (-1, -1, BY + 9.75), (-1, 1, BY - 9.75)]
def gpu():
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA"):
        try:
            p.compute_device_type = t; p.get_devices(); ds = [d for d in p.devices if d.type == t]
            if ds:
                for d in p.devices: d.use = d.type == t
                sc.cycles.device = "GPU"; return t
        except Exception as e: print("gpu", t, e)
    return "CPU"
