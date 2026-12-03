"""Render the frames of one MPFB head in one Blender process. Runs only inside Blender:

    BLENDER_USER_RESOURCES=/data/near-gaze/tools/mpfb/blender-user blender -b --disable-autoexec \
        --python scripts/render_mpfb.py -- --plan data/mpfb/<set>/plan.json --out data/mpfb/<set>/frames --head 3

near_gaze/datasets/mpfb.py writes the plan and starts this script once per head. scripts/setup_mpfb.sh installs
MPFB 2.0.18 and the CC0 MakeHuman system assets.

The head comes from MPFB's own randomizer with the head's seed: phenotype, detail targets, skin, eyebrows,
eyelashes, and iris texture. The script then changes it in five ways, each fixed by the plan:
  - The lids turn about the eye's rotation centre by each frame's upper and lower angles (`lid_rig`), which the plan
    ties to the gaze pitch. The eyelashes turn with their lid.
  - Everything within 18 mm of the left eye's rotation centre shrinks by the head's eye scale, fading out by 36 mm.
    MPFB's eye is about 1.2 times a human eye (cornea apex 16.4 mm, iris 13.8 mm across). A head with its own
    `iris_diameter_mm` takes the scale that gives its iris that width instead.
  - The left eye becomes its own object, turned about its rotation centre. A frame with `eye_offset_mm` and
    `lid_pivot_mm` moves the eye by that offset and turns the lids about that pivot, which together turn the eye up
    and down about a second centre in front of the first (near_gaze.datasets.mpfb.eye_offset).
  - The lashes shorten by the head's lash length (`shorten_lashes`).
  - Every material becomes an infrared one (see `ir_materials`).

Coordinates: MPFB's world is metres with +X the subject's left, +Y back, +Z up, which are the axes of the Swirski
renderer frame. Plan positions are millimetres from the left eye's rotation centre. For each frame the script writes
<name>.png and then <name>.json with Blender's own record: the posed eye's optical axis and the image positions of
the eye centre and the pupil centre. A frame whose .json exists is skipped, so a stopped job resumes.
"""

import argparse
import json
import math
import os
import random
import sys
import time

import addon_utils
import bmesh
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import (  # noqa: E402
    AssetService, RandomizationService,
)
from bl_ext.user_default.mpfb.entities.clothes.mhclo import Mhclo  # noqa: E402
from bl_ext.user_default.mpfb.ui.new_human.randomize import characterbuilder  # noqa: E402

MM = 0.001  # world units per millimetre
SWIRSKI_MM = 0.01111929  # world units per millimetre in the Swirski scene, whose LED strengths the plan copies
OBJECT_REST = Matrix([[-1, 0, 0], [0, 1, 0], [0, 0, -1]])
WARP_MM = (18.0, 36.0)
CC0_LINE = "This asset was explicitly released as CC0"


def build_human(seed: int, eye_details: tuple[int, int]):
    """MPFB's randomizer with the head's seed. Adults only, no hair, teeth, tongue, or clothes."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    spec = RandomizationService.get_default_phenotype_spec()
    spec["phenotype"]["attributes"]["age"]["allowed"] = ["young", "middleage", "old"]
    spec["creation"] = {"rig": "NONE", "scale_factor": "METER", "add_subdiv_modifier": True, "subdiv_render_levels": 1,
                        "mask_helpers": True, "detailed_helpers": True, "extra_vertex_groups": True}
    spec["assets"]["eyes"] = {"mode": "HIGHPOLY", "material_type": "MAKESKIN", "randomize_alt_materials": True}
    spec["assets"]["skin"]["exclude"] = "special_suit,toon"
    for kind in ("hair", "teeth", "tongue"):
        spec["assets"][kind]["enabled"] = False
    for slot in spec["assets"]["clothes"]:
        spec["assets"]["clothes"][slot]["enabled"] = False
    discovery = characterbuilder.build_discovery_context()
    spec["details"] = RandomizationService.get_default_detail_spec(list(discovery["detail_sections"]))
    spec["details"]["sections"]["eyes"]["min"], spec["details"]["sections"]["eyes"]["max"] = eye_details
    rng = random.Random(seed)
    macro = RandomizationService.randomize_macro_info_dict(spec, rng)
    body = characterbuilder.build_character(spec, macro, rng, lambda *a: print("mpfb:", *a, flush=True), discovery)
    parts = {"body": body}
    for obj in bpy.data.objects:
        for kind in ("high-poly", "eyelashes", "eyebrow"):
            if obj.type == "MESH" and kind in obj.name:
                parts[kind] = obj
    return parts, macro


def asset_licenses(parts) -> dict:
    """Every asset file the head uses, with its own CC0 line. Refuses a file without one."""
    files = {}
    for kind in ("high-poly", "eyelashes", "eyebrow"):
        name = parts[kind].name.split(".", 1)[1]
        files[kind] = AssetService.find_asset_absolute_path(f"{name}/{name}.mhclo", "eyes" if kind == "high-poly" else
                                                            ("eyelashes" if kind == "eyelashes" else "eyebrows"))
    for kind in ("body", "high-poly", "eyelashes", "eyebrow"):
        for node in parts[kind].active_material.node_tree.nodes:
            if node.type == "TEX_IMAGE" and node.image:
                folder = os.path.dirname(bpy.path.abspath(node.image.filepath))
                for f in os.listdir(folder):
                    if f.endswith(".mhmat") and (kind != "high-poly" or
                                                 os.path.basename(node.image.filepath).startswith(f[:-6] + "_")):
                        files[kind + " material"] = os.path.join(folder, f)
    out = {}
    for kind, path in files.items():
        with open(path, encoding="utf-8", errors="replace") as f:
            line = next((line.strip("# \n") for line in f if CC0_LINE in line), None)
        if line is None:
            raise SystemExit(f"{path} carries no CC0 line; refusing to render it")
        out[kind] = {"path": path, "license": line}
    return out


def linear_pixels(image) -> np.ndarray:
    """An image's pixels [h, w, 4] as the shader reads them: an 8-bit sRGB texture decoded to linear values."""
    w, h = image.size
    px = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    if image.colorspace_settings.name == "sRGB" and not image.is_float:
        rgb = px[..., :3]
        px[..., :3] = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    return px


