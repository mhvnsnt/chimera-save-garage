# Blender batch side of render_body_options.py: import baseline baked GLBs ONCE
# (same import/tint/lighting/Eevee setup as render_preview.py), then per variant
# swap in vertex-baked positions/normals from an .npz and render its views.
# Fixed camera framed on baseline for all variants (size differences comparable).
# Armature modifiers are removed: vertices are already baked, rest armature is
# identity (validated against render_preview.py baseline render).
import bpy, json, os, sys
import numpy as np
from mathutils import Vector

batch_path, out = sys.argv[sys.argv.index("--") + 1:][:2]
batch = json.load(open(batch_path))
data = np.load(batch["npz"])
pos_all, nor_all = data["pos"], data["nor"]          # (variants, verts, 3) glTF coords
ranges = batch["ranges"]                              # [{label, start, count} per prim]

bpy.ops.wm.read_factory_settings(use_empty=True)
base_arm = None
objects_by_label = {}
for entry in batch["files"]:
    label, path, tint = entry["label"], entry["path"], entry.get("tint")
    before = set(bpy.data.objects)
    before_img = set(bpy.data.images)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    # memory: baked verts need no vertex groups; cap textures at 1024
    # (model is ~250px wide in a 640 render) to survive parallel-lane OOM.
    for o in new:
        if o.type == "MESH":
            o.vertex_groups.clear()
    for img in bpy.data.images:
        if img not in before_img and max(img.size) > 1024:
            s = 1024 / max(img.size)
            img.scale(max(1, int(img.size[0] * s)), max(1, int(img.size[1] * s)))
    arms = [o for o in new if o.type == "ARMATURE"]
    if label == "base" and arms:
        base_arm = arms[0]
    meshes = []
    for o in new:
        if o.type == "MESH":
            for mod in list(o.modifiers):
                if mod.type == "ARMATURE":
                    o.modifiers.remove(mod)  # baked verts; rest armature = identity
            o.parent = None
            meshes.append(o)
    for arm in arms:
        if arm is not base_arm:
            bpy.data.objects.remove(arm, do_unlink=True)
    objects_by_label[label] = meshes
    if tint:
        rgb = tuple((c / 255.0) ** 2.2 for c in tint) + (1.0,)
        for o in meshes:
            for slot in o.material_slots:
                if not slot.material or not slot.material.use_nodes: continue
                slot.material = slot.material.copy()
                nt = slot.material.node_tree
                for node in nt.nodes:
                    if node.type == "BSDF_PRINCIPLED":
                        bc = node.inputs["Base Color"]
                        if bc.links:
                            mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = "MULTIPLY"
                            mix.inputs[0].default_value = 1.0
                            mix.inputs[2].default_value = rgb
                            nt.links.new(bc.links[0].from_socket, mix.inputs[1])
                            nt.links.new(mix.outputs[0], bc)
                        else:
                            bc.default_value = rgb

if base_arm is not None:
    bpy.data.objects.remove(base_arm, do_unlink=True)  # baked; free memory
for o in bpy.data.objects:
    if o.type == "MESH" and o.data.polygons:
        for poly in o.data.polygons: poly.use_smooth = True
        try: o.data.free_normals_split()
        except Exception: pass

# ---- map npz prim ranges to Blender mesh objects, detect axis transform ----
# Candidate glTF->Blender-local transforms, validated against baseline coords.
CANDIDATES = {
    "identity": lambda a: a,
    "x,-z,y": lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1),
    "x,z,-y": lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1),
    "-x,-z,y": lambda a: np.stack([-a[:, 0], -a[:, 2], a[:, 1]], 1),
}
base_idx = batch["baseline_index"]
# group ranges by label in order
from collections import OrderedDict
by_label = OrderedDict()
for r in ranges:
    by_label.setdefault(r["label"], []).append(r)

