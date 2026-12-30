"""Holo earth turntable: blender -b -P globe_blender.py -- <texture> <outdir> <frames> <res> [single]"""
import bpy, math, sys
argv = sys.argv[sys.argv.index("--") + 1:]
tex, outdir, frames, res = argv[0], argv[1], int(argv[2]), int(argv[3])
single = len(argv) > 4
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 12
sc.cycles.use_denoising = False
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = res
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
sc.frame_start, sc.frame_end = 1, frames

# globe
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1.0)
earth = bpy.context.active_object
bpy.ops.object.shade_smooth()
mat = bpy.data.materials.new("holo"); mat.use_nodes = True
nt = mat.node_tree; n = nt.nodes; l = nt.links
for x in list(n): n.remove(x)
out = n.new("ShaderNodeOutputMaterial")
img = n.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(tex); img.interpolation = "Cubic"
lw = n.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
pw = n.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
dark = n.new("ShaderNodeMath"); dark.operation = "MULTIPLY_ADD"; dark.inputs[1].default_value = -0.35; dark.inputs[2].default_value = 1.0
base = n.new("ShaderNodeMixRGB"); base.blend_type = "MULTIPLY"; base.inputs["Fac"].default_value = 1.0
rim = n.new("ShaderNodeMixRGB"); rim.blend_type = "ADD"
rim.inputs["Color2"].default_value = (0.35, 0.85, 1.0, 1.0)
em = n.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.15
l.new(lw.outputs["Facing"], pw.inputs[0])
l.new(lw.outputs["Facing"], dark.inputs[0])
l.new(img.outputs["Color"], base.inputs["Color1"])
l.new(dark.outputs[0], base.inputs["Color2"])
l.new(base.outputs["Color"], rim.inputs["Color1"])
l.new(pw.outputs[0], rim.inputs["Fac"])
l.new(rim.outputs["Color"], em.inputs["Color"])
l.new(em.outputs["Emission"], out.inputs["Surface"])
earth.data.materials.append(mat)

# tilt rig: lean the spin axis 23.4 deg on screen, and view slightly from above
rig = bpy.data.objects.new("rig", None); sc.collection.objects.link(rig)
rig.rotation_euler = (math.radians(14), math.radians(23.4), 0)  # X: toward camera, Y: axial lean
earth.parent = rig
earth.rotation_euler = (0, 0, 0)
earth.keyframe_insert("rotation_euler", index=2, frame=1)
earth.rotation_euler[2] = math.radians(360)
earth.keyframe_insert("rotation_euler", index=2, frame=frames + 1)
for fc in earth.animation_data.action.layers[0].strips[0].channelbag(earth.animation_data.action.slots[0]).fcurves if hasattr(earth.animation_data.action, "layers") and earth.animation_data.action.layers else earth.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

cam_data = bpy.data.cameras.new("cam"); cam_data.type = "ORTHO"; cam_data.ortho_scale = 2.06
cam = bpy.data.objects.new("cam", cam_data); sc.collection.objects.link(cam)
cam.location = (0, -10, 0); cam.rotation_euler = (math.radians(90), 0, 0)
sc.camera = cam

if single:
    sc.frame_set(1); sc.render.filepath = outdir + "/test.png"; bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = outdir + "/f_"; bpy.ops.render.render(animation=True)