def vertex_group_centre(obj, group: str) -> Vector:
    index = obj.vertex_groups[group].index
    co = [obj.data.vertices[v.index].co for v in obj.data.vertices if any(g.group == index for g in v.groups)]
    return obj.matrix_world @ (sum(co, Vector()) / len(co))


def bake_shape_keys(obj) -> None:
    if obj.data.shape_keys:
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.shape_key_remove(all=True, apply_mix=True)


def _smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _world(obj) -> np.ndarray:
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    m = np.array(obj.matrix_world)
    return co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def lid_rig(parts, centre: Vector, eye_radius_mm: float) -> dict:
    """Per-vertex lid weights. A frame turns the lids about the eye's rotation centre, about the head's left axis, by
    its own upper and lower angles (`set_lids`). A vertex turned about the centre keeps its distance from it, so a
    lid that turns with the eye slides over the eyeball and never cuts it.

    Weights, from the vertex's place around the eye centre (head frame, rest pose): full on the lid skin from 0.5 mm
    inside to 2.5 mm outside the eyeball's sphere, none from 2.5 mm inside or 8 mm outside; full within 5 mm of the
    eye's vertical midline, none from 12 mm, so the eye corners stay; none behind the eye centre. Above 4 degrees
    below the eye centre's horizontal the vertex belongs to the upper lid, below 12 degrees to the lower lid, blended
    between. The lashes sit on MPFB's lash helper
    vertices (their .mhclo binds each lash vertex to body vertices), so each lash vertex takes the weights of the
    body vertices it is bound to, and the lashes turn with their lid."""
    body, lashes = parts["body"], parts["eyelashes"]
    c = np.array(centre)
    rest = _world(body)
    rel = (rest - c) / MM
    x, fwd, up = rel[:, 0], -rel[:, 1], rel[:, 2]
    d = np.linalg.norm(rel, axis=1)
    elevation = np.degrees(np.arctan2(up, np.maximum(fwd, 1e-6)))
    # Lid tissue inside the eyeball's sphere (the lid's inner sheet, which runs back behind the eye) stays put: turned,
    # it would swing out in front of the eye.
    radial = _smooth(d, eye_radius_mm - 2.5, eye_radius_mm - 0.5) * (1.0 - _smooth(d, eye_radius_mm + 2.5, eye_radius_mm + 8.0))
    lash_groups = {g.index: g.name for g in body.vertex_groups if g.name.startswith("helper-l-eyelashes")}
    on_lash = np.zeros(len(d), bool)
    for v in body.data.vertices:
        if any(g.group in lash_groups and g.weight > 0.5 for g in v.groups):
            on_lash[v.index] = True
    radial[on_lash] = 1.0
    weight = radial * (1.0 - _smooth(np.abs(x), 5.0, 12.0)) * _smooth(fwd / np.maximum(d, 1e-6), 0.0, 0.3)
    upper = _smooth(elevation, -12.0, -4.0)
    for g in body.vertex_groups:  # MPFB's lash helpers: -1 carries the lower lashes, -2 the upper
        if g.name in ("helper-l-eyelashes-1", "helper-l-eyelashes-2"):
            for v in body.data.vertices:
                if any(e.group == g.index and e.weight > 0.5 for e in v.groups):
                    upper[v.index] = float(g.name.endswith("-2"))

    name = lashes.name.split(".", 1)[1]
    mhclo = Mhclo()
    mhclo.load(AssetService.find_asset_absolute_path(f"{name}/{name}.mhclo", "eyelashes"))
    bind = [mhclo.verts[i] for i in range(len(lashes.data.vertices))]
    lash_w = np.array([sum(w * weight[v] for v, w in zip(b["verts"], b["weights"])) for b in bind])
    lash_up = np.array([sum(w * upper[v] for v, w in zip(b["verts"], b["weights"])) for b in bind])
    for obj in (body, lashes):
        obj.shape_key_add(name="Basis")
        obj.shape_key_add(name="lids").value = 1.0
    return {"centre": c, "body": (rest, weight * upper, weight * (1.0 - upper)),
            "eyelashes": (_world(lashes), lash_w * lash_up, lash_w * (1.0 - lash_up))}


