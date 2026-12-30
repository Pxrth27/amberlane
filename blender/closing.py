"""blender -b --factory-startup -P closing.py -- <outdir> <test|final>   Penthouse terrace after sunset."""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "interiors.py")).read().split("for n in want or V:")[0]; exec(src)
for h, os_ in built.items():
    for o in os_: o.hide_render = h != "PU"
nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputWorld"); b = nt.nodes.new("ShaderNodeBackground"); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements
e[0].position = 0; e[0].color = lin("#c9825a"); e[1].position = .6; e[1].color = lin("#1c2540"); m1 = e.new(.1); m1.color = lin("#a5715f"); m2 = e.new(.27); m2.color = lin("#55536c")
for a_, b_ in ((tc.outputs["Generated"], sp.inputs[0]), (sp.outputs[2], rp.inputs[0]), (rp.outputs[0], b.inputs[0]), (b.outputs[0], o.inputs[0])): nt.links.new(a_, b_)
b.inputs[1].default_value = .42; sun.energy = 0; fl.energy = 0
def light(x, y, z, p, r=.12, c=(1, .62, .32)): l = bpy.data.lights.new("p", "POINT"); l.energy = p; l.color = c; l.shadow_soft_size = r; q_ = bpy.data.objects.new("p", l); q_.location = (x, -y, z); q_.visible_camera = False; sc.collection.objects.link(q_)
light(9.3, 5.6, 2.5, 75, .3); light(8.4, 7.4, 1.4, 20); light(6, 6, 2.4, 60, .3); light(11.45, 3.2, .5, 3.5, .3); light(14.7, 2.1, .5, 9); light(14.7, 7.9, .5, 8); light(13.1, 5.2, 2.2, 10, .5); light(11.45, 7.8, .5, 4, .25)
co.location = (14.85, -2.3, 1.55); d = Vector((14.85, -2.3, 1.55)) - Vector((11.2, -6.6, 1.35)); co.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); cam.lens = 21
sc.view_settings.exposure = .35; sc.cycles.samples = 72 if fin else 16; sc.render.resolution_x, sc.render.resolution_y = (2000, 1125) if fin else (640, 360); sc.render.filepath = f"{OUT}/closing.png"; bpy.ops.render.render(write_still=True); print("closing", round(time.time() - t, 1))
