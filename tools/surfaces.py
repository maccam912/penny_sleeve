"""Bakes the tabletops, foil patterns, wrapper creases and crumpled wrappers.
  python3 tools/surfaces.py [tables|foil|crease|litter ...]
"""
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/art"
SETS = ["house", "garage", "gas", "lost", "good"]
TW, TH = 1080, 2160


def noise(shape, sigma, rng, wrap=False):
    field = gaussian_filter(rng.standard_normal(shape), sigma, mode="wrap" if wrap else "reflect")
    return field / field.std()


def color(hex_code):
    return np.array([int(hex_code[i:i + 2], 16) for i in (1, 3, 5)], float)


def finish(name, image, rng, grain=1.6):
    """Overhead lamp in the upper middle, falling off toward the edges."""
    yy, xx = np.mgrid[0:TH, 0:TW]
    lamp = np.exp(-(((xx - TW * .46) / (TW * .85)) ** 2 + ((yy - TH * .40) / (TH * .52)) ** 2))
    image = image * (.42 + .82 * lamp)[..., None] + rng.standard_normal((TH, TW, 1)) * grain
    Image.fromarray(np.clip(image, 0, 255).astype(np.uint8)).save(OUT / f"table_{name}.webp", quality=88, method=5)


def flecks(image, rng, colors, count, size, opacity):
    layer = Image.fromarray(np.clip(image, 0, 255).astype(np.uint8)).convert("RGB")
    draw = ImageDraw.Draw(layer, "RGBA")
    for _ in range(count):
        x, y = rng.uniform(0, TW), rng.uniform(0, TH)
        tone = tuple(int(c) for c in color(colors[rng.integers(len(colors))]))
        n = rng.integers(4, 7)
        turn = rng.uniform(0, 6.28)
        r = rng.uniform(*size)
        points = [(x + r * rng.uniform(.6, 1.2) * np.cos(turn + 6.28 * i / n), y + r * rng.uniform(.4, .9) * np.sin(turn + 6.28 * i / n)) for i in range(n)]
        draw.polygon(points, fill=tone + (int(255 * opacity),))
    return np.asarray(layer, float)


def wood(rng, dark, light, seams):
    across = noise((TH, TW), (90, 3.2), rng, True) * .5 + noise((TH, TW), (200, 11), rng, True) * .7 + noise((TH, TW), (28, .8), rng, True) * .26
    shade = np.zeros(TW)
    edges = [int(TW * s) for s in seams]
    for i, (a, b) in enumerate(zip([0] + edges, edges + [TW])):
        across[:, a:b] = np.roll(across[:, a:b], rng.integers(0, TH), axis=0) + rng.uniform(-.45, .45)
    rings = .5 + .5 * np.sin(across * 3.0)
    mix = np.clip(.5 + across * .17 + rings * .12, 0, 1)[..., None]
    image = color(dark) * (1 - mix) + color(light) * mix
    for x in edges:
        image[:, x - 2:x + 2] *= .42
        image[:, x + 2:x + 4] *= 1.13
    return image