def shorten_lashes(lashes, centre: Vector, length: float) -> None:
    """Shorten the lashes to `length` of their length. MPFB's lashes are long false-lash cards: one quad ribbon per lid,
    its long side along the lid. The root row is the long boundary side nearest the eye centre, and each vertex moves
    toward the root vertex of its own column (the root vertex nearest it along the ribbon's edges)."""
    c = np.array(centre)
    world = _world(lashes)
    d = np.linalg.norm(world - c, axis=1)
    new = world.copy()
    mesh = bmesh.new()
    mesh.from_mesh(lashes.data)
    boundary = {e.index for e in mesh.edges if len(e.link_faces) == 1}
    seen = set()
    for v0 in mesh.verts:
        if v0.index in seen:
            continue
        part, stack = [], [v0]
        seen.add(v0.index)
        while stack:
            u = stack.pop()
            part.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w.index not in seen:
                    seen.add(w.index)
                    stack.append(w)
        sides = []
        for corner in (v for v in part if len(v.link_edges) == 2):
            for edge in corner.link_edges:
                side, v = [corner], edge.other_vert(corner)
                while True:
                    side.append(v)
                    if len(v.link_edges) == 2:
                        break
                    edge = next(x for x in v.link_edges if x.index in boundary and x is not edge)
                    v = edge.other_vert(v)
                sides.append(side)
        longest = max(len(side) for side in sides)
        root = min((side for side in sides if len(side) == longest), key=lambda side: d[[v.index for v in side]].mean())
        owner = {v.index: v.index for v in root}
        frontier = list(root)
        while frontier:
            step = []
            for v in frontier:
                for e in v.link_edges:
                    w = e.other_vert(v)
                    if w.index not in owner:
                        owner[w.index] = owner[v.index]
                        step.append(w)
            frontier = step
        for i, r in owner.items():
            new[i] = world[r] + length * (world[i] - world[r])
    mesh.free()
    m = np.array(lashes.matrix_world.inverted())
    lashes.data.vertices.foreach_set("co", (new @ m[:3, :3].T + m[:3, 3]).ravel())
    lashes.data.update()


def set_lids(parts, rig: dict, upper_deg: float, lower_deg: float, pivot_mm=(0.0, 0.0, 0.0)) -> None:
    """Turn the lids by their angles, positive up, through each object's "lids" shape key, about the eye's centre
    moved by `pivot_mm`: the centre the eye turns up and down about."""
    c = rig["centre"] + np.array(pivot_mm) * MM
    for kind in ("body", "eyelashes"):
        obj = parts[kind]
        rest, w_up, w_lo = rig[kind]
        t = np.radians(w_up * upper_deg + w_lo * lower_deg)
        rel = rest - c
        # Forward is -Y: a turn up by t takes (y, z) to (y cos t + z sin t, -y sin t + z cos t).
        y = rel[:, 1] * np.cos(t) + rel[:, 2] * np.sin(t)
        z = -rel[:, 1] * np.sin(t) + rel[:, 2] * np.cos(t)
        world = c + np.stack([rel[:, 0], y, z], 1)
        m = np.array(obj.matrix_world.inverted())
        local = world @ m[:3, :3].T + m[:3, 3]
        obj.data.shape_keys.key_blocks["lids"].data.foreach_set("co", local.ravel())
        obj.data.update()


def warp(obj, centre: Vector, scale: float) -> None:
    """Shrink everything near `centre` by `scale`, fading to no change between the two radii of WARP_MM.

    The map is radial and monotonic, so the lids stay on the shrunken eye and the face joins without a seam.
    Applied to every shape key, so the lids keep moving the same way."""
    inner, outer = (r * MM for r in WARP_MM)
    to_local = obj.matrix_world.inverted()
    c = np.array(to_local @ centre)
    linear = np.array(obj.matrix_world.to_3x3())
    blocks = [block.data for block in obj.data.shape_keys.key_blocks] if obj.data.shape_keys else []
    for data in blocks + [obj.data.vertices]:
        co = np.empty(len(data) * 3)
        data.foreach_get("co", co)
        co = co.reshape(-1, 3)
        d = np.linalg.norm((co - c) @ linear.T, axis=1)
        t = np.clip((d - inner) / (outer - inner), 0.0, 1.0)
        g = scale + (1.0 - scale) * t * t * (3.0 - 2.0 * t)
        data.foreach_set("co", (c + (co - c) * g[:, None]).ravel())
    obj.data.update()


def split_left_eye(eye, centre: Vector):
    """The left eye (+X) as its own object with its origin at the rotation centre; the right eye stays."""
    world = eye.matrix_world.copy()
    eye.parent = None
    eye.data.transform(world)
    eye.matrix_world = Matrix.Identity(4)
    left = eye.copy()
    left.data = eye.data.copy()
    left.name = "eye.L"
    bpy.context.scene.collection.objects.link(left)
    for obj, drop_left in ((left, False), (eye, True)):
        mesh = bmesh.new()
        mesh.from_mesh(obj.data)
        mesh.verts.ensure_lookup_table()
        # Each eye is two shells; a shell lies wholly on one side of the face's midline.
        doomed = [v for v in mesh.verts if (v.co.x > 0) == drop_left]
        bmesh.ops.delete(mesh, geom=doomed, context="VERTS")
        mesh.to_mesh(obj.data)
        mesh.free()
    left.data.transform(Matrix.Translation(-centre))
    left.location = centre
    left.rotation_mode = "QUATERNION"
    return left


