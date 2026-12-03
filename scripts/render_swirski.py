"""Render a list of frames with the Swirski eyemodel scene in one Blender process. Runs only inside Blender:

    blender -b --disable-autoexec <eyemodel>/eyemodel/Swirski-EyeModel.blend --python scripts/render_swirski.py -- \
        --plan data/swirski/pilot/plan.json --out data/swirski/pilot/frames [--part k/n]

near_gaze/datasets/swirski.py writes the plan and starts this script. --part k/n renders every n-th frame from
frame k, so n processes can share one plan. The scene setup follows the repository's
eyemodel/blender_script.py.template at commit 68d9111 (MIT, Copyright (c) 2014 Lech Swirski), which the
repository runs once per frame with auto-execution on. Here the .blend loads with auto-execution off, the
scene is set up once, and every frame of the plan renders in the same process.

Coordinates are the eyemodel's: millimetres, eye centre at the origin, +X the subject's left, +Y back, +Z up.
For each frame the script writes <name>.png and then <name>.json with what Blender's own scene state says:
the direction of the eye bone after posing and the image positions of the eye centre and the pupil centre.
A frame whose .json exists is skipped, so a stopped job resumes where it stopped.
"""

import argparse
import json
import os
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

scene = bpy.context.scene
armature = bpy.data.objects["Armature Head"]
camera_obj = bpy.data.objects["Camera"]
camera = bpy.data.cameras["Camera"]
eye_bone = armature.pose.bones["def_eye.L"]
eye_bones = (eye_bone, armature.pose.bones["def_eye.R"])
pupil_bones = (armature.pose.bones["eyepulpex.L"], armature.pose.bones["eyepulpex.R"])
blink_bones = (armature.pose.bones["eyeblink.L"], armature.pose.bones["eyeblink.R"])
eye_obj = bpy.data.objects["eye.L"]