slots = []  # (object, start, count, transform_name)
import re
for label, prim_ranges in by_label.items():
    # exclude armature bone-shape helpers (Icosphere, no material)
    objs = [o for o in objects_by_label.get(label, [])
            if o.material_slots and o.name != "Icosphere"]
    print("MAP", label, "objects", [(o.name, len(o.data.vertices)) for o in objs],
          "prims", [(r.get("node"), r["count"]) for r in prim_ranges])
    used_objs = set()
    pairs = []
    for r in prim_ranges:
        match = None
        for o in objs:
            if id(o) in used_objs: continue
            if re.sub(r"\.\d+$", "", o.name) == r.get("node") and len(o.data.vertices) == r["count"]:
                match = o; break
        if match is None:  # fallback: any unused object with matching count
            for o in objs:
                if id(o) not in used_objs and len(o.data.vertices) == r["count"]:
                    match = o; break
        if match is None:
            raise SystemExit(f"MAP FAIL {label} node {r.get('node')} count {r['count']}")
        used_objs.add(id(match)); pairs.append((match, r))
    for obj, r in pairs:
        start, count = r["start"], r["count"]
        if count == 0: continue  # zero-vertex prim (Jason base)
        cur = np.empty(count * 3, dtype=np.float32)
        obj.data.vertices.foreach_get("co", cur)
        cur = cur.reshape(count, 3).astype(np.float64)
        ref = pos_all[base_idx, start:start + count].astype(np.float64)
        best = None
        for name, fn in CANDIDATES.items():
            err = np.abs(fn(ref) - cur).max()
            if best is None or err < best[1]: best = (name, err)
        print("MAP", label, obj.name, "transform", best[0], "maxerr", float(best[1]))
        if best[1] > 0.05:
            raise SystemExit(f"MAP FAIL {label} {obj.name}: best {best}")
        # Importer skin-correction (bind != rest for some BM_ bones, e.g.
        # BM_Stomach bustier <=6mm, cargos <=24mm) shifts mesh-local coords,
        # but render_preview.py's rest armature modifier maps them back to the
        # baked GLB positions. Batch removes the modifier, so final coords =
        # baked positions exactly; offset is NOT preserved.
        offset = np.zeros_like(cur)
        slots.append((obj, start, count, best[0], offset))

# ---- framing from baseline bounds (same math as render_preview.py) ----
mins, maxs = Vector((1e9,) * 3), Vector((-1e9,) * 3)
bpy.context.view_layer.update()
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
# render_preview.py leaves Eevee TAA at 64 samples (64x scene renders, minutes
# per view on software GL under load). 4 samples = same lighting/camera/materials,
# AA only; hair ribbons widened x2.2 in render_body_options.py so strands still
# read (8 samples unwidened made hair vanish). Shadow cube 256. Deviation noted.
scene.eevee.taa_render_samples = 4
scene.eevee.shadow_cube_size = '256'
scene.render.resolution_x = scene.render.resolution_y = int(os.environ.get("SG_RES", "640"))
scene.render.film_transparent = False
world = bpy.data.worlds.new("W"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.16, 0.16, 0.18, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.2

def light(name, loc, energy):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.shape = "DISK"; d.size = 3
    d.use_shadow = False  # shadow-cube scene re-renders dominate software-GL cost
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
    "face": (Vector((center.x, center.y - height * 0.55, center.z + height * 0.41)),
             Vector((center.x, center.y, center.z + height * 0.41))),
}

for variant in batch["variants"]:
    vi = variant.get("array_index", batch["variants"].index(variant))
    todo = [v for v in variant["views"]
            if not os.path.exists(os.path.join(out, f"{variant['id']}_{v}.png"))]
    if not todo:
        print("SKIP", variant["id"]); continue
    for obj, start, count, tname, offset in slots:
        fn = CANDIDATES[tname]
        co = (fn(pos_all[vi, start:start + count].astype(np.float64)) + offset).astype(np.float32)
        obj.data.vertices.foreach_set("co", co.reshape(-1))
        no = fn(nor_all[vi, start:start + count].astype(np.float64))
        no = no / np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)
        try:
            obj.data.normals_split_custom_set_from_vertices(no.astype(np.float32).tolist())
        except Exception as e:
            print("NORMSPLIT FAIL", obj.name, e)
        obj.data.update()
    bpy.context.view_layer.update()
    for name in todo:
        loc, look = views[name]
        cam.location = loc
        cam.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out, f"{variant['id']}_{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", scene.render.filepath, flush=True)
print("BATCH DONE")