def iris_layout(eye, image) -> dict:
    """Where the iris texture's pupil and limbus sit in UV, and the pupil centre on the posed inner shell.

    Returns the UV centre and radii, the UV units per millimetre on the eye, the inner shell's pupil-centre point
    (eye-local metres), the rest optical axis through it, and the iris and sclera means of the red channel."""
    red = linear_pixels(image)[..., 0]
    h, w = red.shape
    ys, xs = np.mgrid[0:h, 0:w]
    u, v = (xs + 0.5) / w, (ys + 0.5) / h
    # MPFB's iris textures put the pupil near UV (0.297, 0.285) (measured on all nine).
    near = np.hypot(u - 0.297, v - 0.285) < 0.05
    dark = near & (red < 0.5 * np.median(red[near]))
    cu, cv = float(u[dark].mean()), float(v[dark].mean())
    r = np.hypot(u - cu, v - cv)
    bins = np.arange(0.0, 0.18, 0.0025)
    profile = np.array([red[(r >= a) & (r < a + 0.0025)].mean() for a in bins])
    sclera = float(profile[(bins > 0.15)].mean())
    iris = float(np.median(profile[(bins > 0.05) & (bins < 0.10)]))
    pupil_r = float(bins[np.argmax(profile > 0.5 * iris)])
    limbus_r = float(bins[np.argmax((bins > 0.06) & (profile > 0.5 * (iris + sclera)))])

    mesh = eye.data
    mesh.calc_loop_triangles()
    uv = mesh.uv_layers.active.data
    # The inner shell is the one whose UVs hold the pupil.
    best = None
    for tri in mesh.loop_triangles:
        a, b, c = (Vector(uv[i].uv) for i in tri.loops)
        m = Matrix(((b.x - a.x, c.x - a.x), (b.y - a.y, c.y - a.y)))
        if abs(m.determinant()) < 1e-12:
            continue
        l1, l2 = m.inverted() @ Vector((cu - a.x, cv - a.y))
        if l1 >= -1e-6 and l2 >= -1e-6 and l1 + l2 <= 1 + 1e-6:
            p = [mesh.vertices[mesh.loops[i].vertex_index].co for i in tri.loops]
            point = p[0] + (p[1] - p[0]) * l1 + (p[2] - p[0]) * l2
            if best is None or point.length < best.length:  # the inner shell lies inside the cornea shell
                best = point.copy()
    axis = best.normalized()
    # The UV radius is not proportional to the distance from the axis on the eye, so the map between the two is a
    # table: the mean UV radius of the inner shell's vertices in 0.5 mm bins of that distance, made monotonic.
    pairs = []
    for loop in mesh.loops:
        co = mesh.vertices[loop.vertex_index].co
        ru = math.hypot(uv[loop.index].uv[0] - cu, uv[loop.index].uv[1] - cv)
        if ru < 0.2 and co.dot(axis) > 0.6 * best.length:
            pairs.append(((co - axis * co.dot(axis)).length / MM, ru))
    pairs = np.array(pairs)
    edges = np.arange(0.0, 9.01, 0.5)
    mm, uvr = [0.0], [0.0]
    for a, b in zip(edges[:-1], edges[1:]):
        inside = (pairs[:, 0] >= a) & (pairs[:, 0] < b)
        if inside.sum() >= 3:
            mm.append(float(pairs[inside, 0].mean()))
            uvr.append(max(float(pairs[inside, 1].mean()), uvr[-1] + 1e-4))
    return {"uv_centre": [cu, cv], "pupil_uv": pupil_r, "limbus_uv": limbus_r, "mm_to_uv": [mm, uvr],
            "pupil_point": list(best), "axis": list(axis), "iris_red": iris, "sclera_red": sclera}


def _nodes(material):
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    return tree, tree.nodes.new("ShaderNodeOutputMaterial")


def _link(tree, a, b):
    tree.links.new(a, b)


def _math(tree, op, a, b=None):
    node = tree.nodes.new("ShaderNodeMath")
    node.operation = op
    for socket, value in zip(node.inputs, (a, b)):
        if value is None:
            continue
        if isinstance(value, (int, float)):
            socket.default_value = value
        else:
            _link(tree, value, socket)
    return node.outputs[0]


def _surface(tree, out, albedo, gloss: float, roughness: float, normal=None):
    diffuse = tree.nodes.new("ShaderNodeBsdfDiffuse")
    glossy = tree.nodes.new("ShaderNodeBsdfAnisotropic")
    glossy.inputs["Roughness"].default_value = roughness
    for bsdf in (diffuse, glossy):
        _link(tree, albedo, bsdf.inputs["Color"])
        if normal is not None:
            _link(tree, normal, bsdf.inputs["Normal"])
    mix = tree.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = gloss
    _link(tree, diffuse.outputs[0], mix.inputs[1])
    _link(tree, glossy.outputs[0], mix.inputs[2])
    _link(tree, mix.outputs[0], out.inputs["Surface"])
    return mix


