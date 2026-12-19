import bpy, math, random, os
from mathutils import Vector

# Adult male underarm grooming macro scene — 5 seconds at 60 FPS (300 frames).
random.seed(42)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE"
scene.eevee.taa_render_samples=16
scene.frame_start=1
scene.frame_end=300
scene.render.fps=60
scene.render.fps_base=1.0
scene.render.resolution_x=1080
scene.render.resolution_y=1920
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGBA"
os.makedirs("out/frames",exist_ok=True)
scene.render.filepath=os.path.abspath("out/frames/frame_")

def material(name,color,rough=0.48,metal=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metal
    return m

skin=material("Warm natural adult skin",(0.57,0.29,0.22),0.52)
skin_shadow=material("Natural crease shadow",(0.30,0.105,0.075),0.7)
hairmat=material("Dark individual underarm hairs",(0.012,0.006,0.004),0.32)
steel=material("Brushed stainless steel",(0.48,0.55,0.58),0.22,0.82)
black=material("Matte black scissor handles",(0.012,0.016,0.018),0.25)
white=material("Soft studio backdrop",(0.32,0.58,0.53),0.8)

def uv(name,loc,scale,mat,rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    if rot: o.rotation_euler=rot
    bpy.ops.object.shade_smooth(); o.data.materials.append(mat)
    return o

def bevel_cube(name,loc,scale,mat,bevel=0.08,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    if rot: o.rotation_euler=rot
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    mod=o.modifiers.new("Soft rounded edges","BEVEL"); mod.width=bevel; mod.segments=4
    o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o

def tube(name,points,mat,radius=0.01):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions="3D"; cu.resolution_u=12
    cu.bevel_depth=radius; cu.bevel_resolution=3
    sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(points)-1)
    for i,p in enumerate(points):
        bp=sp.bezier_points[i]; bp.co=p; bp.handle_left_type="AUTO"; bp.handle_right_type="AUTO"
    ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob); cu.materials.append(mat)
    return ob

# Close-up male torso and raised arm, framing the armpit.
torso=uv("Adult male upper torso",(0.0,0.45,-0.35),(1.65,0.72,2.25),skin,(0,0,math.radians(-7)))
arm=uv("Raised upper arm",(1.12,0.35,1.18),(0.66,0.67,1.95),skin,(0,math.radians(-18),math.radians(-24)))
shoulder=uv("Shoulder",(0.55,0.36,1.55),(0.88,0.70,0.88),skin,(0,0,math.radians(-20)))
# Subtle armpit fold/crease under the arm.
tube("Underarm natural fold",[(-0.18,-0.30,0.55),(0.22,-0.37,0.40),(0.64,-0.32,0.48),(0.96,-0.20,0.72)],skin_shadow,0.018)

# Dense but individually visible dark hairs, rooted in the underarm hollow.
for k in range(1000):
    x=random.uniform(-0.18,0.88)
    z=random.uniform(0.30,0.95)
    y=-0.34+random.uniform(-0.035,0.025)
    length=random.uniform(0.20,0.68)
    lean=random.uniform(-0.38,0.38)
    curl=random.uniform(-0.12,0.12)
    ob=tube("Underarm hair %03d"%k,[(x,y,z),(x+lean*0.45,y-0.025,z-length*0.48),(x+lean,y-0.04,z-length)],hairmat,random.uniform(0.004,0.008))
    # Real visible trim: animate each strand's curve thickness to zero in
    # small batches as the scissors pass through it. Curve bevel_depth is render-visible.
    cut_frame=random.randint(45,255)
    ob.data.bevel_depth=ob.data.bevel_depth
    ob.data.keyframe_insert(data_path="bevel_depth",frame=1)
    ob.data.bevel_depth=0.0
    ob.data.keyframe_insert(data_path="bevel_depth",frame=cut_frame)

# Scissors: two slim metal blades, pivot and black finger loops, placed in foreground.
pivot=(0.43,-1.02,-0.08)
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.075,depth=0.12,location=pivot,rotation=(math.pi/2,0,0))
pin=bpy.context.object; pin.name="Scissor pivot"; pin.data.materials.append(steel)
blade_a=bevel_cube("Upper steel blade",(0.28,-1.03,0.43),(0.105,0.055,0.95),steel,0.025, (0,math.radians(-10),math.radians(-8)))
blade_b=bevel_cube("Lower steel blade",(0.58,-1.00,0.42),(0.105,0.055,0.95),steel,0.025, (0,math.radians(10),math.radians(8)))
# Finger rings below the pivot.
for name,loc in [("Left handle ring",(0.10,-1.02,-0.73)),("Right handle ring",(0.78,-1.02,-0.73))]:
    bpy.ops.mesh.primitive_torus_add(major_radius=0.27,minor_radius=0.065,major_segments=48,minor_segments=12,location=loc,rotation=(math.pi/2,0,0))
    ring=bpy.context.object; ring.name=name; ring.data.materials.append(black)