EYE_RADIUS = 12.0
SCALE = eye_bone.bone.length / EYE_RADIUS  # world units per millimetre
EYE_CENTRE = armature.matrix_world @ eye_bone.head
BONE_REST = Matrix([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
OBJECT_REST = Matrix([[-1, 0, 0], [0, 1, 0], [0, 0, -1]])


def to_world(v):
    return Vector(v) * SCALE + EYE_CENTRE


def to_mm(v):
    return (v - EYE_CENTRE) / SCALE


def look_at_mat(target, up, pos):
    z = (target - pos).normalized()
    x = up.cross(z).normalized()
    return Matrix([x, z.cross(x).normalized(), z]).transposed()


def look_at(obj, target, up, rest):
    pos = armature.matrix_world @ obj.head if isinstance(obj, bpy.types.PoseBone) else obj.location
    rot = look_at_mat(target, up, pos) @ rest
    if obj.parent:
        p = obj.parent.matrix.decompose()[1].to_matrix()
        rot = p @ rot @ p.inverted()
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = rot.to_quaternion()


def mean_radius(group_name):
    group = eye_obj.vertex_groups[group_name]
    verts = [eye_obj.matrix_local @ v.co for v in eye_obj.data.vertices if group.index in [g.group for g in v.groups]]
    centre = sum(verts, Vector()) / len(verts)
    return sum((v - centre).length for v in verts) / len(verts)


PUPIL_BASE_RADIUS = mean_radius("eyepulpex.L")


def setup(samples: int, size: int):
    for obj in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(obj)
    for bone in eye_bones:
        for c in list(bone.constraints):
            bone.constraints.remove(c)
    scene.frame_current = scene.frame_start = scene.frame_end = 0
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "BW"
    scene.render.image_settings.color_depth = "16"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.use_compositing = False
    scene.render.use_persistent_data = True
    camera.sensor_width = camera.sensor_height = 35.0
    camera.sensor_fit = "HORIZONTAL"
    camera.lens_unit = "MILLIMETERS"
    camera.dof.use_dof = False
    for node in scene.world.node_tree.nodes:
        if node.type == "BACKGROUND":
            node.inputs["Strength"].default_value = 0.0

    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == kind]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            print(f"render device: {kind} {[d.name for d in gpus]}", flush=True)
            return
    raise SystemExit("no OptiX or CUDA device found; refusing to render on the CPU")


def set_lights(lights):
    objs = sorted((o for o in bpy.data.objects if o.type == "LIGHT"), key=lambda o: o.name)
    for i in range(len(objs), len(lights)):
        data = bpy.data.lights.new(name=f"led.{i:02d}", type="SPOT")
        data.use_nodes = True
        obj = bpy.data.objects.new(name=f"led.{i:02d}", object_data=data)
        scene.collection.objects.link(obj)
        objs.append(obj)
    for obj, light in zip(objs, lights):
        obj.hide_render = False
        obj.location = to_world(light["location"])
        look_at(obj, to_world(light["target"]), Vector((0, 0, 1)), OBJECT_REST)
        obj.data.shadow_soft_size = light["size"] * SCALE
        obj.data.spot_size = light["view_angle"] * 3.141592653589793 / 180
        obj.data.spot_blend = 1.0
        obj.data.node_tree.nodes["Emission"].inputs["Strength"].default_value = light["strength"]
    for obj in objs[len(lights):]:
        obj.hide_render = True


def pixel(world_point, size):
    p = world_to_camera_view(scene, camera_obj, world_point)
    return [p.x * size, (1 - p.y) * size]


def render_frame(frame, size, out_dir, irises):
    up = Vector((0, 0, 1)) * SCALE
    for bone in eye_bones:
        look_at(bone, to_world(frame["eye_target"]), up, BONE_REST)
    for bone in blink_bones:
        bone.location[2] = frame["closedness"] * bone.constraints["Limit Location"].max_z
    scale = frame["pupil_radius"] * SCALE / PUPIL_BASE_RADIUS
    for bone in pupil_bones:
        bone.scale = Vector([scale, 1, scale])
    iris = bpy.data.images["eye texture"]
    if iris.filepath != irises[frame["iris"]]:
        iris.filepath = irises[frame["iris"]]
        iris.reload()

    camera_obj.location = to_world(frame["camera_position"])
    look_at(camera_obj, to_world(frame["camera_target"]), Vector(frame["camera_up"]), OBJECT_REST)
    camera.lens = camera.sensor_width * frame["focal_px"] / size
    set_lights(frame["lights"])
    scene.cycles.seed = frame["seed"]
    bpy.context.view_layer.update()

    png = os.path.join(out_dir, frame["name"] + ".png")
    scene.render.filepath = png + ".tmp.png"
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    seconds = time.perf_counter() - t0
    os.replace(png + ".tmp.png", png)

    head = armature.matrix_world @ eye_bone.head
    tail = armature.matrix_world @ eye_bone.tail
    record = {
        "bone_direction": list((tail - head).normalized()),
        "eye_centre_px": pixel(head, size),
        "pupil_centre_px": pixel(tail, size),
        "camera_position": list(to_mm(camera_obj.matrix_world.translation)),
        "render_s": seconds,
    }
    with open(os.path.join(out_dir, frame["name"] + ".json.tmp"), "w") as f:
        json.dump(record, f)
    os.replace(os.path.join(out_dir, frame["name"] + ".json.tmp"), os.path.join(out_dir, frame["name"] + ".json"))
    return seconds


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--part", default="0/1", help="k/n renders frames k, k+n, k+2n, ... of the plan")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    k, n = map(int, args.part.split("/"))
    with open(args.plan) as f:
        plan = json.load(f)
    os.makedirs(args.out, exist_ok=True)
    textures = os.path.join(os.path.dirname(bpy.data.filepath), "textures")
    irises = {name: os.path.join(textures, f"ireye-{name}.png") for name in ("dark", "light")}
    setup(plan["samples"], plan["image_size"])
    mine = plan["frames"][k::n]
    todo = [f for f in mine if not os.path.exists(os.path.join(args.out, f["name"] + ".json"))]
    print(f"part {k}/{n}: {len(mine) - len(todo)} frames done, {len(todo)} to render", flush=True)
    for i, frame in enumerate(todo):
        seconds = render_frame(frame, plan["image_size"], args.out, irises)
        print(f"frame {i + 1}/{len(todo)} {frame['name']} {seconds:.2f} s", flush=True)


main()