def _red(tree, image, vector=None):
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    if vector is not None:
        _link(tree, vector, tex.inputs["Vector"])
    split = tree.nodes.new("ShaderNodeSeparateColor")
    _link(tree, tex.outputs["Color"], split.inputs["Color"])
    return split.outputs["Red"], tex.outputs["Alpha"]


def _image_red_mean(image) -> float:
    px = linear_pixels(image).reshape(-1, 4)
    keep = (px[:, 3] > 0.5) & (px[:, 0] > 0.02)
    return float(np.median(px[keep, 0]))


def ir_materials(parts, left, layout, head) -> None:
    """Infrared materials. The conversion from the visible-light textures: the red channel (the band nearest the
    camera's infrared) keeps each texture's structure, and a per-material gain puts its mean at an infrared albedo
    drawn per head. Skin: the 850 nm range of the NIST skin reflectance set, 0.49 to 0.66, whatever the visible tone.
    Iris and sclera: the head's iris and sclera albedos. Hair (brows, lashes): the red channel as it is, with alpha.
    Surfaces mix diffuse with 5% gloss as the Swirski skin does. The cornea is the Swirski eyemodel's glass: IOR 1.336,
    roughness 0.02, transparent to shadow rays so that the LEDs light the iris through it."""
    body = parts["body"]
    image = next(n.image for n in body.active_material.node_tree.nodes if n.type == "TEX_IMAGE")
    material = bpy.data.materials.new("ir skin")
    tree, out = _nodes(material)
    red, _ = _red(tree, image)
    albedo = _math(tree, "MULTIPLY", red, head["skin_albedo"] / _image_red_mean(image))
    coords = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3000.0  # per metre: pores of about 0.3 mm
    _link(tree, coords.outputs["Object"], noise.inputs["Vector"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.0002
    _link(tree, noise.outputs["Fac"], bump.inputs["Height"])
    _surface(tree, out, albedo, 0.05, 0.3, bump.outputs["Normal"])
    body.data.materials.clear()
    body.data.materials.append(material)

    for kind in ("eyebrow", "eyelashes"):
        obj = parts[kind]
        image = next(n.image for n in obj.active_material.node_tree.nodes if n.type == "TEX_IMAGE")
        material = bpy.data.materials.new("ir " + kind)
        tree, out = _nodes(material)
        red, alpha = _red(tree, image)
        mix = _surface(tree, out, red, 0.05, 0.3)
        holes = tree.nodes.new("ShaderNodeMixShader")
        _link(tree, alpha, holes.inputs["Fac"])
        _link(tree, tree.nodes.new("ShaderNodeBsdfTransparent").outputs[0], holes.inputs[1])
        _link(tree, mix.outputs[0], holes.inputs[2])
        _link(tree, holes.outputs[0], out.inputs["Surface"])
        obj.data.materials.clear()
        obj.data.materials.append(material)

    # The eye: one material for both shells; the cornea shell is the one farther from the centre.
    image = next(n.image for n in left.active_material.node_tree.nodes if n.type == "TEX_IMAGE")
    iris = bpy.data.materials.new("ir iris")
    tree, out = _nodes(iris)
    coords = tree.nodes.new("ShaderNodeTexCoord")
    centre = tree.nodes.new("ShaderNodeCombineXYZ")
    centre.inputs[0].default_value, centre.inputs[1].default_value = layout["uv_centre"]
    offset = tree.nodes.new("ShaderNodeVectorMath")
    offset.operation = "SUBTRACT"
    _link(tree, coords.outputs["UV"], offset.inputs[0])
    _link(tree, centre.outputs[0], offset.inputs[1])
    length = tree.nodes.new("ShaderNodeVectorMath")
    length.operation = "LENGTH"
    _link(tree, offset.outputs[0], length.inputs[0])
    r = _math(tree, "MAXIMUM", length.outputs["Value"], 1e-6)
    pupil = tree.nodes.new("ShaderNodeAttribute")
    pupil.attribute_type = "OBJECT"
    pupil.attribute_name = "pupil_uv"
    # The iris stretches as the pupil changes: radii from the drawn pupil to the limbus map onto the texture's own.
    stretch = tree.nodes.new("ShaderNodeMapRange")
    stretch.clamp = True
    _link(tree, r, stretch.inputs["Value"])
    _link(tree, pupil.outputs["Fac"], stretch.inputs["From Min"])
    stretch.inputs["From Max"].default_value = layout["limbus_uv"]
    stretch.inputs["To Min"].default_value = layout["pupil_uv"]
    stretch.inputs["To Max"].default_value = layout["limbus_uv"]
    outside = _math(tree, "GREATER_THAN", r, layout["limbus_uv"])
    radius = tree.nodes.new("ShaderNodeMix")
    radius.data_type = "FLOAT"
    _link(tree, outside, radius.inputs["Factor"])
    _link(tree, stretch.outputs["Result"], radius.inputs["A"])
    _link(tree, r, radius.inputs["B"])
    factor = _math(tree, "DIVIDE", radius.outputs["Result"], r)
    scaled = tree.nodes.new("ShaderNodeVectorMath")
    scaled.operation = "SCALE"
    _link(tree, offset.outputs[0], scaled.inputs[0])
    _link(tree, factor, scaled.inputs["Scale"])
    uv = tree.nodes.new("ShaderNodeVectorMath")
    uv.operation = "ADD"
    _link(tree, scaled.outputs[0], uv.inputs[0])
    _link(tree, centre.outputs[0], uv.inputs[1])
    red, _ = _red(tree, image, uv.outputs[0])
    # The texture's iris fades into its sclera over about 0.5 mm. Texels of that fade inside the limbus would take
    # the iris gain and glow, so the iris side is capped at the sclera's albedo.
    iris_side = _math(tree, "MINIMUM", _math(tree, "MULTIPLY", red, head["iris_albedo"] / layout["iris_red"]),
                      head["sclera_albedo"])
    sclera_side = _math(tree, "MULTIPLY", red, head["sclera_albedo"] / layout["sclera_red"])
    limbus = tree.nodes.new("ShaderNodeMapRange")
    limbus.interpolation_type = "SMOOTHSTEP"
    _link(tree, r, limbus.inputs["Value"])
    limbus.inputs["From Min"].default_value = layout["limbus_uv"] - 0.006
    limbus.inputs["From Max"].default_value = layout["limbus_uv"] + 0.006
    side = tree.nodes.new("ShaderNodeMix")
    side.data_type = "FLOAT"
    _link(tree, limbus.outputs["Result"], side.inputs["Factor"])
    _link(tree, iris_side, side.inputs["A"])
    _link(tree, sclera_side, side.inputs["B"])
    open_ = tree.nodes.new("ShaderNodeMapRange")
    open_.interpolation_type = "SMOOTHSTEP"
    _link(tree, r, open_.inputs["Value"])
    _link(tree, pupil.outputs["Fac"], open_.inputs["From Min"])
    edge = _math(tree, "ADD", pupil.outputs["Fac"], 0.003)
    _link(tree, edge, open_.inputs["From Max"])
    albedo = _math(tree, "MULTIPLY", side.outputs["Result"], open_.outputs["Result"])
    _surface(tree, out, albedo, 0.1, 0.3)

    cornea = bpy.data.materials.new("ir cornea")
    tree, out = _nodes(cornea)
    glass = tree.nodes.new("ShaderNodeBsdfGlass")
    glass.inputs["IOR"].default_value = 1.336
    glass.inputs["Roughness"].default_value = 0.02
    path = tree.nodes.new("ShaderNodeLightPath")
    through = _math(tree, "ADD", path.outputs["Is Shadow Ray"], path.outputs["Is Reflection Ray"])
    mix = tree.nodes.new("ShaderNodeMixShader")
    _link(tree, through, mix.inputs["Fac"])
    _link(tree, glass.outputs[0], mix.inputs[1])
    _link(tree, tree.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[2])
    _link(tree, mix.outputs[0], out.inputs["Surface"])

    for obj in (left, parts["high-poly"]):
        obj.data.materials.clear()
        obj.data.materials.append(iris)
        obj.data.materials.append(cornea)
        mesh = bmesh.new()
        mesh.from_mesh(obj.data)
        part = {}
        stack_seen = set()
        for start in mesh.verts:
            if start.index in stack_seen:
                continue
            group, stack = [], [start]
            stack_seen.add(start.index)
            while stack:
                v = stack.pop()
                group.append(v)
                for e in v.link_edges:
                    w = e.other_vert(v)
                    if w.index not in stack_seen:
                        stack_seen.add(w.index)
                        stack.append(w)
            part[len(part)] = group
        centre_of = {}
        for k, group in part.items():
            pts = [v.co for v in group]
            mid = sum(pts, Vector()) / len(pts)
            centre_of[k] = (mid, max((p - mid).length for p in pts))
        for k, group in part.items():
            # Within one eye the cornea shell reaches farther forward (-Y) than the iris shell.
            same_eye = [j for j in part if (centre_of[j][0].x > 0) == (centre_of[k][0].x > 0)]
            front = {j: min(v.co.y for v in part[j]) for j in same_eye}
            is_cornea = front[k] == min(front.values())
            for v in group:
                for face in v.link_faces:
                    face.material_index = 1 if is_cornea else 0
        mesh.to_mesh(obj.data)
        mesh.free()


def back_of_eye(left, layout, albedo: float) -> None:
    """Close the back of the eye. MPFB's eye shells are front caps that end about 110 degrees from the axis, so a turned
    eye shows the cap's rim through open lids. A sphere just inside the cap, from 100 degrees back, fills it: plain
    sclera, the head's sclera albedo, in its own material slot."""
    axis = Vector(layout["axis"])
    co = [v.co for v in left.data.vertices]
    rim = [p.length for p in co if 80 < math.degrees(p.angle(axis)) < 115]
    radius = 0.98 * min(rim)
    material = bpy.data.materials.new("ir sclera back")
    tree, out = _nodes(material)
    value = tree.nodes.new("ShaderNodeValue")
    value.outputs[0].default_value = albedo
    _surface(tree, out, value.outputs[0], 0.1, 0.3)
    left.data.materials.append(material)
    slot = len(left.data.materials) - 1
    mesh = bmesh.new()
    mesh.from_mesh(left.data)
    made = bmesh.ops.create_uvsphere(mesh, u_segments=64, v_segments=32, radius=radius)
    front = [v for v in made["verts"] if math.degrees(v.co.angle(axis)) < 100]
    bmesh.ops.delete(mesh, geom=front, context="VERTS")
    for face in mesh.faces:
        if all(math.degrees(v.co.angle(axis)) >= 99.9 and abs(v.co.length - radius) < 1e-9 for v in face.verts):
            face.material_index = slot
    mesh.to_mesh(left.data)
    mesh.free()


def setup_scene(samples: int, size: int) -> None:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "BW"
    scene.render.image_settings.color_depth = "16"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    scene.display_settings.display_device = "sRGB"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.caustics_reflective = scene.cycles.caustics_refractive = True
    scene.render.use_compositing = False
    scene.render.use_persistent_data = True
    if scene.world is None:
        scene.world = bpy.data.worlds.new("world")
    scene.world.use_nodes = True
    for node in scene.world.node_tree.nodes:
        if node.type == "BACKGROUND":
            node.inputs["Strength"].default_value = 0.0
    camera = bpy.data.cameras.new("Camera")
    camera.sensor_width = camera.sensor_height = 35.0
    camera.sensor_fit = "HORIZONTAL"
    camera.lens_unit = "MILLIMETERS"
    camera.clip_start = 1 * MM
    camera.clip_end = 10.0
    obj = bpy.data.objects.new("Camera", camera)
    scene.collection.objects.link(obj)
    scene.camera = obj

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


def look_at(obj, target: Vector, up: Vector) -> None:
    z = (target - obj.location).normalized()
    x = up.cross(z).normalized()
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = (Matrix([x, z.cross(x).normalized(), z]).transposed() @ OBJECT_REST).to_quaternion()


def set_lights(lights, centre: Vector) -> None:
    scene = bpy.context.scene
    objs = sorted((o for o in scene.objects if o.type == "LIGHT"), key=lambda o: o.name)
    for i in range(len(objs), len(lights)):
        data = bpy.data.lights.new(name=f"led.{i:02d}", type="SPOT")
        data.use_nodes = True
        # The Swirski scene's lights keep Blender's default 10 W, scaled here by the inverse square of the units.
        data.energy = 10.0 * (MM / SWIRSKI_MM) ** 2
        obj = bpy.data.objects.new(name=f"led.{i:02d}", object_data=data)
        scene.collection.objects.link(obj)
        objs.append(obj)
    for obj, light in zip(objs, lights):
        obj.hide_render = False
        obj.location = centre + Vector(light["location"]) * MM
        look_at(obj, centre + Vector(light["target"]) * MM, Vector((0, 0, 1)))
        obj.data.shadow_soft_size = light["size"] * MM
        obj.data.spot_size = math.radians(light["view_angle"])
        obj.data.spot_blend = 1.0
        obj.data.node_tree.nodes["Emission"].inputs["Strength"].default_value = light["strength"]
    for obj in objs[len(lights):]:
        obj.hide_render = True


def aim(v) -> Matrix:
    """The rotation (renderer frame) that turns +head-forward to v with no torsion about the head's vertical:
    a turn about the vertical by the yaw, then about the turned left axis by the pitch, as the eyemodel aims."""
    x, y, z = v[0], v[2], -v[1]  # renderer (X left, Y back, Z up) to head (x left, y up, z forward)
    yaw, pitch = math.atan2(x, z), math.asin(max(-1.0, min(1.0, y)))
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    head = Matrix(((cy, 0, sy), (0, 1, 0), (-sy, 0, cy))) @ Matrix(((1, 0, 0), (0, cp, sp), (0, -sp, cp)))
    m = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))  # head to renderer
    return m @ head @ m.transposed()


