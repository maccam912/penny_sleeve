"""Modeling kit for the card objects. Runs inside Blender.

Objects are built facing -Y with their base near z = 0, in any units. The studio
measures the result and fits it to the plinth.
"""
import math
from pathlib import Path
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

TAU = math.tau
_materials = {}
_parents = [Matrix()]


# --- Materials -----------------------------------------------------------------

def _rgb(code):
    code = code.lstrip("#")
    if len(code) == 3:
        code = "".join(c * 2 for c in code)
    return tuple((int(code[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))


def mat(code="#888888", rough=.45, metal=0.0, coat=0.0, wear=.35, bump=.0, grain=9.0, glass=0.0, glow=0.0,
        sheen=0.0, second=None, stretch=None, ior=1.45, soft=0.0, sharp=False):
    """One principled material with uneven roughness, so nothing looks like clean plastic.

    second and stretch mix in another color along a stretched noise: wood, felt, rust.
    """
    key = (code, rough, metal, coat, wear, bump, grain, glass, glow, sheen, second, stretch, ior, soft, sharp)
    if key in _materials:
        return _materials[key]
    m = bpy.data.materials.new("m%d" % len(_materials))
    m.use_nodes = True
    tree = m.node_tree
    node, link = tree.nodes, tree.links
    p = node["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*_rgb(code), 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["IOR"].default_value = ior
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = .08
    p.inputs["Transmission Weight"].default_value = glass
    p.inputs["Sheen Weight"].default_value = sheen
    p.inputs["Subsurface Weight"].default_value = soft
    p.inputs["Subsurface Radius"].default_value = (.12, .06, .04)
    if glow:
        p.inputs["Emission Color"].default_value = (*_rgb(code), 1)
        p.inputs["Emission Strength"].default_value = glow
    where = node.new("ShaderNodeTexCoord")
    fine = node.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = grain
    fine.inputs["Detail"].default_value = 9
    fine.inputs["Roughness"].default_value = .62
    link.new(where.outputs["Object"], fine.inputs["Vector"])
    ramp = node.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = .32, .7
    ramp.inputs["To Min"].default_value = max(.02, rough * (1 - wear * .55))
    ramp.inputs["To Max"].default_value = min(1, rough * (1 + wear))
    link.new(fine.outputs["Fac"], ramp.inputs["Value"])
    link.new(ramp.outputs["Result"], p.inputs["Roughness"])
    if second:
        turn = node.new("ShaderNodeMapping")
        turn.inputs["Scale"].default_value = stretch or (1, 1, 1)
        streak = node.new("ShaderNodeTexNoise")
        streak.inputs["Scale"].default_value = 3.2
        streak.inputs["Detail"].default_value = 8
        streak.inputs["Distortion"].default_value = .5
        mix = node.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        level = node.new("ShaderNodeMapRange")
        level.inputs["From Min"].default_value, level.inputs["From Max"].default_value = (.50, .52) if sharp else (.38, .64)
        mix.inputs[6].default_value, mix.inputs[7].default_value = (*_rgb(code), 1), (*_rgb(second), 1)
        link.new(where.outputs["Object"], turn.inputs["Vector"])
        link.new(turn.outputs["Vector"], streak.inputs["Vector"])
        link.new(streak.outputs["Fac"], level.inputs["Value"])
        link.new(level.outputs["Result"], mix.inputs[0])
        link.new(mix.outputs[2], p.inputs["Base Color"])
    if bump:
        lift = node.new("ShaderNodeBump")
        lift.inputs["Strength"].default_value = min(1, bump)
        lift.inputs["Distance"].default_value = .02
        link.new(fine.outputs["Fac"], lift.inputs["Height"])
        link.new(lift.outputs["Normal"], p.inputs["Normal"])
    _materials[key] = m
    return m


def steel(code="#b9c0c8", rough=.28): return mat(code, rough, 1, wear=.3, bump=.04, grain=5)
def zinc(): return mat("#b4bec6", .34, 1, wear=.4, bump=.10, grain=5, second="#98a4ac", stretch=(1.6, 1.6, 1.6))
def chrome(): return mat("#e8edf2", .07, 1, wear=.6)
def iron(code="#2a2a2e", rough=.5): return mat(code, rough, .85, wear=.6, bump=.35, grain=26)
def brass(rough=.24): return mat("#e0aa48", rough, 1, wear=.4, bump=.03)
def copper(): return mat("#d07a4a", .28, 1, wear=.4, bump=.05, second="#a0522e")
def gold(rough=.16): return mat("#ffc24a", rough, 1, wear=.7)
def paint(code, rough=.3): return mat(code, rough, 0, coat=.5, wear=.6)
def plastic(code, rough=.35): return mat(code, rough, 0, wear=.5)
def rubber(code="#18181b"): return mat(code, .75, 0, wear=.3, bump=.15, grain=40)
def ceramic(code="#f1ece0"): return mat(code, .12, 0, coat=1, wear=.4, soft=.08)
def paper(code="#efe6d2"): return mat(code, .85, 0, wear=.15, bump=.05, grain=50)
def cloth(code, second=None): return mat(code, .9, 0, wear=.1, bump=.5, grain=60, sheen=.45, second=second, stretch=(3, 3, 3) if second else None)
def leather(code): return mat(code, .42, 0, wear=.6, bump=.35, grain=34)
def wood(code="#8a5a32", dark="#4d2c16", along="z", rough=.42):
    stretch = {"x": (.5, 7, 7), "y": (7, .5, 7), "z": (7, 7, .5)}[along]
    return mat(code, rough, 0, coat=.25, wear=.4, bump=.1, grain=14, second=dark, stretch=stretch)
def glass(code="#eaf4f4", rough=.03): return mat(code, rough, 0, glass=1, wear=.2, ior=1.45)
def liquid(code): return mat(code, .05, 0, glass=.55, ior=1.33)
def neon(code, power=6): return mat(code, .4, glow=power)


# --- Placement -------------------------------------------------------------------

class at:
    """Everything built inside the block is moved and turned (degrees) together."""

    def __init__(self, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
        turn = (Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(ry), 4, "Y")
                @ Matrix.Rotation(math.radians(rx), 4, "X"))
        scale = Matrix.Diagonal((*(s if isinstance(s, tuple) else (s, s, s)), 1))
        self.matrix = Matrix.Translation((x, y, z)) @ turn @ scale

    def __enter__(self): _parents.append(_parents[-1] @ self.matrix)
    def __exit__(self, *_): _parents.pop()


def _place(thing, material, smooth=True):
    if thing.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(thing)
    thing.matrix_world = _parents[-1] @ thing.matrix_world
    if material:
        thing.data.materials.clear()
        thing.data.materials.append(material)
    if smooth and thing.type == "MESH":
        for face in thing.data.polygons:
            face.use_smooth = True
    return thing


def _from_bmesh(bm, material, smooth=True, bevel=0.0, subsurf=0, segments=3, angle=40):
    data = bpy.data.meshes.new("part")
    bm.normal_update()
    bm.to_mesh(data)
    bm.free()
    thing = bpy.data.objects.new("part", data)
    _place(thing, material, smooth)
    if bevel:
        cut = thing.modifiers.new("bevel", "BEVEL")
        cut.width, cut.segments, cut.limit_method = bevel, segments, "ANGLE"
        cut.angle_limit = math.radians(angle)
        cut.harden_normals = False
    if subsurf:
        more = thing.modifiers.new("smooth", "SUBSURF")
        more.levels = more.render_levels = subsurf
    if smooth and not subsurf:
        split = thing.modifiers.new("split", "EDGE_SPLIT")
        split.split_angle = math.radians(34)
    return thing


# --- Shapes ------------------------------------------------------------------------

def box(x, y, z, w, d, h, material, bevel=.02, rx=0, ry=0, rz=0, taper=1.0):
    """Centered on x, y with its underside at z. taper scales the top."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        k = taper if v.co.z > 0 else 1
        v.co = Vector((v.co.x * w * k, v.co.y * d * k, v.co.z * h))
    with at(x, y, z + h / 2, rx, ry, rz):
        return _from_bmesh(bm, material, bevel=bevel)


def cyl(x, y, z, r, h, material, top=None, axis="z", bevel=.012, sides=72):
    """A cylinder or cone starting at the point and running along axis."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r if top is None else top, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h / 2))
    turn = {"z": {}, "x": {"ry": 90}, "y": {"rx": -90}, "-y": {"rx": 90}, "-x": {"ry": -90}}[axis]
    with at(x, y, z, **turn):
        return _from_bmesh(bm, material, bevel=bevel)


def ball(x, y, z, r, material, squash=(1, 1, 1), rx=0, ry=0, rz=0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=36, radius=r)
    with at(x, y, z, rx, ry, rz, squash):
        return _from_bmesh(bm, material)


def ring(x, y, z, r, thick, material, rx=0, ry=0, rz=0, squash=(1, 1, 1)):
    points = [(r * math.cos(TAU * i / 48), r * math.sin(TAU * i / 48), 0) for i in range(48)]
    with at(x, y, z, rx, ry, rz, squash):
        return tube(points, thick, material, loop=True)


def _spline(points, loop=False, steps=10):
    """Catmull-Rom through the points."""
    points = [Vector(p) for p in points]
    if len(points) < 3 and not loop:
        return points
    out, n = [], len(points)
    for i in range(n if loop else n - 1):
        a, b, c, d = (points[(i + k) % n] if loop else points[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2))
        for s in range(steps):
            t = s / steps
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not loop:
        out.append(points[-1])
    return out


def lathe(profile, material, sides=96, thick=0.0, smooth=False, x=0, y=0, z=0, turn=TAU, bevel=0.0):
    """Spin (radius, height) points around Z. thick turns the skin into a wall."""
    if smooth:
        profile = [(p.x, p.y) for p in _spline([(r, h, 0) for r, h in profile])]
    bm = bmesh.new()
    rows = []
    for r, h in profile:
        rows.append([bm.verts.new((max(r, 1e-4) * math.cos(turn * i / sides), max(r, 1e-4) * math.sin(turn * i / sides), h)) for i in range(sides)])
    for low, high in zip(rows, rows[1:]):
        for i in range(sides if turn == TAU else sides - 1):
            j = (i + 1) % sides
            bm.faces.new((low[i], low[j], high[j], high[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    with at(x, y, z):
        thing = _from_bmesh(bm, material)
    if thick:
        wall = thing.modifiers.new("wall", "SOLIDIFY")
        wall.thickness, wall.offset = thick, 0
        thing.modifiers.move(len(thing.modifiers) - 1, 0)
        soft = thing.modifiers.new("lip", "BEVEL")
        soft.width, soft.segments, soft.limit_method = thick * .3, 3, "ANGLE"
        thing.modifiers.move(len(thing.modifiers) - 1, 1)
    return thing


def tube(points, r, material, loop=False, smooth=True, part=(0, 1)):
    """A round bar through 3D points. r may be a list, one radius per point. part keeps a stretch of it."""
    curve = bpy.data.curves.new("tube", "CURVE")
    curve.dimensions, curve.fill_mode = "3D", "FULL"
    curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps = 1, 6, True
    track = points if not smooth else _spline(points, loop)
    sizes = r if isinstance(r, (list, tuple)) else [r] * len(points)
    line = curve.splines.new("POLY")
    whole, skip = len(track), int(part[0] * (len(track) - 1))
    track = track[skip:int(part[1] * (len(track) - 1)) + 1]
    line.points.add(len(track) - 1)
    for i, p in enumerate(track):
        line.points[i].co = (*p, 1)
        spot = (i + skip) / max(1, whole - 1) * (len(sizes) - 1)
        k = min(int(spot), len(sizes) - 2) if len(sizes) > 1 else 0
        line.points[i].radius = sizes[k] + (sizes[min(k + 1, len(sizes) - 1)] - sizes[k]) * (spot - k)
    line.use_cyclic_u = loop
    line.use_smooth = True
    thing = bpy.data.objects.new("tube", curve)
    return _place(thing, material)


def slab(points, depth, material, bevel=.015, smooth=False, y=0, holes=(), segments=3):
    """A flat outline in X, Z pushed out along Y. The front face sits at y - depth / 2."""
    curve = bpy.data.curves.new("slab", "CURVE")
    curve.dimensions, curve.fill_mode = "2D", "BOTH"
    curve.extrude, curve.bevel_depth, curve.bevel_resolution = max(depth / 2 - bevel, 0), bevel, segments
    curve.offset = -bevel
    for outline in (points, *holes):
        track = _spline([(px, pz, 0) for px, pz in outline], True, 8) if smooth or outline is not points else [Vector((px, pz, 0)) for px, pz in outline]
        line = curve.splines.new("POLY")
        line.points.add(len(track) - 1)
        for i, p in enumerate(track):
            line.points[i].co = (p.x, p.y, 0, 1)
        line.use_cyclic_u = True
    thing = bpy.data.objects.new("slab", curve)
    with at(0, y, 0, rx=90):
        return _place(thing, material)


def disc(x, z, r, depth, material, y=0, bevel=.012, hole=0.0):
    """A coin facing the camera."""
    circle = lambda s: [(x + s * math.cos(TAU * i / 64), z + s * math.sin(TAU * i / 64)) for i in range(64)]
    return slab(circle(r), depth, material, bevel, y=y, holes=[circle(hole)[::4]] if hole else ())


def puff(points, depth, material, y=0, smooth=True, detail=70, power=.5, lumps=.0):
    """A stuffed shape: flat outline, fat middle. For gloves, socks and bears."""
    outline = [(p.x, p.y) for p in _spline([(a, b, 0) for a, b in points], True, 8)] if smooth else points
    xs, zs = [p[0] for p in outline], [p[1] for p in outline]
    x0, z0, span = min(xs), min(zs), max(max(xs) - min(xs), max(zs) - min(zs))
    step = span / detail

    def inside(px, pz):
        hit, j = False, len(outline) - 1
        for i in range(len(outline)):
            (ax, az), (bx, bz) = outline[i], outline[j]
            if (az > pz) != (bz > pz) and px < (bx - ax) * (pz - az) / (bz - az) + ax:
                hit = not hit
            j = i
        return hit

    def nearest(px, pz):
        best, spot = 1e9, None
        for (ax, az), (bx, bz) in zip(outline, outline[1:] + outline[:1]):
            dx, dz = bx - ax, bz - az
            t = max(0, min(1, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz + 1e-12)))
            d = math.hypot(px - ax - t * dx, pz - az - t * dz)
            if d < best:
                best, spot = d, (ax + t * dx, az + t * dz)
        return spot

    def edge(px, pz):
        best = 1e9
        for (ax, az), (bx, bz) in zip(outline, outline[1:] + outline[:1]):
            dx, dz = bx - ax, bz - az
            t = max(0, min(1, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz + 1e-12)))
            best = min(best, math.hypot(px - ax - t * dx, pz - az - t * dz))
        return best

    bm = bmesh.new()
    front, back = {}, {}
    cols, rows = int((max(xs) - x0) / step) + 3, int((max(zs) - z0) / step) + 3
    for i in range(cols):
        for k in range(rows):
            px, pz = x0 + (i - 1) * step, z0 + (k - 1) * step
            if inside(px, pz):
                d = min(edge(px, pz) / (depth * .9), 1)
                h = depth / 2 * (1 - (1 - d) ** 2) ** power
                if lumps:
                    h *= 1 + lumps * noise.noise(Vector((px * 5 / span * 2, pz * 5 / span * 2, 1.7)))
                front[i, k] = bm.verts.new((px, y - h, pz))
                back[i, k] = bm.verts.new((px, y + h, pz))
    for side, order in ((front, (0, 1, 2, 3)), (back, (3, 2, 1, 0))):
        for i, k in list(side):
            quad = [(i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)]
            if all(q in side for q in quad):
                bm.faces.new([side[quad[o]] for o in order])
    # Sew the two halves together around the rim.
    rims = []
    for side in (front, back):
        rims.append({spot: side[spot] for spot in side if any((spot[0] + a, spot[1] + b) not in side for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))})
    for spot in rims[0]:
        px, pz = nearest(rims[0][spot].co.x, rims[0][spot].co.z)
        middle = Vector((px, y, pz))
        rims[0][spot].co = middle
        rims[1][spot].co = middle
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=step * .02)
    for _ in range(2):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _from_bmesh(bm, material, subsurf=1)


def words(text, size, material, x=0, y=0, z=0, depth=.01, face="BarlowCondensed-Bold", rx=0, ry=0, rz=0, wide=None):
    """Raised lettering facing the camera, centered on the point."""
    curve = bpy.data.curves.new("words", "FONT")
    curve.body, curve.size, curve.extrude = text, size, depth
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.bevel_depth = min(depth * .4, .004)
    # The game's own type is in assets/fonts, lettering that only props use is in tools/studio/fonts.
    here = next(p for p in (Path(FONTS), Path(__file__).parent / "fonts") if (p / f"{face}.ttf").exists())
    curve.font = bpy.data.fonts.load(str(here / f"{face}.ttf"), check_existing=True)
    if wide:
        bpy.context.view_layer.update()
        thing = bpy.data.objects.new("probe", curve)
        bpy.context.scene.collection.objects.link(thing)
        bpy.context.view_layer.update()
        if thing.dimensions.x > wide:
            curve.size *= wide / thing.dimensions.x
        bpy.data.objects.remove(thing)
    thing = bpy.data.objects.new("words", curve)
    with at(x, y, z, rx, ry, rz):
        with at(rx=90):
            return _place(thing, material)


def helix(x, y, z, r, h, turns, thick, material, r2=None):
    steps = int(turns * 24)
    points = [(x + (r + ((r2 if r2 is not None else r) - r) * i / steps) * math.cos(TAU * turns * i / steps),
               y + (r + ((r2 if r2 is not None else r) - r) * i / steps) * math.sin(TAU * turns * i / steps),
               z + h * i / steps) for i in range(steps + 1)]
    return tube(points, thick, material, smooth=False)


def sheet(shape, material, nu=48, nv=48, thick=.02, u=(0, 1), v=(0, 1), lift=0.0, loop=False, bevel=False):
    """A curved surface. shape(u, v) gives a point. u and v cut out a patch, lift raises it, for printing on it."""
    def spot(a, b):
        p = Vector(shape(a, b))
        if lift:
            e = 1e-3
            across, down = Vector(shape(a + e, b)) - Vector(shape(a - e, b)), Vector(shape(a, b + e)) - Vector(shape(a, b - e))
            p += across.cross(down).normalized() * lift
        return p

    bm = bmesh.new()
    grid = [[bm.verts.new(spot(u[0] + (u[1] - u[0]) * i / nu, v[0] + (v[1] - v[0]) * k / nv)) for k in range(nv + 1)] for i in range(nu if loop else nu + 1)]
    for i in range(nu):
        a, b = grid[i], grid[(i + 1) % len(grid)]
        for k in range(nv):
            bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    thing = _from_bmesh(bm, material)
    if thick:
        wall = thing.modifiers.new("wall", "SOLIDIFY")
        wall.thickness, wall.offset = thick, 0
        thing.modifiers.move(len(thing.modifiers) - 1, 0)
    return thing


def loft(outline, levels, material, bevel=0.0, subsurf=0):
    """Stack scaled copies of a floor plan. outline is (x, y) points; levels are (z, sx, sy, dx, dy)."""
    bm = bmesh.new()
    rows = []
    for level in levels:
        z, sx, sy, dx, dy = (*level, *(1, 1, 0, 0)[len(level) - 1:]) if len(level) < 5 else level
        rows.append([bm.verts.new((px * sx + dx, py * sy + dy, z)) for px, py in outline])
    n = len(outline)
    for low, high in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((low[i], low[(i + 1) % n], high[(i + 1) % n], high[i]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _from_bmesh(bm, material, bevel=bevel, subsurf=subsurf)


def rrect(w, h, r, x=0, z=0, n=6):
    """Outline of a rounded rectangle centered on x, z."""
    out = []
    for cx, cz, start in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(start + 90 * i / n)
            out.append((x + cx + r * math.cos(a), z + cz + r * math.sin(a)))
    return out


def circle(r, x=0, z=0, n=48, sx=1, sz=1, start=0, end=360):
    full = end - start == 360
    return [(x + r * sx * math.cos(math.radians(start + (end - start) * i / (n if full else n - 1))),
             z + r * sz * math.sin(math.radians(start + (end - start) * i / (n if full else n - 1)))) for i in range(n)]


def star(points, r1, r2, x=0, z=0):
    return [(x + (r1 if i % 2 == 0 else r2) * math.sin(math.pi * i / points), z + (r1 if i % 2 == 0 else r2) * math.cos(math.pi * i / points)) for i in range(points * 2)]


def knit(code): return mat(code, .95, 0, wear=.1, bump=.9, grain=34, sheen=.6)
def terracotta(): return mat("#b5603a", .8, 0, wear=.2, bump=.25, grain=18, second="#8e4426", stretch=(2, 2, 2))
def dark(): return mat("#060607", .7, 0, wear=.1)
def cork_(): return mat("#c99b66", .85, 0, wear=.1, bump=.7, grain=24, second="#7d5230", stretch=(4, 4, 4))


FONTS = ""
