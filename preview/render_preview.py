# Blender side of preview.py: assemble base + hair + garment/mask GLBs on the
# base skeleton (vertex groups bind by bone name), render front/back/side/face.
import bpy, json, math, os, sys
from mathutils import Vector

spec_path, out = sys.argv[sys.argv.index("--") + 1:][:2]
spec = json.load(open(spec_path))

bpy.ops.wm.read_factory_settings(use_empty=True)
base_arm = None
for label, path in spec["files"]:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    arms = [o for o in new if o.type == "ARMATURE"]
    if label == "base" and arms:
        base_arm = arms[0]
    for o in new:
        if o.type == "MESH":
            for mod in o.modifiers:
                if mod.type == "ARMATURE" and base_arm is not None:
                    mod.object = base_arm
            o.parent = None
    for arm in arms:
        if arm is not base_arm:
            bpy.data.objects.remove(arm, do_unlink=True)

# frame on meshes
mins, maxs = Vector((1e9,) * 3), Vector((-1e9,) * 3)
for o in bpy.data.objects:
    if o.type == "MESH":
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mins = Vector(map(min, mins, w)); maxs = Vector(map(max, maxs, w))
center = (mins + maxs) / 2
height = maxs.z - mins.z
print("BOUNDS", tuple(mins), tuple(maxs), "height", height)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = scene.render.resolution_y = 900
scene.render.film_transparent = False
world = bpy.data.worlds.new("W"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.16, 0.16, 0.18, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.2

def light(name, loc, energy):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.shape = "DISK"; d.size = 3
    o = bpy.data.objects.new(name, d); scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(center) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
light("key", (center.x + 2.5, center.y - 3.5, center.z + 2), 900)
light("fill", (center.x - 3, center.y - 2, center.z + 0.5), 350)
light("rim", (center.x, center.y + 3.5, center.z + 2.5), 700)

cam_data = bpy.data.cameras.new("cam"); cam_data.lens = 55
cam = bpy.data.objects.new("cam", cam_data); scene.collection.objects.link(cam)
scene.camera = cam
dist = height * 2.1
views = {
    "front": (center + Vector((0, -dist, 0)), center),
    "back": (center + Vector((0, dist, 0)), center),
    "side": (center + Vector((dist, 0, 0)), center),
    "face": (Vector((center.x, center.y - height * 0.55, maxs.z - height * 0.09)),
             Vector((center.x, center.y, maxs.z - height * 0.09))),
}
for name, (loc, look) in views.items():
    cam.location = loc
    cam.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(out, f"{spec['char']}_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", scene.render.filepath)