def pixel(world_point, size):
    p = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, world_point)
    return [p.x * size, (1 - p.y) * size]


def iris_diameter_mm(eye, centre: Vector) -> float:
    """The left iris's width (mm) as the build record measures it, read from a throwaway copy of the eyes."""
    probe = eye.copy()
    probe.data = eye.data.copy()
    bpy.context.scene.collection.objects.link(probe)
    left = split_left_eye(probe, centre)
    image = next(n.image for n in left.active_material.node_tree.nodes if n.type == "TEX_IMAGE")
    layout = iris_layout(left, image)
    for obj in (left, probe):
        mesh = obj.data
        bpy.data.objects.remove(obj)
        bpy.data.meshes.remove(mesh)
    return 2 * float(np.interp(layout["limbus_uv"], layout["mm_to_uv"][1], layout["mm_to_uv"][0]))


def build(head: dict):
    parts, macro = build_human(head["seed"], tuple(head["eye_details"]))
    licenses = asset_licenses(parts)
    for kind in ("body", "eyelashes"):
        bake_shape_keys(parts[kind])
    centre = vertex_group_centre(parts["body"], "joint-l-eye")
    scale = head["eye_scale"]
    if "iris_diameter_mm" in head:
        scale = head["iris_diameter_mm"] / iris_diameter_mm(parts["high-poly"], centre)
    for kind in ("body", "high-poly", "eyelashes", "eyebrow"):
        warp(parts[kind], centre, scale)
    left = split_left_eye(parts["high-poly"], centre)
    image = next(n.image for n in left.active_material.node_tree.nodes if n.type == "TEX_IMAGE")
    layout = iris_layout(left, image)
    eye_radius = float(np.median([v.co.length for v in left.data.vertices])) / MM
    shorten_lashes(parts["eyelashes"], centre, head["lash_length"])
    rig = lid_rig(parts, centre, eye_radius)
    ir_materials(parts, left, layout, head)
    back_of_eye(left, layout, head["sclera_albedo"])
    info = {
        "macro": macro, "assets": licenses, "iris_texture": os.path.basename(image.filepath),
        "eye_centre_world": list(centre), "layout": layout,
        "iris_diameter_mm": 2 * float(np.interp(layout["limbus_uv"], layout["mm_to_uv"][1], layout["mm_to_uv"][0])),
        "pupil_depth_mm": Vector(layout["pupil_point"]).length / MM, "eye_radius_mm": eye_radius, "eye_scale": scale,
    }
    return parts, left, centre, layout, rig, info


