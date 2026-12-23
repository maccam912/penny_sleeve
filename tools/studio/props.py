"""Shoots the things on the table: the jar at six fill levels, the binder and a spinning coin.
Also the app icon: a foil card with a penny in front of it.

  blender -b --factory-startup -P tools/studio/props.py      then   python3 tools/studio/props.py
  (needs flat card faces in build/faces for the jar: python3 tools/print/print.py faces
   and the icon's foil: python3 tools/studio/props.py face)

The second run (plain Python) packs the pictures into assets/art.
"""
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build/props"


def picture_mat(path, rough=.4):
    import bpy
    m = bpy.data.materials.new(Path(path).stem)
    m.use_nodes = True
    node, link = m.node_tree.nodes, m.node_tree.links
    image = node.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(path))
    link.new(image.outputs["Color"], node["Principled BSDF"].inputs["Base Color"])
    node["Principled BSDF"].inputs["Roughness"].default_value = rough
    node["Principled BSDF"].inputs["Coat Weight"].default_value = .4
    return m


def printed(w, h, material):
    """A flat picture facing -Y, centered."""
    import bmesh
    import kit
    bm = bmesh.new()
    corners = [bm.verts.new((x * w / 2, 0, z * h / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    face = bm.faces.new(corners)
    uv = bm.loops.layers.uv.new()
    for loop, spot in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = spot
    return kit._from_bmesh(bm, material, smooth=False)


def jar(level):
    import kit
    from kit import at
    glass = kit.glass("#eef6fb", .015)
    profile = [(0, 0), (.80, 0), (.90, .05), (.92, .14), (.92, 1.62), (.90, 1.74), (.76, 1.88), (.74, 1.94), (.74, 2.10), (.79, 2.12), (.79, 2.17), (.70, 2.17), (.70, 1.92), (.86, 1.70), (.875, 1.60), (.875, .16), (.84, .09), (0, .09)]
    kit.lathe(profile, glass, sides=128)
    for z in (2.0, 2.06):
        kit.ring(0, 0, z, .765, .018, kit.steel("#c8d0d8", .2))
    faces = [picture_mat(path) for path in sorted((ROOT / "build/faces").glob("*.png"))]
    edge = kit.paper("#e9e4d8")
    rng = random.Random(4)
    for i in range(int(level * 34)):
        z = .16 + i * .036
        w = .74
        with at(rng.uniform(-.14, .14), rng.uniform(-.12, .12), z, rx=rng.uniform(-13, 13), ry=rng.uniform(-15, 15), rz=rng.uniform(0, 360)):
            kit.box(0, 0, 0, w, w * 1.4, .012, edge, bevel=.003)
            with at(0, 0, .0135, rx=-90):
                printed(w, w * 1.4, rng.choice(faces))
    for i in range(int(level * 5)):
        with at(rng.uniform(-.3, .3), -.1 + i * .13, .18 + level * 1.0, rx=rng.uniform(-24, 4), ry=rng.uniform(-26, 26)):
            printed(.74, 1.03, rng.choice(faces))
            kit.box(0, .008, -.515, .74, .012, 1.03, edge, bevel=.003)


def binder():
    import kit
    from kit import at
    hide = kit.leather("#1b1e26")
    with at(rx=-14, rz=-20):
        kit.box(0, .0, 0, 1.92, .05, 2.5, hide, bevel=.03)
        kit.box(0, .46, 0, 1.92, .05, 2.5, hide, bevel=.03)
        kit.cyl(-.955, .23, 0, .255, 2.5, hide, bevel=.02)
        kit.box(.02, .23, .05, 1.80, .38, 2.40, kit.paper("#d9d4c6"), bevel=.004)
        for i in range(12):
            kit.box(.026, .065 + i * .03, .05, 1.80, .006, 2.402, kit.plastic("#aab4c4", .15), bevel=.001)
        with at(0, -.028, 1.25):
            printed(1.90, 2.48, picture_mat(ROOT / "assets/art/binder.webp", .42))
        for x, z in ((.90, .06), (.90, 2.44)):
            with at(x, -.03, z):
                kit.box(0, 0, -.07, .14, .03, .14, kit.copper(), bevel=.012)


def coin(turn):
    import kit
    from kit import at
    gold = kit.mat("#ffc04a", .3, .95, wear=.15)
    with at(0, 0, 1.0, rz=turn):
        kit.cyl(0, .06, 0, 1, .12, gold, axis="-y", bevel=.03, sides=120)
        for side in (-1, 1):
            kit.ring(0, side * .062, 0, .86, .035, gold, rx=90)
            with at(rz=0 if side < 0 else 180):
                kit.words("1", 1.35, gold, x=0, y=-.07, z=0, depth=.05, face="BigShouldersDisplay-ExtraBold")


def foil_face(path):
    """The front of the icon's card: a silver border round a sheet of dark foil."""
    import numpy as np
    from PIL import Image, ImageDraw
    w, h = 760, 1064
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    turn = x / w * .55 + y / h * .75 + .10 * np.sin(x / w * 7 + y / h * 4)
    colors = np.array([(18, 214, 255), (74, 96, 255), (190, 60, 255), (255, 72, 176), (255, 158, 60), (255, 226, 110)], np.float32)
    at = np.clip(turn / 1.3, 0, .999) * (len(colors) - 1)
    low = at.astype(int)
    part = (at - low)[..., None]
    sheet = colors[low] * (1 - part) + colors[np.minimum(low + 1, len(colors) - 1)] * part
    # Rays, so it reads as foil and not as a plain gradient.
    angle = np.arctan2(y - h * .60, x - w * .40)
    rays = .72 + .28 * np.cos(angle * 18)
    near = np.exp(-(((x - w * .40) ** 2 + (y - h * .60) ** 2) / (2 * 420 ** 2)))
    sheet = sheet * (rays * (.78 + .50 * near))[..., None]
    image = Image.new("RGB", (w, h), "#f3f6fb")
    hole = Image.new("L", (w, h), 0)
    ImageDraw.Draw(hole).rounded_rectangle((46, 46, w - 46, h - 46), 34, fill=255)
    image.paste(Image.fromarray(np.clip(sheet, 0, 255).astype("uint8")), (0, 0), hole)
    image.save(path)


def icon():
    import kit
    from kit import at
    copper = kit.mat("#ffa468", .22, .85, wear=.2)
    face = kit.mat("#ff8f4e", .36, .55, coat=.5, wear=.1)
    ink = kit.mat("#3d1406", .4, .3, wear=.1)
    with at(.26, .55, 1.22, ry=11, rz=-13):
        kit.slab(kit.rrect(1.84, 2.58, .13), .05, kit.paper("#f4f6fa"), bevel=.012)
        with at(0, -.034, 0):
            printed(1.76, 2.464, picture_mat(OUT / "icon_face.png", .22))
    with at(-.34, -.30, .72, rz=14):
        kit.cyl(0, .08, 0, .88, .16, copper, axis="-y", bevel=.035, sides=160)
        kit.disc(0, 0, .74, .012, face, y=-.075, bevel=.004)
        kit.ring(0, -.08, 0, .76, .035, copper, rx=90)
        kit.words("1", 1.62, ink, x=-.02, y=-.10, z=0, depth=.05, face="BigShouldersDisplay-ExtraBold")


def shoot(name, build, size, high, zoom):
    import bpy
    import kit
    import studio
    from mathutils import Vector
    scene = studio.reset(False)
    kit._parents[:] = [kit.Matrix()]
    build()
    studio.lamp("AREA", (-3.4, -3.6, 5.2), (0, 0, 1), 2.2, 620, "#fff1dc")
    studio.lamp("AREA", (-3.4, 2.6, 2.4), (0, 0, 1), 1.0, 520, "#7fb4ff", 3.4)
    studio.lamp("AREA", (3.6, 2.0, 2.6), (0, 0, 1), 1.0, 520, "#ffb070", 3.4)
    studio.lamp("AREA", (1.4, -9, 3.0), (0, 0, 1), 6.0, 240, "#ffffff", 3.6)
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    scene.collection.objects.link(camera)
    camera.data.lens = 85
    target = Vector((0, 0, zoom[1]))
    camera.location = target + Vector((0, -math.cos(math.radians(high)), math.sin(math.radians(high)))) * zoom[0]
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = camera
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.cycles.samples = 200
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)


def pack_icon():
    """The phone cuts the background to its own shape and keeps the middle two thirds of the front."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    art, size = ROOT / "assets/art", 864
    y, x = (np.mgrid[0:size, 0:size].astype(np.float32) - size / 2) / (size / 2)
    glow = np.exp(-((x + .1) ** 2 + (y - .05) ** 2) / .42)[..., None]
    rays = (.5 + .5 * np.cos(np.arctan2(y - .05, x + .1) * 14))[..., None] * np.exp(-(x ** 2 + y ** 2) / .9)[..., None]
    back = np.array((9, 12, 30)) + glow * np.array((38, 66, 150)) + rays * np.array((16, 26, 58))
    back = Image.fromarray(np.clip(back, 0, 255).astype("uint8")).convert("RGBA")
    thing = Image.open(OUT / "icon.png").convert("RGBA")
    thing = thing.crop(thing.getbbox())

    def front(tall):
        layer = Image.new("RGBA", (size, size))
        small = thing.resize((round(thing.width * tall / thing.height), tall), Image.LANCZOS)
        spot = ((size - small.width) // 2, (size - tall) // 2)
        shade = Image.new("RGBA", (size, size))
        shade.paste((0, 0, 8, 190), (spot[0] + 6, spot[1] + 20), small.getchannel("A"))
        layer.alpha_composite(shade.filter(ImageFilter.GaussianBlur(16)))
        layer.alpha_composite(small, spot)
        return layer

    half = (size // 2, size // 2)
    back.convert("RGB").resize(half, Image.LANCZOS).save(art / "app_background.png")
    front(478).resize(half, Image.LANCZOS).save(art / "app_foreground.png")
    whole = back.copy()
    whole.alpha_composite(front(740))
    mask = Image.new("L", (size * 2, size * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size * 2 - 1, size * 2 - 1), 380, fill=255)
    whole.putalpha(mask.resize((size, size), Image.LANCZOS))
    whole.save(art / "app_icon.png")


def pack(jars_only=False):
    from PIL import Image
    art = ROOT / "assets/art"
    for name in [f"jar_{n}" for n in range(6)]:
        Image.open(OUT / f"{name}.png").save(art / f"{name}.webp", quality=92, method=5)
    if jars_only:
        return
    pack_icon()
    Image.open(OUT / "binder_shut.png").save(art / "binder_shut.webp", quality=92, method=5)
    sheet = Image.new("RGBA", (8 * 128, 128))
    for n in range(8):
        sheet.paste(Image.open(OUT / f"coin_{n}.png").resize((128, 128), Image.LANCZOS), (n * 128, 0))
    sheet.save(art / "coin.webp", quality=92, method=5)


if __name__ == "__main__":
    if "bpy" in sys.modules or Path(sys.executable).name.lower().startswith("blender") or "--factory-startup" in sys.argv:
        sys.path[:0] = [str(Path(__file__).parent)]
        OUT.mkdir(parents=True, exist_ok=True)
        want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["jar", "binder", "coin", "icon"]
        for n in range(6) if "jar" in want else ():
            shoot(f"jar_{n}", lambda n=n: jar(n / 5), (440, 560), 16, (9.6, 1.10))
        if "binder" in want:
            shoot("binder_shut", binder, (560, 620), 18, (10.8, 1.24))
        for n in range(8) if "coin" in want else ():
            shoot(f"coin_{n}", lambda n=n: coin(n * 22.5), (256, 256), 4, (6.6, 1.0))
        if "icon" in want:
            shoot("icon", icon, (1024, 1024), 6, (9.4, 1.10))
    elif "face" in sys.argv:
        foil_face(OUT / "icon_face.png")
    elif "icon" in sys.argv:
        pack_icon()
    else:
        pack(jars_only="jar" in sys.argv)