def tables():
    """Dark and quiet, so the cards are the brightest thing on them. One texture per box, plus the shelf."""
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[0:TH, 0:TW]
    finish("shelf", wood(rng, "#17120f", "#3a2a20", [.2, .42, .63, .83]), rng, 1.0)
    # A stained oak kitchen table.
    finish("house", wood(rng, "#10161e", "#26364a", [.27, .52, .77]), rng, 1.0)
    # A steel workbench, brushed and scratched.
    image = color("#33322f") + (noise((TH, TW), (.7, 60), rng) * 4 + noise((TH, TW), 90, rng) * 4 + noise((TH, TW), 12, rng) * 1.6)[..., None]
    layer = Image.fromarray(np.clip(image, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(layer, "RGBA")
    for _ in range(120):
        x, y, a = rng.uniform(0, TW), rng.uniform(0, TH), rng.normal(0, .5)
        d = rng.exponential(110) + 20
        draw.line([x, y, x + d * np.cos(a), y + d * np.sin(a)], fill=(220, 210, 190, int(rng.uniform(8, 34))), width=1)
    for x, y in ((250, 1540), (820, 520)):
        for k in range(5):
            draw.arc([x - 96 - k, y - 96 - k, x + 96 + k, y + 96 + k], 20, 330, fill=(0, 0, 0, 30), width=6)
    finish("garage", np.asarray(layer, float), rng, 1.4)
    # A gas station counter, black with a little galaxy in it.
    image = np.ones((TH, TW, 3)) * color("#191426") + noise((TH, TW), 80, rng)[..., None] * 2
    image = flecks(image, rng, ["#2c2344", "#0c0a14"], 9000, (2, 7), .5)
    finish("gas", flecks(image, rng, ["#b04a8c", "#4a8cb0", "#8a7ab8", "#c8c0e0"], 2200, (1, 2.8), .4), rng, 1.0)
    # Lost and found, on office carpet tiles.
    image = np.ones((TH, TW, 3)) * color("#262338")
    nap = np.where((xx // 360 + yy // 360) % 2, noise((TH, TW), (7, .9), rng), noise((TH, TW), (.9, 7), rng)) * 3.4
    image += (noise((TH, TW), .8, rng) * 4 + noise((TH, TW), 3, rng) * 2 + nap)[..., None]
    image[(xx % 360 < 3) | (yy % 360 < 3)] *= .6
    finish("lost", image, rng, 1.2)
    # The good stuff gets damask.
    step = 180
    u, v = ((xx + (yy // step % 2) * step / 2) % step - step / 2) / step * 2, (yy % step - step / 2) / step * 2
    r, a = np.hypot(u, v), np.arctan2(v, u)
    motif = (r < .34 + .20 * np.abs(np.cos(2 * a)) ** .6 + .10 * np.cos(8 * a)) & (r > .13) | (np.abs(r - .84) < .028) & (np.abs(np.sin(2 * a)) > .35)
    motif = gaussian_filter(motif.astype(float), 1.1)
    image = color("#0c211d") * (1 - motif[..., None]) + color("#143630") * motif[..., None]
    image += (noise((TH, TW), (2.4, .8), rng) * 1.6 + noise((TH, TW), 70, rng) * 2)[..., None]
    finish("good", image, rng, 1.0)


def cells(size, count, rng, drift=None):
    """Tiling Voronoi. Returns nearest cell id, and distance to the nearest edge."""
    seeds = rng.uniform(0, size, (count, 2)) if drift is None else drift
    around = np.concatenate([seeds + np.array([dx, dy]) * size for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    yy, xx = np.mgrid[0:size, 0:size]
    dist, index = cKDTree(around).query(np.stack([xx, yy], -1).reshape(-1, 2), k=2)
    return index[:, 0].reshape(size, size) % count, (dist[:, 1] - dist[:, 0]).reshape(size, size), seeds


def foil():
    """RG: which way each bit of foil faces. B: glitter."""
    size = 512
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    for number, name in enumerate(SETS):
        rng = np.random.default_rng(40 + number)
        if name == "house":  # cosmos: discs of every size
            angle, tone = np.full((size, size), .6), np.zeros((size, size))
            for _ in range(150):
                cx, cy, r = rng.uniform(0, size), rng.uniform(0, size), rng.choice([7, 11, 17, 28, 44], p=[.3, .3, .2, .14, .06])
                dx, dy = (xx - cx + size / 2) % size - size / 2, (yy - cy + size / 2) % size - size / 2
                inside = np.hypot(dx, dy) < r
                angle[inside] = np.arctan2(dy, dx)[inside] + rng.uniform(0, 6.28)
                tone[inside] = rng.uniform(.3, 1)
        elif name == "garage":  # cracked ice
            ids, edge, _ = cells(size, 90, rng)
            angle, tone = rng.uniform(0, 6.28, 90)[ids], np.where(edge < 2.2, 1, rng.uniform(0, .55, 90)[ids])
        elif name == "gas":  # neon tubes
            lane = (xx + yy + 26 * np.sin(2 * np.pi * (xx - yy) / size * 2)) % 64
            angle, tone = lane / 64 * 6.28, np.exp(-((lane - 32) / 5) ** 2)
        elif name == "lost":  # confetti
            angle, tone = np.full((size, size), 2.2), np.zeros((size, size))
            for _ in range(420):
                cx, cy, w, h, t = rng.uniform(0, size), rng.uniform(0, size), rng.uniform(4, 9), rng.uniform(10, 24), rng.uniform(0, 3.14)
                dx, dy = (xx - cx + size / 2) % size - size / 2, (yy - cy + size / 2) % size - size / 2
                inside = (np.abs(dx * np.cos(t) + dy * np.sin(t)) < w) & (np.abs(-dx * np.sin(t) + dy * np.cos(t)) < h)
                angle[inside], tone[inside] = rng.uniform(0, 6.28), rng.uniform(.3, 1)
        else:  # argyle facets
            p, q = ((xx + yy) % 64) / 64, ((xx - yy) % 64) / 64
            quadrant = (p > .5).astype(int) * 2 + (q > .5)
            angle = quadrant * 1.5708 + .4 + ((xx + yy) // 64 + (xx - yy) // 64) % 3 * .5
            tone = np.maximum(np.exp(-(np.minimum(p, 1 - p) * 26) ** 2), np.exp(-(np.minimum(q, 1 - q) * 26) ** 2))
        glitter = np.zeros((size, size))
        spots = rng.integers(0, size, (900, 2))
        glitter[spots[:, 0], spots[:, 1]] = rng.uniform(.4, 1, 900)
        glitter = np.clip(gaussian_filter(glitter, .8, mode="wrap") * 5, 0, 1)
        rgb = np.stack([.5 + .5 * np.cos(angle), .5 + .5 * np.sin(angle), np.maximum(tone * .55, glitter)], -1)
        Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(OUT / f"foil_{name}.png", optimize=True)


def crease():
    """Wrapper creases. RG is the surface normal, B the height."""
    size = 512
    rng = np.random.default_rng(3)
    height = np.zeros((size, size))
    for count, tall, soft in ((11, 1.0, 5), (30, .55, 2.6), (80, .22, 1.4)):
        ids, edge, seeds = cells(size, count, rng)
        yy, xx = np.mgrid[0:size, 0:size]
        tilt = rng.normal(0, 1, (count, 2))
        dx = (xx - seeds[ids][..., 0] + size / 2) % size - size / 2
        dy = (yy - seeds[ids][..., 1] + size / 2) % size - size / 2
        plane = (dx * tilt[ids][..., 0] + dy * tilt[ids][..., 1]) / (size / np.sqrt(count))
        height += gaussian_filter(plane + np.exp(-(edge / 9) ** 2) * .8, soft, mode="wrap") * tall
    gy, gx = (np.roll(height, -1, k) - np.roll(height, 1, k) for k in (0, 1))
    scale = 3.0 * np.std(np.hypot(gx, gy))
    level = (height - height.min()) / np.ptp(height)
    rgb = np.stack([.5 + .5 * np.clip(gx / scale, -1, 1), .5 + .5 * np.clip(gy / scale, -1, 1), level], -1)
    Image.fromarray((rgb * 255).astype(np.uint8)).save(OUT / "crease.png", optimize=True)


def litter():
    """Fifteen balled-up wrappers, three from each box, in one sheet."""
    size = 440
    page = Image.new("RGBA", (5 * 220, 3 * 220))
    for column, name in enumerate(SETS):
        wrap = np.asarray(Image.open(OUT / f"pack_{name}.webp").convert("RGB"), float)
        for variant in range(3):
            rng = np.random.default_rng(column * 10 + variant)
            yy, xx = np.mgrid[0:size, 0:size]
            u, v = (xx - size / 2) / (size / 2), (yy - size / 2) / (size / 2)
            r, a = np.hypot(u, v * rng.uniform(1.05, 1.3)), np.arctan2(v, u)
            spokes = rng.integers(11, 16)
            rim = np.interp((a + np.pi) / (2 * np.pi) * spokes, np.arange(spokes + 1), np.append(q := rng.uniform(.62, .93, spokes), q[0]))
            count = 46
            seeds = rng.uniform(-1, 1, (count, 2))
            dist, index = cKDTree(seeds).query(np.stack([u, v], -1).reshape(-1, 2), k=2)
            ids, edge = index[:, 0].reshape(size, size), (dist[:, 1] - dist[:, 0]).reshape(size, size)
            tilt = rng.normal(0, .55, (count, 2))
            shift, turn = rng.uniform(120, [840, 520], (count, 2)), rng.uniform(0, 6.28, count)
            px = u * np.cos(turn[ids]) - v * np.sin(turn[ids])
            py = u * np.sin(turn[ids]) + v * np.cos(turn[ids])
            where = [np.clip(shift[ids][..., 0] + py * 330, 70, 880), np.clip(shift[ids][..., 1] + px * 330, 5, 634)]
            paint = np.stack([map_coordinates(wrap[..., c], where, order=1) for c in range(3)], -1)
            silver = rng.random(count) < .17
            paint[silver[ids]] = [196, 204, 214]
            nx, ny = tilt[ids][..., 0] + u * .75, tilt[ids][..., 1] + v * .75
            light = -(nx * .55 + ny * .8)
            shine = np.exp(-((light - .75) / .22) ** 2)
            fold = np.exp(-(edge / .018) ** 2)
            image = paint * (.70 + .42 * np.clip(light, -1, 1))[..., None] + (shine * 92 + fold * 46 * (light > 0) - fold * 46 * (light <= 0))[..., None]
            image *= (1 - .42 * np.clip(r / rim, 0, 1) ** 4)[..., None]
            alpha = np.clip((rim - r) * size / 3, 0, 1) * 255
            ball = Image.fromarray(np.dstack([np.clip(image, 0, 255), alpha]).astype(np.uint8), "RGBA").resize((220, 220), Image.LANCZOS)
            page.paste(ball, (column * 220, variant * 220))
    page.save(OUT / "litter.png", optimize=True)


if __name__ == "__main__":
    for job in sys.argv[1:] or ["tables", "foil", "crease", "litter"]:
        {"tables": tables, "foil": foil, "crease": crease, "litter": litter}[job]()