def render_frame(frame, parts, left, centre, layout, rig, size, out_dir):
    scene = bpy.context.scene
    rest = aim(layout["axis"])
    rotation = aim(frame["eye_direction"]) @ rest.transposed()
    left.rotation_quaternion = rotation.to_quaternion()
    # A plan with a vertical centre of rotation (near_gaze.datasets.mpfb.eye_offset) moves the eye and the lids' pivot.
    left.location = centre + Vector(frame.get("eye_offset_mm", (0.0, 0.0, 0.0))) * MM
    left["pupil_uv"] = float(np.interp(frame["pupil_radius"], *layout["mm_to_uv"]))
    left.update_tag()
    set_lids(parts, rig, frame["lids"]["upper"], frame["lids"]["lower"], frame.get("lid_pivot_mm", (0.0, 0.0, 0.0)))
    camera = scene.camera
    camera.location = centre + Vector(frame["camera_position"]) * MM
    look_at(camera, centre + Vector(frame["camera_target"]) * MM, Vector(frame["camera_up"]))
    camera.data.lens = camera.data.sensor_width * frame["focal_px"] / size
    set_lights(frame["lights"], centre)
    scene.cycles.seed = frame["seed"]
    bpy.context.view_layer.update()

    png = os.path.join(out_dir, frame["name"] + ".png")
    scene.render.filepath = png + ".tmp.png"
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    seconds = time.perf_counter() - t0
    os.replace(png + ".tmp.png", png)

    posed = left.matrix_world.to_3x3().normalized()
    record = {
        "eye_direction": list(posed @ Vector(layout["axis"])),
        "eye_centre_px": pixel(left.matrix_world.translation, size),
        "pupil_centre_px": pixel(left.matrix_world @ Vector(layout["pupil_point"]), size),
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
    parser.add_argument("--head", type=int, required=True)
    parser.add_argument("--limit", type=int, help="only the head's first N planned frames")
    parser.add_argument("--save-blend", help="write the built scene here, for a look in Blender")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    with open(args.plan) as f:
        plan = json.load(f)
    head = plan["heads"][args.head]
    os.makedirs(args.out, exist_ok=True)
    mine = [f for f in plan["frames"] if f["head"] == args.head and (args.limit is None or f["index"] < args.limit)]
    todo = [f for f in mine if not os.path.exists(os.path.join(args.out, f["name"] + ".json"))]
    print(f"head {args.head}: {len(mine) - len(todo)} frames done, {len(todo)} to render", flush=True)
    t0 = time.perf_counter()
    parts, left, centre, layout, rig, info = build(head)
    info["build_s"] = time.perf_counter() - t0
    with open(os.path.join(args.out, f"head{args.head:03d}.json.tmp"), "w") as f:
        json.dump(info, f, indent=1)
    os.replace(os.path.join(args.out, f"head{args.head:03d}.json.tmp"), os.path.join(args.out, f"head{args.head:03d}.json"))
    print(f"head {args.head} built in {info['build_s']:.1f} s: iris {info['iris_diameter_mm']:.2f} mm across, "
          f"pupil {info['pupil_depth_mm']:.2f} mm from the rotation centre, {info['iris_texture']}", flush=True)
    setup_scene(plan["samples"], plan["image_size"])
    if args.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=args.save_blend)
    for i, frame in enumerate(todo):
        seconds = render_frame(frame, parts, left, centre, layout, rig, plan["image_size"], args.out)
        print(f"frame {i + 1}/{len(todo)} {frame['name']} {seconds:.2f} s", flush=True)


main()