# Short handles connecting rings to the pivot.
tube("Left scissor shank",[(0.28,-1.02,-0.48),(0.34,-1.02,-0.22),(0.40,-1.02,-0.08)],black,0.055)
tube("Right scissor shank",[(0.60,-1.02,-0.48),(0.54,-1.02,-0.22),(0.46,-1.02,-0.08)],black,0.055)

# Parent both blades to separate pivots at the same hinge so the tips
# visibly open/close around the actual scissor joint, not around their own centers.
def hinge_parent(blade, name):
    hinge=bpy.data.objects.new(name,None)
    bpy.context.collection.objects.link(hinge)
    hinge.location=pivot
    bpy.context.view_layer.update()
    blade.parent=hinge
    blade.matrix_parent_inverse=hinge.matrix_world.inverted()
    return hinge

hinge_a=hinge_parent(blade_a,"Animated upper blade hinge")
hinge_b=hinge_parent(blade_b,"Animated lower blade hinge")
# Repeated, clearly visible snipping cycles over all 14 rendered frames.
for frame in range(1,301,5):
    # Smooth repeated scissor snips, 12-frame cycle.
    phase=((frame-1)%12)/12.0
    opening=0.04+0.38*(0.5-0.5*math.cos(2*math.pi*phase))
    hinge_a.rotation_euler.z=opening
    hinge_a.keyframe_insert(data_path="rotation_euler",frame=frame)
    hinge_b.rotation_euler.z=-opening
    hinge_b.keyframe_insert(data_path="rotation_euler",frame=frame)
for obj in [hinge_a,hinge_b]:
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation='BEZIER'

# Camera, soft key and cool fill to echo the supplied reference.
bpy.ops.object.camera_add(location=(0.30,-7.7,1.10))
cam=bpy.context.object; cam.name="Underarm macro camera"
target=Vector((0.38,-0.15,0.18))
cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.lens=62; scene.camera=cam
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=7.2; cam.data.dof.aperture_fstop=5.0

def area(name,loc,power,size,color):
    bpy.ops.object.light_add(type="AREA",location=loc)
    l=bpy.context.object; l.name=name; l.data.energy=power; l.data.shape="DISK"; l.data.size=size; l.data.color=color
    l.rotation_euler=(Vector((0,0,0))-l.location).to_track_quat("-Z","Y").to_euler()
area("Warm softbox",(-3,-4,5),650,4.5,(1.0,0.78,0.68))
area("Cool side fill",(3,1,3),420,3.5,(0.68,0.88,1.0))
area("Front detail light",(0,-4,0),180,2.5,(1.0,0.92,0.84))
scene.world.color=(0.18,0.18,0.18)
scene.view_settings.view_transform="Standard"
scene.view_settings.look="Medium High Contrast"
scene.camera.data.lens=62
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("out/blender-macro-test.blend"))
bpy.ops.render.render(animation=True)
