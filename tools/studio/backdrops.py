"""Paints the thirty settings that stand behind the cards.

  python3 tools/studio/backdrops.py [set[:row] ...]

Each one is 900 x 1260, larger than the card, so it can slide when the phone tilts.
Writes assets/cards/back_<set>_<row>.webp. Colors come from looks.json, which also
lights the object on the same card.
"""
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
W, H = 900, 1260
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
U, V = X / W - .5, Y / H  # U is centered, V runs down
ASPECT = H / W


def rgb(code):
    return np.array([int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) ** 2.2


def fbm(rng, cells=4, octaves=6, gain=.52, stretch=(1, 1), warp=0.0):
    """Cloudy noise from 0 to 1. stretch is (across, down)."""
    total, weight = np.zeros((H, W), np.float32), 0
    for o in range(octaves):
        n = cells * 2 ** o
        grid = rng.random((max(4, int(n * ASPECT / stretch[1])) + 4, max(4, int(n / stretch[0])) + 4)).astype(np.float32)
        rows = np.linspace(1, grid.shape[0] - 3, H, dtype=np.float32)
        cols = np.linspace(1, grid.shape[1] - 3, W, dtype=np.float32)
        layer = ndimage.map_coordinates(grid, np.meshgrid(rows, cols, indexing="ij"), order=3 if n < 80 else 1, mode="reflect")
        total += layer * gain ** o
        weight += gain ** o
    total /= weight
    if warp:
        a, b = fbm(rng, cells, 3), fbm(rng, cells, 3)
        total = ndimage.map_coordinates(total, [Y + (a - .5) * warp * H, X + (b - .5) * warp * W], order=1, mode="reflect")
    low, high = np.percentile(total, (1, 99))
    return np.clip((total - low) / (high - low), 0, 1)


def glow(x, y, r, power=2.0):
    d = np.hypot(U - x, (V - y) * ASPECT) / r
    return np.exp(-d ** power)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


class Paint:
    def __init__(self, look, seed):
        self.rng = np.random.default_rng(seed)
        self.deep, self.mid, self.hot = rgb(look["deep"]), rgb(look["mid"]), rgb(look["hot"])
        self.left, self.right = rgb(look["left"]), rgb(look["right"])
        self.c = np.ones((H, W, 3), np.float32) * self.deep

    def light(self, amount, color, power=1.0):
        self.c += amount[..., None] * color * power

    def cover(self, mask, color):
        self.c = mix(self.c, np.ones_like(self.c) * color, mask)

    def sparks(self, count, color, area=(0, 1), size=(1.0, 3.4), streak=0.0, angle=-80, power=3.0, soft=.6, rise=1.6):
        """Embers, dust or stars. streak draws them as short trails."""
        big = Image.new("F", (W * 2, H * 2), 0)
        pen = ImageDraw.Draw(big)
        for _ in range(count):
            x, y = self.rng.random() * W * 2, (area[0] + (area[1] - area[0]) * self.rng.random() ** (1 / rise)) * H * 2
            r = size[0] + (size[1] - size[0]) * self.rng.random() ** 3
            b = .25 + .75 * self.rng.random() ** 2
            if streak:
                a = math.radians(angle + self.rng.normal() * 9)
                n = streak * (.4 + self.rng.random()) * r
                pen.line([(x, y), (x + math.cos(a) * n, y + math.sin(a) * n)], fill=b, width=max(1, int(r)))
            else:
                pen.ellipse([x - r, y - r, x + r, y + r], fill=b)
        dot = np.asarray(big.resize((W, H), Image.BOX))
        halo = ndimage.gaussian_filter(dot, 7) * 5
        dot = ndimage.gaussian_filter(dot, soft)
        self.light(dot, color * .5 + .5, power)
        self.light(halo, color, power * .5)

    def bokeh(self, count, colors, area=(0, 1), size=(14, 60), power=.5):
        for i in range(count):
            r = size[0] + (size[1] - size[0]) * self.rng.random() ** 1.8
            x, y = self.rng.random() * W, (area[0] + (area[1] - area[0]) * self.rng.random()) * H
            d = np.hypot(X - x, Y - y)
            disc = step(r + 2.5, r - 2.5, d) * (.55 + .45 * step(r * .55, r, d))
            self.light(disc, colors[i % len(colors)], power * (.25 + .75 * self.rng.random()))

    def ridges(self, base, height, count, near, far, rough=3, jag=.5, fog=None):
        """Mountain layers, far to near, each fading into fog at its foot."""
        for i in range(count):
            t = i / max(1, count - 1)
            line = np.zeros(W, np.float32)
            for o in range(8):
                n = int(rough * 2 ** o * (1 + t * .3)) + 4
                knots = self.rng.random(n + 4)
                line += np.interp(np.linspace(1, n, W), np.arange(n + 4), np.abs(knots * 2 - 1) if o < 3 else knots) * jag ** o
            line = (line - line.min()) / (line.max() - line.min())
            top = base + t * height * .9 - line * height * (.6 + .5 * t)
            mask = step(-.0012, .0012, V - top[None, :])
            tone = far * (1 - t) + near * t
            lit = np.clip(1 - (V - top[None, :]) / (.16 + .1 * t), 0, 1) ** 1.5
            grain = fbm(self.rng, 9, 5, .6)
            self.c = mix(self.c, tone * (.35 + .65 * lit * (.55 + .9 * grain))[..., None], mask)
            if fog is not None:
                haze = np.clip((V - top[None, :]) / .22, 0, 1) * mask * (1 - t * .55)
                self.c = mix(self.c, np.ones_like(self.c) * fog, haze * .75 * (.6 + .5 * fbm(self.rng, 3, 4, stretch=(2.4, 1))))

    def rays(self, x, y, spread=1.0, count=9, power=1.0, color=None, fall=1.2):
        """Light fanning out from a point."""
        angle = np.arctan2((V - y) * ASPECT, U - x)
        n = 512
        beam = np.zeros(n, np.float32)
        for o in range(1, 5):
            k = count * o + 3
            beam += np.interp(np.linspace(0, k, n), np.arange(k + 1), self.rng.random(k + 1)) / o
        beam = np.clip((beam - beam.mean()) / beam.std() * .5 + .3, 0, 1.4)
        streak = np.interp(angle, np.linspace(-math.pi, math.pi, n), beam)
        d = np.hypot(U - x, (V - y) * ASPECT)
        self.light(streak * np.exp(-d * fall) * spread, self.hot if color is None else color, power)

    def finish(self, vignette=.95, floor=.22, exposure=1.0):
        """Bloom, a darker foot for the title to sit on, edge falloff, film grain, tone curve."""
        bright = np.clip(self.c - .55, 0, 3)
        for size, amount in ((10, .3), (40, .28), (120, .22)):
            self.c += np.stack([ndimage.gaussian_filter(bright[..., i], size) for i in range(3)], -1) * amount
        self.c *= (1 - vignette * np.clip(np.hypot(U * 1.25, (V - .42) * 1.05) - .28, 0, 1) ** 1.4)[..., None]
        self.c *= (1 - (1 - floor) * step(.62, 1, V))[..., None]
        out = 1 - np.exp(-np.clip(self.c, 0, None) * exposure)
        out = out ** (1 / 2.2)
        out = out * out * (3 - 2 * out) * .45 + out * .55
        out += self.rng.normal(0, .010, (H, W, 1)).astype(np.float32)
        return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


# --- Scenes -----------------------------------------------------------------------

def smoke(p):
    n, fine = fbm(p.rng, 2, 7, .55, warp=.35), fbm(p.rng, 4, 6, .55, (.7, 1.6), warp=.5)
    p.light(glow(0, .66, .75), p.mid, .9)
    p.light(n ** 2.2 * (glow(-.05, .45, .85) + .12), p.mid, 1.9)
    p.light(np.clip(fine - .45, 0, 1) ** 1.5 * glow(.02, .52, .6), p.hot, 2.2)
    p.light(np.clip(n - .55, 0, 1) * step(.9, .1, V), p.left, .5)
    p.sparks(170, p.hot, (.05, 1), (1.2, 5), power=4)


def hearth(p):
    flame = fbm(p.rng, 4, 6, .5, (.55, 2.2), warp=.22)
    tall = np.clip(1.12 - (1 - V) * 1.15 - np.abs(U) * .55, 0, 1)
    fire = np.clip(flame * 1.25 + tall - 1.0, 0, 1)
    p.light(glow(0, .8, .9), p.mid, 1.1)
    p.light(fire ** 1.1, p.left, 2.2)
    p.light(fire ** 2.6, p.hot, 4.2)
    p.light(fbm(p.rng, 2, 6, warp=.3) ** 2 * step(1, 0, V), p.mid, .35)
    p.sparks(260, p.hot, (0, 1), (1.2, 5.5), streak=5, angle=-86, power=5)


def shafts(p):
    dust = fbm(p.rng, 3, 6, .5, warp=.2)
    p.light(glow(-.28, .02, .95), p.mid, 1.0)
    slant = U + (V - 0) * -.42
    beams = np.zeros((H, W), np.float32)
    for spot, wide, power in ((-.52, .05, .5), (-.36, .09, 1), (-.17, .035, .6), (-.05, .07, .8), (.14, .03, .45), (.27, .055, .5)):
        spread = wide * (1 + V * 1.3)
        beams += np.exp(-((slant - spot) / spread) ** 4) * power
    p.light(beams * np.exp(-V * 1.35) * (.45 + .75 * dust), p.hot, .62)
    p.light(beams * dust ** 2, p.left, .22)
    p.light(np.exp(-((V - .93) / .12) ** 2) * dust, p.mid, .8)
    p.sparks(280, p.hot, (0, 1), (1, 3.6), power=2.4, rise=1)


def ocean(p):
    sky = fbm(p.rng, 2, 7, .55, (1.7, .8), warp=.25)
    line = .64
    p.light(step(line + .02, 0, V) * .5 + .1, p.mid, .55)
    moon = np.hypot(U - .06, (V - .27) * ASPECT)
    p.light(np.exp(-moon * 3.0), p.mid, 2.4)
    p.light(step(.176, .168, moon) * (.72 + .28 * fbm(p.rng, 7, 5)), p.hot, 2.0)
    p.light(np.exp(-np.clip(moon - .17, 0, 9) * 9), p.hot, .55)
    cloud = np.clip(sky - .44, 0, 1) * 2 * step(line, .1, V)
    p.c = mix(p.c, p.deep * 1.2 + (p.mid * .55 + p.hot * .35 * np.exp(-moon * 4)[..., None]), np.clip(cloud * .8, 0, .85))
    water = step(line, line + .002, V)
    depth = np.clip((V - line) / (1 - line), 0, 1)
    wave = fbm(p.rng, 14, 5, .6, (3.4, .5))
    near = fbm(p.rng, 5, 5, .6, (2.6, .5))
    swell = wave * (1 - depth) + near * depth
    glint = np.clip(swell - .5, 0, 1) * 2 * np.exp(-((U - .06) / (.07 + depth * .30)) ** 2)
    sea = p.deep * 1.2 + p.mid * (.1 + .42 * swell[..., None] ** 2) + p.hot * (glint ** 1.3)[..., None] * 1.5
    p.c = mix(p.c, sea, water)
    p.light(np.exp(-np.abs(V - line) * 60), p.mid, 1.2)


def storm(p):
    cloud = fbm(p.rng, 2, 8, .56, (1.5, .9), warp=.4)
    p.light(cloud ** 1.7 * step(.9, 0, V) + .08, p.mid, 1.0)
    p.light(np.clip(cloud - .5, 0, 1) * glow(.2, .18, .6), p.hot, 1.9)
    bolt = Image.new("F", (W * 2, H * 2), 0)
    pen = ImageDraw.Draw(bolt)

    def strike(x, y, end, width, lean):
        while y < end:
            nx, ny = x + p.rng.normal(lean, 24), y + p.rng.uniform(16, 44)
            pen.line([(x, y), (nx, ny)], fill=1, width=max(1, int(width)))
            if p.rng.random() < .13 and width > 2:
                strike(nx, ny, min(end, ny + p.rng.uniform(140, 460)), width * .45, p.rng.choice([-20, 20]))
            x, y, width = nx, ny, width * .985

    strike(W * 1.42, H * .16, H * 1.27, 7, -4)
    line = np.asarray(bolt.resize((W, H), Image.BOX))
    p.light(line, p.hot, 7)
    for s, a in ((5, 9), (22, 14), (80, 22)):
        p.light(ndimage.gaussian_filter(line, s), p.left * .6 + p.hot * .4, a)
    p.ridges(.70, .20, 4, p.deep * 1.1, p.mid * .8, 3, .52, p.mid * .75)


def summit(p):
    p.light(step(.9, 0, V) * .5 + .2, p.mid, .9)
    p.light(glow(0, .42, .5, 1.3), p.hot, 1.25)
    p.light(step(.115, .108, np.hypot(U, (V - .40) * ASPECT)), p.hot, 2.4)
    p.rays(0, .40, 1, 13, .9, fall=1.6)
    streak = fbm(p.rng, 3, 6, .55, (3.2, .7), warp=.1)
    p.light(np.clip(streak - .5, 0, 1) * step(.65, .1, V), p.left, 1.3)
    p.ridges(.63, .17, 4, p.deep * 1.3, p.mid * .9, 3, .55, p.mid * .95 + p.hot * .10)
    bank = fbm(p.rng, 3, 6, .5, (2.2, .8), warp=.12)
    p.c = mix(p.c, p.mid * .8 + p.hot * (.40 * bank ** 2)[..., None], step(.70, .84, V + (bank - .5) * .16) * .85)
    p.sparks(90, p.hot, (0, .8), (1, 3.4), power=2.4)


def forge(p):
    haze = fbm(p.rng, 2, 7, .55, warp=.4)
    p.light(haze ** 2 * .8 + .05, p.mid, .7)
    p.light(glow(.0, .74, .55, 1.4), p.hot, 1.3)
    p.light(glow(-.42, .3, .5) * haze, p.right, .5)
    big = Image.new("F", (W * 2, H * 2), 0)
    pen = ImageDraw.Draw(big)
    for _ in range(420):
        a, v = p.rng.uniform(-math.pi * .98, -math.pi * .02), p.rng.uniform(.25, 1) ** .7
        x, y, dx, dy = W * 1.0, H * 1.50, math.cos(a) * v * 62, math.sin(a) * v * 74
        life = p.rng.integers(6, 34)
        for s in range(life):
            nx, ny = x + dx, y + dy
            if s > life - 7:
                pen.line([(x, y), (nx, ny)], fill=(1 - (life - s) / 9) * p.rng.uniform(.5, 1), width=int(p.rng.integers(1, 5)))
            x, y, dy = nx, ny, dy + 1.9
    line = np.asarray(big.resize((W, H), Image.BOX))
    p.light(line, p.hot, 5)
    p.light(ndimage.gaussian_filter(line, 6), p.left, 5)
    p.light(ndimage.gaussian_filter(line, 30), p.left, 6)


def dunes(p):
    p.light(1 - V * .5, p.mid, .75)
    p.light(glow(.16, .36, .55, 1.3), p.hot, .9)
    p.light(step(.142, .134, np.hypot(U - .16, (V - .33) * ASPECT)), p.hot, 1.9)
    p.light(np.clip(fbm(p.rng, 3, 5, .5, (4, .5)) - .55, 0, 1) * step(.6, .1, V), p.right, 1.3)
    for i in range(6):
        t = i / 5
        x = U + p.rng.uniform(-1, 1)
        crest = .53 + t * .34 - (.075 + .05 * t) * np.sin(x * (3.4 - t) + p.rng.uniform(0, 6)) - .022 * np.sin(x * 9 + i * 2)
        mask = step(-.001, .001, V - crest)
        slope = np.gradient(crest, axis=1) * W
        ripple = np.sin((V - crest) * (330 - 150 * t) + fbm(p.rng, 4, 3) * 9 + x * 8) * .5 + .5
        lit = np.clip(.42 + slope * 1.5, 0, 1) * np.exp(-(V - crest) * 3.4)
        tone = p.deep * 1.4 + p.mid * (.10 + .95 * lit * (.8 + .2 * ripple))[..., None] + p.hot * (lit ** 3 * .42)[..., None]
        haze = np.array(p.mid * .75 + p.hot * .16)
        p.c = mix(p.c, tone * (.35 + .65 * t) + haze * (.65 - .65 * t), mask)
    p.sparks(120, p.hot, (.2, .9), (1, 3), streak=6, angle=-8, power=1.6)


def forest(p):
    fog = fbm(p.rng, 2, 6, .5, (2, 1), warp=.2)
    p.light(glow(.1, .22, .85), p.mid, 1.5)
    p.light(glow(.14, .2, .42), p.hot, .8)
    for layer in range(5):
        t = layer / 4
        mask = np.zeros((H, W), np.float32)
        for _ in range(9 - layer):
            x, w, lean = p.rng.uniform(-.56, .56), (.010 + .034 * t ** 1.4) * p.rng.uniform(.7, 1.3), p.rng.normal(0, .035)
            if layer > 2 and abs(x) < .24:
                x = math.copysign(.24 + abs(x) * .8, x)
            edge = w * (1 + .35 * V + .8 * np.clip(V - .82, 0, 1) * 4) + (fbm(p.rng, 24, 2, .5, (1, 8))[:, :1] - .5) * w * .4
            mask = np.maximum(mask, step(.0022, -.0022, np.abs(U - x - lean * (V - .5)) - edge))
        tone = p.mid * (.50 - .46 * t) + p.deep * (.4 + .8 * t)
        p.cover(mask * (.65 + .35 * t), tone)
        p.light(fog * step(.15, .9, V) * (1 - t * .75), p.mid, .34)
    p.rays(.14, .04, 1, 16, .75, fall=1.05)
    p.sparks(130, p.right, (.2, 1), (1.4, 5), power=3.4)


def stadium(p):
    haze = fbm(p.rng, 3, 6, .5, warp=.2)
    p.light(step(1, 0, V) * .4 + .1, p.mid, .8)
    for side in (-1, 1):
        for row in range(3):
            for col in range(4):
                x, y = side * (.24 + col * .062), .125 + row * .034 + col * .013
                p.light(glow(x, y, .013, 2), p.hot, 7)
                p.light(glow(x, y, .10, 1), p.left, .55)
        angle = np.arctan2(U - side * .33, (V - .16) * ASPECT + 1e-3)
        for aim, wide in ((-side * .50, .16), (-side * .20, .10), (-side * .78, .10)):
            p.light(np.exp(-((angle - aim) / wide) ** 2) * step(.16, .24, V) * np.exp(-V * 1.7) * (.6 + .6 * haze), p.left * .5 + p.hot * .5, .75)
    crowd = p.rng.random((H, W)) ** 40
    p.light(ndimage.gaussian_filter(crowd, .8) * step(.42, .5, V) * step(.66, .6, V), p.hot, 7)
    p.light(np.exp(-((V - .67) / .05) ** 2), p.mid, 1.3)
    p.light(step(.66, .7, V) * np.exp(-(V - .66) * 5) * (.7 + .3 * np.sin(U / np.maximum(V - .55, .02) * 30)), p.right, .30)
    p.sparks(160, p.hot, (0, 1), (1, 3.2), power=1.8, rise=1)


def portal(p):
    n = fbm(p.rng, 3, 6, .55, warp=.4)
    d = np.hypot(U, (V - .40) * ASPECT)
    p.light(np.exp(-d * 2.2) * (.5 + n), p.mid, 1.1)
    for r, w, color, power in ((.40, .0052, p.hot, 7), (.385, .0024, p.right, 5), (.455, .0018, p.right, 2)):
        ring = np.exp(-((d - r) / w) ** 2)
        p.light(ring, color * .6 + .4, power)
        p.light(np.exp(-np.abs(d - r) * 26), color, .85)
    p.light(np.clip(n - .4, 0, 1) * np.exp(-((d - .40) / .15) ** 2), p.hot, 1.6)
    floor = step(.74, .75, V)
    p.c = mix(p.c, p.deep * .8, floor * .75)
    mirror = np.hypot(U, (1.48 - V - .40) * ASPECT * 1.0)
    blur = np.exp(-((mirror - .40) / .022) ** 2) * floor * (.4 + .6 * fbm(p.rng, 20, 3, .5, (4, .4)))
    p.light(blur, p.hot, 1.1)
    p.sparks(130, p.right, (0, 1), (1, 3.6), power=2.6, rise=1)


def aurora(p):
    p.light(step(1, 0, V) * .3 + .04, p.mid, .5)
    p.sparks(420, np.ones(3), (0, .7), (.7, 2.4), power=1.9, rise=1)
    for i in range(4):
        shift = p.rng.uniform(0, 9)
        path = .36 + .11 * np.sin(U * (4 + i) + shift) + .05 * np.sin(U * 11 + shift * 2) + i * .035
        up = path - V
        fold = fbm(p.rng, 16, 4, .6, (.7, 60))
        band = np.where(up > 0, np.exp(-np.clip(up, 0, 9) * 5.2), np.exp(np.clip(up, -9, 0) * 42)) * (.25 + .95 * fold)
        p.light(band * step(-.62, -.1, U * (-1) ** i), p.hot * .75 + p.mid * .6, .85)
        p.light(band * step(.0, .45, up), p.right, 1.5)
    p.ridges(.74, .15, 4, p.deep * 1.5, p.mid * .55, 3, .56, p.mid * .5)
    p.light(np.exp(-((V - .73) / .05) ** 2), p.hot, .10)


def horizon(p):
    line = .60
    p.light(step(0, line, V) ** 2, p.mid, 1.3)
    d = np.hypot(U, (V - .42) * ASPECT)
    sun = step(.302, .297, d)
    gap = np.ones_like(V)
    for i in range(8):
        y, h = .435 + i * .0225, .0022 + i * .0014
        gap *= 1 - step(h + .0009, h - .0009, np.abs(V - y))
    grade = np.clip((V - .2) / .36, 0, 1)[..., None]
    p.light(np.exp(-np.clip(d - .3, 0, 9) * 5), p.left, .75)
    p.c = mix(p.c, (p.hot * 1.9) * (1 - grade) + p.left * 1.5 * grade, sun * gap)
    p.sparks(260, np.ones(3), (0, .5), (.7, 2.2), power=1.6, rise=1)
    p.ridges(line + .004, .085, 2, p.deep * 1.2, p.mid * .45, 6, .5)
    ground = step(line, line + .001, V)
    z = 1 / np.clip(V - line, 1e-3, 1)
    p.c = mix(p.c, p.deep * .7 + p.mid * .1, ground)
    across = np.abs(((U * z * .62) % 1) - .5)
    down = np.abs(((z * .52) % 1) - .5)
    wide = np.clip(z * .0052, .005, .45)
    grid = np.clip(np.exp(-((.5 - across) / wide) ** 2) + np.exp(-((.5 - down) / (wide * 2.1)) ** 2), 0, 1) * ground
    p.light(grid * np.clip(1.2 - z * .03, .12, 1), p.left, 2.3)
    p.light(np.exp(-np.abs(V - line) * 42), p.left, 1.1)


def highway(p):
    line = .50
    p.light(np.exp(-np.abs(V - line) * 5.5), p.mid, 1.5)
    p.light(glow(0, line, .5, 1.1), p.hot, .55)
    p.sparks(320, np.ones(3), (0, .46), (.7, 2.2), power=1.5, rise=1)
    p.ridges(line + .01, .06, 2, p.deep, p.mid * .4, 5, .5)
    ground = step(line, line + .001, V)
    p.c = mix(p.c, p.deep * .9 + p.mid * .05, ground)
    z = np.clip(V - line, 1e-3, 1)
    lane = U / z
    for spots, color, power in (((-.50, -.60, -.86, -.95, -1.22), p.hot, 1.0), ((.44, .54, .80, .92, 1.2, 1.3), p.left, 1.35)):
        for s in spots:
            line_w = p.rng.uniform(.008, .022)
            p.light(np.exp(-((lane - s) / line_w) ** 2) * ground * np.clip(z * 9, .12, 1), color * .7 + .3, power * 2.4)
            p.light(np.exp(-np.abs(lane - s) / .09) * ground * np.clip(z * 6, .1, 1), color, power * .55)
    dash = np.exp(-(lane / .014) ** 2) * ground * step(-.2, .2, np.sin(1.4 / z))
    p.light(dash, np.ones(3), .9)
    city = p.rng.random((H, W)) ** 55
    p.light(ndimage.gaussian_filter(city, .9) * np.exp(-((V - line + .004) / .012) ** 2), p.hot, 12)


def nebula(p):
    a, b, c = fbm(p.rng, 2, 8, .56, warp=.55), fbm(p.rng, 2, 8, .56, warp=.6), fbm(p.rng, 3, 8, .6, warp=.5)
    band = np.exp(-((U * .8 + (V - .42) * .9) / .34) ** 2)
    p.light(a ** 2.2 * (band + .15), p.mid, 2.6)
    p.light(np.clip(b - .45, 0, 1) ** 1.4 * band, p.right, 2.4)
    p.light(np.clip(a * c - .34, 0, 1) * band, p.hot, 3.6)
    p.c *= (1 - .75 * np.clip(c - .52, 0, 1) * 2 * band)[..., None]
    p.sparks(900, np.ones(3), (0, 1), (.6, 2.4), power=2.1, rise=1)
    p.sparks(26, p.hot, (0, .9), (3, 6), power=4, rise=1)


def meteors(p):
    n = fbm(p.rng, 2, 7, .55, (1.4, 1), warp=.3)
    p.light(step(1, 0, V) * .45 + .06, p.mid, .7)
    p.light(np.clip(n - .4, 0, 1) * step(.85, .2, V), p.left, .55)
    p.light(np.exp(-((V - .70) / .16) ** 2), p.right, .42)
    p.sparks(700, np.ones(3), (0, .75), (.6, 2.2), power=1.9, rise=1)
    for _ in range(9):
        x, y, n, w = p.rng.uniform(-.35, .75), p.rng.uniform(-.05, .42), p.rng.uniform(.25, .62), p.rng.uniform(.0014, .0042)
        a = math.radians(127 + p.rng.normal() * 2.5)
        along = (U - x) * math.cos(a) + (V - y) * ASPECT * math.sin(a)
        off = np.abs(-(U - x) * math.sin(a) + (V - y) * ASPECT * math.cos(a))
        t = np.clip(along / n, 0, 1)
        tail = np.where((along > 0) & (along < n), t ** 2.2, 0)
        p.light(tail * np.exp(-(off / (w * (.25 + t))) ** 2), p.hot * .6 + .4, 6)
        p.light(tail * np.exp(-off / (w * 7)), p.right, .9)
        p.light(np.exp(-np.hypot(along - n, off) / (w * 5)), p.hot, 3)
    p.ridges(.76, .13, 3, p.deep, p.mid * .4, 4, .55, p.mid * .4)


def columns(p):
    fog = fbm(p.rng, 2, 6, .5, (1.6, 1), warp=.2)
    p.light(glow(0, .36, .55), p.hot, .9)
    p.light(glow(0, .4, 1.0), p.mid, 1.2)
    p.rays(0, .10, 1, 9, .45, fall=.9)
    for t, x, w in ((0, .105, .026), (.35, .185, .042), (.68, .30, .066), (1, .468, .105)):
        for side in (-1, 1):
            d = (U - side * x) / w
            shaft = step(1.02, .98, np.abs(d)) * step(.05 + .13 * (1 - t), .052 + .13 * (1 - t), V)
            cap = step(1.32, 1.28, np.abs(d)) * (step(.012 + .15 * (1 - t), .014 + .15 * (1 - t), V) * step(.062 + .14 * (1 - t), .06 + .14 * (1 - t), V))
            foot = step(1.34, 1.30, np.abs(d)) * step(.70 + .16 * t, .702 + .16 * t, V)
            body = np.clip(shaft + cap + foot, 0, 1) * step(.76 + .24 * t, .758 + .24 * t, V)
            flute = .72 + .28 * np.cos(np.arcsin(np.clip(d, -1, 1)) * 11)
            lit = np.clip(.5 - side * d * .62, 0, 1) ** 1.6 * flute
            stone = p.deep * 1.4 + (p.mid * .55 + p.hot * .42) * (lit * (.75 + .4 * fbm(p.rng, 12, 4)))[..., None]
            p.c = mix(p.c, stone * (.45 + .55 * t) + p.mid * (.55 - .5 * t) + p.hot * .10 * (1 - t), body)
        p.light(fog * step(.2, .9, V) * (1 - t * .8), p.mid, .32)
    p.light(np.exp(-((V - .80) / .10) ** 2) * fog, p.hot, .28)
    p.sparks(110, p.hot, (.1, 1), (1, 3.6), power=2.2)


def cavern(p):
    n = fbm(p.rng, 3, 7, .55, warp=.3)
    p.light(glow(0, .42, .7), p.mid, 1.6)
    p.light(glow(0, .40, .34), p.hot, .5)
    for layer in range(4):
        t = layer / 3
        for _ in range(9):
            side, top = p.rng.choice([-1, 1]), p.rng.random() < .42
            x = side * p.rng.uniform(.16 + .15 * t, .60)
            y0, y1 = (-.05, p.rng.uniform(.10, .36 - .08 * t)) if top else (1.02, p.rng.uniform(.42 + .12 * t, .86))
            w, lean = p.rng.uniform(.03, .07) * (.6 + .7 * t), p.rng.uniform(-.10, .10) - side * .06
            s = np.clip((V - y0) / (y1 - y0), 0, 1.2)
            d = (U - x - lean * s) / (w * np.clip((1 - s) * 5, 0, 1) + 1e-5)
            mask = step(1.02, .98, np.abs(d)) * (s < 1) * (s > 0)
            facet = np.where(d < -.25, .95, np.where(d < .42, .42, .16))
            tone = p.deep * 1.4 + (p.mid if layer % 2 else p.right * .55 + p.mid * .3) * (facet * (.55 + .6 * n) * (.45 + .8 * s))[..., None] * 1.5
            tone = tone + p.hot * (np.exp(-((d + .25) / .035) ** 2) * .8 * s)[..., None]
            p.c = mix(p.c, tone * (.45 + .5 * t), mask * .96)
        p.light(n * glow(0, .5, .8) * (1 - t), p.mid, .22)
    p.sparks(170, p.right, (0, 1), (1, 4), power=3, rise=1)


def rain(p):
    p.light(step(1, .1, V) * .25 + .1, p.mid, .7)
    p.light(glow(0, .5, .9), p.mid, .6)
    p.bokeh(46, [p.hot, p.left, p.right, p.hot * .6 + p.left * .4, rgb("#ff5a4a")], (.12, .72), (16, 64), .34)
    p.bokeh(30, [p.hot, p.right], (.42, .66), (6, 20), .9)
    p.c = np.stack([ndimage.gaussian_filter(p.c[..., i], 2.2) for i in range(3)], -1)
    p.sparks(900, np.ones(3) * .8 + p.left * .2, (0, 1), (1, 2.3), streak=30, angle=99, power=.62, soft=.7, rise=1)
    wet = step(.70, .74, V)
    flip = ndimage.gaussian_filter(p.c[::-1], (26, 5, 0))
    p.c = p.c * (1 - .6 * wet)[..., None] + np.roll(flip, int(H * .42), 0) * (wet * .8)[..., None]


def ink(p):
    a, b = fbm(p.rng, 2, 8, .52, warp=.75), fbm(p.rng, 2, 8, .5, warp=.8)
    p.light(glow(0, .42, .9), p.mid, .9)
    p.light(a ** 1.8 * (.25 + glow(-.1, .4, .7)), p.mid, 2.1)
    edge = np.hypot(np.gradient(a, axis=0), np.gradient(a, axis=1))
    p.light(np.clip(edge * 42, 0, 1) ** 1.3 * glow(.05, .42, .65), p.left, .8)
    p.light(np.clip(b - .6, 0, 1) ** 1.1 * glow(.1, .45, .6), p.hot, 1.5)
    vein = np.exp(-((b - .58) / .010) ** 2) * (.2 + a)
    p.light(vein, p.right, 1.6)
    p.sparks(130, p.right, (0, 1), (1, 3.4), power=3.2, rise=1)


def velvet(p):
    fold = U * 1.0 + .035 * np.sin(V * 3.2 + U * 7) + (fbm(p.rng, 2, 3) - .5) * .05
    wave = np.zeros((H, W), np.float32)
    for k, a in ((17, 1), (31, .55), (53, .28)):
        wave += np.sin(fold * k + a * 5) * a
    slope = np.gradient(wave, axis=1)
    lit = np.clip(.42 + slope * 7.5, 0, 1)
    sheen = np.clip(.5 + slope * 9, 0, 1) ** 5
    weave = 1 + (p.rng.random((H, W)).astype(np.float32) - .5) * .14
    pool = glow(0, .36, .72, 1.6)
    p.light(lit * weave * (.10 + pool), p.mid, 1.9)
    p.light(sheen * (.05 + pool), p.left, .85)
    p.light(sheen ** 2 * pool, p.hot, .55)
    p.light(np.exp(-((V - .78) / .12) ** 2) * glow(0, .78, .5), p.hot, .3)
    p.sparks(90, p.hot, (0, 1), (1, 3.4), power=2, rise=1)


def arches(p):
    fog = fbm(p.rng, 2, 6, .5, (1.6, 1), warp=.2)
    p.light(glow(0, .40, .4), p.hot, 1.35)
    for i in range(6):
        t = i / 5
        half, top = .085 + .40 * t ** 1.5, .335 - .37 * t ** 1.35
        arch = np.where(V > top + half / ASPECT, np.abs(U) - half, np.hypot(U, (V - top - half / ASPECT) * ASPECT) - half)
        wall = step(-.0012, .0012, arch)
        trim = np.exp(-((arch - .011 - .010 * t) / (.005 + .006 * t)) ** 2)
        brick = .72 + .5 * fbm(p.rng, 10, 5, .6)
        tone = p.deep * 1.2 + p.mid * (.62 - .5 * t) * brick[..., None] * (1 - .35 * np.clip(arch * 4, 0, 1))[..., None]
        p.c = mix(p.c, tone, wall)
        p.light(trim * wall, p.hot * .55 + p.right * .45, .95 * (1 - t * .55))
        p.light(np.exp(-np.abs(arch) * 45) * wall, p.hot, .28 * (1 - t * .5))
        p.light(fog * step(.3, .95, V), p.mid, .12)
    path = step(.70, .80, V) * np.exp(-(U / (.05 + (V - .6) * .8)) ** 2)
    p.light(path * (.5 + .5 * fbm(p.rng, 14, 4, .5, (3, .6))), p.hot, .55)
    p.sparks(110, p.right, (.1, 1), (1.2, 4.2), power=3)


def crown(p):
    n = fbm(p.rng, 2, 7, .55, warp=.45)
    p.light(glow(0, .40, .80, 1.3), p.mid, .85)
    p.light(glow(0, .40, .26, 1.4), p.hot, .42)
    p.rays(0, .40, 1, 26, .55, fall=1.7)
    angle = np.arctan2((V - .40) * ASPECT, U)
    d = np.hypot(U, (V - .40) * ASPECT)
    blade = np.clip(np.cos(angle * 24) - .80, 0, 1) * 5
    p.light(blade * np.exp(-d * 2.4) * step(.30, .36, d), p.hot, .34)
    for r, w in ((.335, .0035), (.352, .0014), (.56, .0014)):
        p.light(np.exp(-((d - r) / w) ** 2), p.hot, 3.2)
    p.light(np.exp(-((d - .335) / .03) ** 2), p.right, .5)
    p.light(np.clip(n - .5, 0, 1) * glow(0, .45, .8), p.mid, 1.6)
    p.sparks(420, p.hot, (0, 1), (1.2, 6), power=4.4, rise=1)


def paint(set_id, row, look, order):
    p = Paint(look, 7000 + order * 10 + row)
    globals()[look["scene"]](p)
    return p.finish()


if __name__ == "__main__":
    looks = json.loads((Path(__file__).parent / "looks.json").read_text())
    wanted = sys.argv[1:] or list(looks)
    for name in wanted:
        set_id, _, row = name.partition(":")
        for r in [int(row)] if row else range(6):
            image = paint(set_id, r, looks[set_id][r], list(looks).index(set_id))
            image.save(ROOT / f"assets/cards/back_{set_id}_{r}.webp", quality=88, method=5)
            print("Painted", set_id, r, looks[set_id][r]["scene"], flush=True)
