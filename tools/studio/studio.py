"""Lights and shoots the card objects in Blender.

  blender -b -P tools/studio/studio.py -- house:14,24 [--draft]

Writes build/studio/<set>_<slot>_color.png and _shape.png. The shape picture holds the
way each surface faces (red, green) and how close it is (blue), so the game can relight
and turn the object as the phone tilts. Lights take their colors from looks.json, the
same file that colors the setting behind the object.
"""
import importlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE / "models")]
import kit

OUT = ROOT / "build/studio"
kit.FONTS = str(ROOT / "assets/fonts") + "/"
W, H = 860, 1204  # the shape of a card, so the picture covers it exactly

LOOKS = json.loads((HERE / "looks.json").read_text())


def lamp(kind, spot, aim, size, power, code, size_y=None):
    data = bpy.data.lights.new("lamp", kind)
    data.energy, data.color = power, kit._rgb(code)
    if kind == "AREA":
        data.shape = "RECTANGLE"
        data.size, data.size_y = size, size_y or size
    thing = bpy.data.objects.new("lamp", data)
    thing.location = spot
    thing.rotation_euler = (Vector(aim) - Vector(spot)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(thing)
    return thing


def reset(draft):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit._materials.clear()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == "METAL"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 40 if draft else 160
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces, scene.cycles.transmission_bounces = 10, 10
    scene.cycles.sample_clamp_indirect = 6
    scene.render.film_transparent = True
    scene.cycles.film_transparent_glass = True
    scene.render.resolution_x, scene.render.resolution_y = (W // 2, H // 2) if draft else (W, H)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    world = bpy.data.worlds.new("room")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (.012, .014, .022, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    return scene


def bounds(things):
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    low, high = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for thing in things:
        seen = thing.evaluated_get(depsgraph)
        mesh = seen.to_mesh()
        for v in mesh.vertices:
            p = seen.matrix_world @ v.co
            low = Vector(map(min, low, p))
            high = Vector(map(max, high, p))
        seen.to_mesh_clear()
    return low, high


def fit(things, size, turn, lean):
    """Turn the object a little, then scale and stand it on the plinth."""
    from mathutils import Matrix
    twist = Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "Y")
    for thing in things:
        thing.matrix_world = twist @ thing.matrix_world
    low, high = bounds(things)
    span = high - low
    scale = size / max(span.x, span.z / 1.06, span.y / 1.3)
    middle = (low + high) / 2
    move = Matrix.Diagonal((scale, scale, scale, 1)) @ Matrix.Translation((-middle.x, -middle.y, -low.z))
    for thing in things:
        thing.matrix_world = move @ thing.matrix_world
    return span * scale


def shoot(set_id, slot, draft):
    scene = reset(draft)
    models = importlib.import_module(set_id)
    build = getattr(models, f"m{slot:02d}")
    options = build() or {}
    things = [o for o in scene.collection.objects]
    float_by = options.get("float", 0.0)
    tall = fit(things, options.get("size", 2.1), options.get("turn", -18), options.get("lean", 0))
    if float_by:
        for thing in things:
            thing.location.z += float_by
    look = LOOKS[set_id][slot // 5]
    left, right = look["left"], look["right"]
    top = kit.mat(look["stone"], .20, .2, coat=.7, wear=.5)
    trim = kit.gold() if slot == 25 else kit.steel("#8d949c", .22)
    kit._parents[:] = [kit.Matrix()]
    kit.cyl(0, 0, -.13, 1.24, .13, top, bevel=.018, sides=180)
    kit.cyl(0, 0, -.19, 1.21, .06, kit.neon(left, 4 if slot < 25 else 2), bevel=.004, sides=180)
    kit.cyl(0, 0, -1.6, 1.24, 1.41, top, bevel=.018, sides=180)
    kit.ring(0, 0, 0, 1.225, .010, trim)

    middle = min(tall.z, 2.2) / 2 + float_by
    aim = (0, 0, middle)
    lamp("AREA", (-2.7, -4.0, 4.3), aim, 2.0, 500, look["key"])
    lamp("AREA", (-3.3, 2.0, 2.3), aim, .8, 760, left, 3.6)
    lamp("AREA", (3.3, 1.8, 2.0), aim, .8, 760, right, 3.6)
    lamp("AREA", (3.4, -3.6, 1.4), aim, 3.0, 110, right)
    lamp("AREA", (0, .8, 5.4), (0, 0, 0), 1.8, 260, "#ffffff")
    lamp("AREA", (-1.3, -5.8, 2.8), aim, .30, 52, "#ffffff", 3.8)
    lamp("AREA", (1.0, -9.5, 3.4), aim, 7.0, 230 if slot < 25 else 560, look["key"], 4.0)  # something for flat metal to reflect

    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    scene.collection.objects.link(camera)
    camera.data.lens = 77
    camera.location = (0, -8.1, 2.0)
    target = Vector((0, 0, .96))
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.shift_y = -.075
    scene.camera = camera
    name = f"{set_id}_{slot:02d}"
    scene.render.filepath = str(OUT / f"{name}_color.png")
    bpy.ops.render.render(write_still=True)
    if draft:
        return
    # The same frame again, painted with each surface's direction and closeness.
    facing = bpy.data.materials.new("facing")
    facing.use_nodes = True
    tree = facing.node_tree
    tree.nodes.clear()
    geometry, turn, half = tree.nodes.new("ShaderNodeNewGeometry"), tree.nodes.new("ShaderNodeVectorTransform"), tree.nodes.new("ShaderNodeVectorMath")
    glow, out = tree.nodes.new("ShaderNodeEmission"), tree.nodes.new("ShaderNodeOutputMaterial")
    seen, near = tree.nodes.new("ShaderNodeCameraData"), tree.nodes.new("ShaderNodeMapRange")
    split, join = tree.nodes.new("ShaderNodeSeparateXYZ"), tree.nodes.new("ShaderNodeCombineXYZ")
    turn.vector_type, turn.convert_from, turn.convert_to = "NORMAL", "WORLD", "CAMERA"
    half.operation = "MULTIPLY_ADD"
    half.inputs[1].default_value, half.inputs[2].default_value = (.5, .5, -.5), (.5, .5, .5)
    near.inputs["From Min"].default_value, near.inputs["From Max"].default_value = 9.5, 7.0
    tree.links.new(geometry.outputs["Normal"], turn.inputs["Vector"])
    tree.links.new(turn.outputs["Vector"], half.inputs[0])
    tree.links.new(half.outputs[0], split.inputs[0])
    tree.links.new(split.outputs[0], join.inputs[0])
    tree.links.new(split.outputs[1], join.inputs[1])
    tree.links.new(seen.outputs["View Z Depth"], near.inputs["Value"])
    tree.links.new(near.outputs["Result"], join.inputs[2])
    tree.links.new(join.outputs[0], glow.inputs["Color"])
    tree.links.new(glow.outputs[0], out.inputs["Surface"])
    scene.view_layers[0].material_override = facing
    scene.cycles.samples, scene.cycles.use_denoising = 6, False
    scene.view_settings.view_transform, scene.view_settings.look = "Raw", "None"
    scene.render.resolution_percentage = 50
    scene.render.filepath = str(OUT / f"{name}_shape.png")
    bpy.ops.render.render(write_still=True)
    scene.render.resolution_percentage = 100


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    args = sys.argv[sys.argv.index("--") + 1:]
    for wanted in [a for a in args if not a.startswith("--")]:
        set_id, _, chosen = wanted.partition(":")
        for slot in [int(n) for n in chosen.split(",")] if chosen else range(26):
            shoot(set_id, slot, "--draft" in args)
            print("SHOT", set_id, slot, flush=True)
