import bpy, math, random
from mathutils import Vector

# Deterministic 5-second macro hair-growth test: 15 frames at 3 FPS.
random.seed(19)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT" if hasattr(bpy.types, "BLENDER_EEVEE_NEXT") else "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 16 if hasattr(scene, "eevee") else 16
scene.frame_start = 1
scene.frame_end = 15
scene.render.fps = 3
scene.render.resolution_x = 512
scene.render.resolution_y = 910
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
scene.render.filepath = "/github/workspace/out/blender-macro-5s.mp4"

# Softly undulating skin-like surface.
verts, faces = [], []
N = 70
for j in range(N + 1):
    y = -2.3 + 4.6 * j / N
    for i in range(N + 1):
        x = -2.3 + 4.6 * i / N
        z = 0.045 * math.sin(x * 3.1) * math.cos(y * 2.4) + 0.018 * math.sin(x * 8 + y * 3)
        verts.append((x, y, z))
for j in range(N):
    for i in range(N):
        a = j * (N + 1) + i
        faces.append((a, a + 1, a + N + 2, a + N + 1))
mesh = bpy.data.meshes.new("Soft skin surface")
mesh.from_pydata(verts, [], faces)
mesh.update()
skin = bpy.data.objects.new("Skin macro surface", mesh)
bpy.context.collection.objects.link(skin)
for p in mesh.polygons: p.use_smooth = True
mat = bpy.data.materials.new("Warm natural skin")
mat.diffuse_color = (0.55, 0.24, 0.16, 1)
mat.use_nodes = True
bs = mat.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value = (0.48, 0.19, 0.13, 1)
bs.inputs["Roughness"].default_value = 0.48
skin.data.materials.append(mat)

# Fine dark hairs, gradually extending from follicles.
hairmat = bpy.data.materials.new("Dark brown hair")
hairmat.diffuse_color = (0.035, 0.018, 0.012, 1)
hairmat.use_nodes = True
hairmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.018, 0.008, 0.004, 1)
hairmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.3

for k in range(34):
    x = random.uniform(-1.65, 1.65)
    y = random.uniform(-1.65, 1.65)
    base_z = 0.045 * math.sin(x * 3.1) * math.cos(y * 2.4) + 0.018 * math.sin(x * 8 + y * 3) + 0.018
    length = random.uniform(0.32, 0.72)
    lean = random.uniform(-0.22, 0.22)
    cu = bpy.data.curves.new("Hair strand", "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = 2
    cu.bevel_depth = 0.009
    cu.bevel_resolution = 2
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(2)
    for idx, (px, py, pz) in enumerate([
        (x, y, base_z),
        (x + lean * 0.35, y + 0.04, base_z + length * 0.48),
        (x + lean, y + 0.10, base_z + length)
    ]):
        bp = sp.bezier_points[idx]
        bp.co = (px, py, pz)
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new("Hair strand %02d" % k, cu)
    bpy.context.collection.objects.link(ob)
    cu.materials.append(hairmat)
    cu.bevel_depth = 0.001
    cu.keyframe_insert(data_path="bevel_depth", frame=1)
    cu.bevel_depth = 0.009
    cu.keyframe_insert(data_path="bevel_depth", frame=15)

# Camera and studio lighting.
bpy.ops.object.camera_add(location=(0, -4.8, 4.6))
cam = bpy.context.object
cam.name = "Macro camera"
target = Vector((0, 0, 0.05))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 58
scene.camera = cam

def area_light(name, loc, power, size, color):
    bpy.ops.object.light_add(type="AREA", location=loc)
    lamp = bpy.context.object
    lamp.name = name
    lamp.data.energy = power
    lamp.data.shape = "DISK"
    lamp.data.size = size
    lamp.data.color = color
    lamp.rotation_euler = (Vector((0, 0, 0)) - lamp.location).to_track_quat("-Z", "Y").to_euler()

area_light("Large soft key", (-3, -2, 5), 520, 4.0, (1.0, 0.78, 0.65))
area_light("Cool fill", (3, 1, 3.5), 260, 3.0, (0.72, 0.82, 1.0))
scene.world.color = (0.12, 0.12, 0.12)
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"
scene.camera.data.dof.use_dof = True
scene.camera.data.dof.focus_distance = 6.2
scene.camera.data.dof.aperture_fstop = 5.6

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath="/github/workspace/out/blender-macro-test.blend")
bpy.ops.render.render(animation=True)
