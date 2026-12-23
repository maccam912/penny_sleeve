"""Prints everything flat: card layers, wrappers, box panels, the card back and the binder cover.

  python3 tools/print/print.py              everything
  python3 tools/print/print.py cards house  one set's card layers
  python3 tools/print/print.py packs        wrappers, boxes, back and binder
  python3 tools/print/print.py art          only what is new in art/ (tools/add_art.sh does it all)
  python3 tools/print/print.py sheets       binder pictures, after tools/shot.sh bake_sheets

A card is made of layers the game puts together, so tilting it shows depth:
  back_<set>_<row>    the setting (tools/studio/backdrops.py)
  object_<set>_<slot> the object, cut out
  shape_<set>_<slot>  which way its surfaces face, and how near they are
  text_<set>_<slot>   the title plate
  frame_<rarity>      the border
Put a transparent PNG of any size at art/objects/<set>_<slot>.png to replace an object
(house_14.png is the Good Bucket), or an upright picture at art/backdrops/<set>_<row>.png
to replace a setting. docs/art-requests.md lists what is worth replacing.
"""
import base64
from concurrent.futures import ThreadPoolExecutor
from html import escape
import io
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
CARDS, ART, STUDIO = ROOT / "assets/cards", ROOT / "assets/art", ROOT / "build/studio"
SETS = json.loads((ROOT / "data/cards.json").read_text())["sets"]
LOOKS = json.loads((ROOT / "tools/studio/looks.json").read_text())
LAYOUT = [0, 0, 1, 1, 2, 0, 0, 1, 1, 2, 0, 0, 1, 1, 2, 0, 0, 1, 3, 2, 0, 0, 1, 3, 2, 4]
RARITY = ["common", "rare", "shiny", "bleed", "gold"]
W, H, PLATE = 750, 1050, 420

EMBLEM = {
    "house": '<path d="M4 15 16 5l12 10v13H19v-8h-6v8H4z"/>',
    "garage": '<path d="M20.5 3a8 8 0 0 0-7.6 10.4L3 23.3 8.7 29l9.9-9.9A8 8 0 0 0 28.6 9l-4.9 4.9-4.6-1-1-4.6L23 3.4A8 8 0 0 0 20.5 3z"/>',
    "gas": '<path d="M16 2c5 7 9 11.4 9 17a9 9 0 0 1-18 0c0-5.6 4-10 9-17zm-4.6 17a4.6 4.6 0 0 0 4.6 4.8v-2.4a2.4 2.4 0 0 1-2.4-2.4z"/>',
    "lost": '<path fill-rule="evenodd" d="M16 3a13 13 0 1 0 0 26 13 13 0 0 0 0-26zm0 5c3.4 0 5.6 2 5.6 4.900 0 3.600-3.900 3.900-3.900 6.600h-3.400c0-4.400 3.700-4.400 3.700-6.400 0-1.200-.8-2-2-2s-2.100.8-2.200 2.300h-3.500C10.500 10 12.800 8 16 8zm0 13.200a2 2 0 1 1 0 4 2 2 0 0 1 0-4z"/>',
    "good": '<path d="M3 9l6.500 5L16 4l6.500 10L29 9l-2.600 15H5.600zM5.600 26h20.800v2.600H5.600z"/>',
}


def data(path, kind="font/ttf"):
    return f"data:{kind};base64," + base64.b64encode(Path(path).read_bytes()).decode()


def picture(image):
    out = io.BytesIO()
    image.save(out, "PNG")
    return "data:image/png;base64," + base64.b64encode(out.getvalue()).decode()


FONTS = "".join(f'@font-face{{font-family:"{name}";src:url({data(ROOT / f"assets/fonts/{file}.ttf")})}}' for name, file in {
    "Big": "BigShouldersDisplay-ExtraBold", "Condensed": "BarlowCondensed-Bold", "Body": "Barlow-SemiBold"}.items())
BASE = FONTS + "*{margin:0;box-sizing:border-box}body{overflow:hidden;background:transparent}svg{display:block}"


# --- Card layers ------------------------------------------------------------------

def spread(rgba, alpha):
    """Carry edge colors outward under the transparent part, so scaling never shows a dark rim."""
    solid = alpha > .55
    if not solid.any():
        return rgba
    near = ndimage.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    return np.where(solid[..., None], rgba, rgba[near[0], near[1]])


def stand(painting):
    """Match the studio's 680 px plinth and bottom crop on every print."""
    art = painting.convert("RGBA")
    art = art.crop(art.getchannel("A").point(lambda a: 255 * (a > 12)).getbbox())
    # Measuring the last WebP feeds rounding and soft edge pixels back into the next run.
    scale = min(680 / art.width, (H - 30) / art.height)
    art = art.resize((round(art.width * scale), round(art.height * scale)), Image.LANCZOS)
    page = Image.new("RGBA", (W, H))
    page.paste(art, ((W - art.width) // 2, H - art.height))
    return page


def object_layers(set_id, slot):
    name = f"{set_id}_{slot:02d}"
    painted = ROOT / f"art/objects/{name}.png"
    if painted.exists():
        color = stand(Image.open(painted))
    else:
        color = Image.open(STUDIO / f"{name}_color.png").convert("RGBA").resize((W, H), Image.LANCZOS)
    pixels = np.asarray(color).astype(np.float32)
    alpha = pixels[..., 3] / 255
    body = spread(pixels[..., :3], alpha)
    Image.fromarray(np.dstack([body, pixels[..., 3]]).clip(0, 255).astype(np.uint8)).save(CARDS / f"object_{name}.webp", quality=90, method=5, exact=True)
    size = (W // 2, H // 2)
    if painted.exists():
        # No 3D data for a painting: round it off from its outline instead.
        inner = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).resize(size)) / 255.0
        lift = ndimage.gaussian_filter(np.minimum(ndimage.distance_transform_edt(inner > .5) / 60, 1) ** .5, 6)
        facing = np.stack([.5 - np.gradient(lift, axis=1) * 14, .5 + np.gradient(lift, axis=0) * 14, .35 + lift * .4], -1)
        shape = facing.clip(0, 1) * 255
    else:
        seen = Image.open(STUDIO / f"{name}_shape.png").convert("RGBA").resize(size, Image.BOX)
        seen = np.asarray(seen).astype(np.float32)
        shape = spread(seen[..., :3], seen[..., 3] / 255)
        shape[..., 2] = ndimage.gaussian_filter(shape[..., 2], 1.2)
    Image.fromarray(shape.clip(0, 255).astype(np.uint8)).save(CARDS / f"shape_{name}.webp", quality=92, method=5)


def paintings():
    """Bring in whatever is in art/."""
    known = {s["id"] for s in SETS}
    for path in sorted((ROOT / "art/objects").glob("*.png")):
        set_id, slot = path.stem.rsplit("_", 1)
        assert set_id in known and int(slot) < 26, f"{path.name}: use a name from docs/art-requests.md"
        assert Image.open(path).convert("RGBA").getchannel("A").getextrema()[0] < 12, f"{path.name}: the background has to be transparent"
        object_layers(set_id, int(slot))
        print("Painted", path.stem)
    for path in sorted((ROOT / "art/backdrops").glob("*.png")):
        assert (CARDS / f"back_{path.stem}.webp").exists(), f"{path.name}: use a name from docs/art-requests.md"
        ImageOps.fit(Image.open(path).convert("RGB"), (900, 1260), Image.LANCZOS).save(CARDS / f"back_{path.stem}.webp", quality=90)
        print("Painted", path.stem)


def sheets():
    for s in SETS:
        Image.open(ROOT / f"build/shots/sheet_{s['id']}.png").save(CARDS / f"sheet_{s['id']}.webp", quality=90, method=5)


def faces(slots=(0, 1, 5, 6, 10, 11, 15, 16, 20, 21)):
    """Flat pictures of some Commons, for the cards inside the 3D jar."""
    folder = ROOT / "build/faces"
    folder.mkdir(parents=True, exist_ok=True)
    for entry in SETS:
        for slot in slots:
            name = f"{entry['id']}_{slot:02d}"
            flat = Image.open(CARDS / f"back_{entry['id']}_{slot // 5}.webp").convert("RGBA").crop((75, 105, 825, 1155))
            for layer, spot in ((f"object_{name}", (0, 0)), ("frame_common", (0, 0)), (f"text_{name}", (0, H - PLATE))):
                flat.alpha_composite(Image.open(CARDS / f"{layer}.webp").convert("RGBA"), spot)
            flat.convert("RGB").resize((375, 525), Image.LANCZOS).save(folder / f"{name}.png")


def pips(rarity, color):
    if rarity == 4:
        return f'<svg width="30" height="30" viewBox="-15 -15 30 30"><path fill="{color}" d="M0-14 4-4.500 14-4 6 2.500 9 13 0 7-9 13-6 2.500-14-4-4-4.500z"/></svg>'
    return "".join(f'<svg width="17" height="17" viewBox="-9 -9 18 18"><path d="M0-8 8 0 0 8-8 0z" fill="{color if i <= rarity else "none"}" stroke="{color}" stroke-width="1.600" opacity="{1 if i <= rarity else .45}"/></svg>' for i in range(4))


INK = [("linear-gradient(#ffffff,#c9ced6)", "#aeb6c0"), ("linear-gradient(#ffffff,#e9e4d8)", "#f1ece0"),
       ("linear-gradient(#ffffff 20%,#b8c8dc 52%,#eef6ff 56%,#a9bdd6)", "#dbe8f6"), ("linear-gradient(#ffffff,#f0f4ff)", "#ffffff"),
       ("linear-gradient(#fff3c4 15%,#f2b838 52%,#ffe9a0 57%,#d08a1c)", "#ffd673")]


def plate(set_id, slot, name, flavor, row_title):
    """The title plate: the lower part of a card, with a dark fade behind the words."""
    look, rarity = LOOKS[set_id][slot // 5], LAYOUT[slot]
    inset = 0 if rarity == 3 else 25
    ink, line = INK[rarity]
    number = "GOLD" if slot == 25 else f"{slot + 1:02d}<i>/25</i>"
    left = f'<svg width="25" height="25" viewBox="0 0 32 32" fill="{line}">{EMBLEM[set_id]}</svg>'
    return f"""
<div class="fade" style="left:{inset}px;right:{inset}px;bottom:{inset}px;border-radius:0 0 {34 - inset * .6:.0f}px {34 - inset * .6:.0f}px;
 background:linear-gradient(transparent,{look['deep']}b8 38%,{look['deep']}f4 78%)"></div>
<div class="words">
 <div class="row" style="color:{look['right'] if slot < 25 else '#ffd98a'}"><b></b>{escape(row_title)}<b></b></div>
 <div class="name" id="name"><span style="background-image:{ink}">{escape(name)}</span></div>
 <div class="flavor">{escape(flavor)}</div>
 <div class="foot" style="color:{line}"><span>{left}</span><span class="pips">{pips(rarity, line)}</span><span class="num">{number}</span></div>
</div>"""


PLATE_CSS = BASE + f"""
body{{width:{W}px;height:{PLATE}px;position:relative}}
.fade{{position:absolute;top:0}}
.words{{position:absolute;left:52px;right:52px;bottom:44px;text-align:center}}
.row{{font:22px Condensed;letter-spacing:5px;text-transform:uppercase;display:flex;align-items:center;justify-content:center;gap:16px;margin-bottom:6px;filter:saturate(1.1) brightness(1.15)}}
.row b{{height:1.500px;width:58px;background:currentColor;opacity:.55}}
.name{{font-family:Big;text-transform:uppercase;line-height:.93;letter-spacing:.012em;font-size:104px;filter:drop-shadow(0 3px 0 #0007) drop-shadow(0 6px 16px #000a)}}
.name span{{-webkit-background-clip:text;background-clip:text;color:transparent;padding:0 .04em;-webkit-box-decoration-break:clone}}
.flavor{{font:26.500px/1.28 Body;color:#dfe3ea;margin:13px auto 17px;text-wrap:balance;text-shadow:0 2px 8px #000c;max-width:610px}}
.foot{{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;font:23px Condensed;letter-spacing:1.500px}}
.foot span:first-child{{justify-self:start}}.num{{justify-self:end}}.num i{{font-style:normal;opacity:.6}}
.pips{{display:flex;gap:7px;align-items:center}}
"""
FIT = """() => { const n = document.querySelector('#name'); let s = 104;
 const lines = () => Math.round(n.offsetHeight / (s * .93));
 n.style.fontSize = s + 'px'; n.style.whiteSpace = 'nowrap';
 while (n.scrollWidth > 646 && s > 74) { s -= 2; n.style.fontSize = s + 'px'; }
 if (n.scrollWidth > 646) { n.style.whiteSpace = 'normal'; n.style.textWrap = 'balance'; s = 84; n.style.fontSize = s + 'px';
  while ((lines() > 2 || n.scrollWidth > 646) && s > 50) { s -= 2; n.style.fontSize = s + 'px'; } } }"""


def print_text(page, sets):
    page.set_viewport_size({"width": W, "height": PLATE})
    page.set_content(f"<style>{PLATE_CSS}</style><div id=all></div>")
    page.evaluate("document.fonts.ready")
    jobs = []
    for entry in sets:
        for slot in range(26):
            name, flavor = entry["gold"] if slot == 25 else entry["rows"][slot // 5]["cards"][slot % 5]
            title = entry["name"] if slot == 25 else entry["rows"][slot // 5]["title"]
            page.evaluate("html => { document.querySelector('#all').innerHTML = html }", plate(entry["id"], slot, name, flavor, title))
            page.evaluate(FIT)
            jobs.append((CARDS / f"text_{entry['id']}_{slot:02d}.webp", page.screenshot(omit_background=True)))
    def save(job):
        Image.open(io.BytesIO(job[1])).save(job[0], quality=92, alpha_quality=95, method=5)
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(save, jobs))


def guilloche(rings, color, width=1, opacity=.5, cx=375, cy=525):
    out = []
    for r, wave, count, turns in rings:
        for k in range(turns):
            points = []
            for i in range(361):
                a = math.radians(i)
                d = r + wave * math.sin(a * count + k * math.tau / turns)
                points.append(f"{cx + d * math.cos(a):.1f} {cy + d * math.sin(a):.1f}")
            out.append(f"M{' L'.join(points)}Z")
    return f'<path d="{" ".join(out)}" fill="none" stroke="{color}" stroke-width="{width}" opacity="{opacity}"/>'


def rounded(inset, r, w=W, h=H):
    x, y, x2, y2 = inset, inset, w - inset, h - inset
    return f"M{x + r} {y}H{x2 - r}Q{x2} {y} {x2} {y + r}V{y2 - r}Q{x2} {y2} {x2 - r} {y2}H{x + r}Q{x} {y2} {x} {y2 - r}V{y + r}Q{x} {y} {x + r} {y}Z"


def corners(inset, size, color, width=2):
    out = []
    for sx, sy, x, y in ((1, 1, inset, inset), (-1, 1, W - inset, inset), (1, -1, inset, H - inset), (-1, -1, W - inset, H - inset)):
        out.append(f"M{x} {y + sy * size}V{y + sy * 9}L{x + sx * 9} {y}H{x + sx * size}")
        out.append(f"M{x + sx * 8} {y + sy * (size - 14)}V{y + sy * 13}L{x + sx * 13} {y + sy * 8}H{x + sx * (size - 14)}")
    return f'<path d="{"".join(out)}" fill="none" stroke="{color}" stroke-width="{width}"/>'


def frame(kind):
    """A border with a clear middle."""
    window = rounded(25, 20)
    band = f"{rounded(0, 0)} {window}"
    inner = lambda color, width, inset, opacity=1: f'<path d="{rounded(inset, max(4, 20 - (inset - 25)))}" fill="none" stroke="{color}" stroke-width="{width}" opacity="{opacity}"/>'
    shade = '<path d="%s" fill="none" stroke="#000" stroke-width="7" opacity=".34" filter="url(#blur)"/>' % rounded(28, 18)
    if kind == "common":
        art = f'<path fill-rule="evenodd" d="{band}" fill="url(#dark)"/><path fill-rule="evenodd" d="{band}" fill="#fff" filter="url(#grain)" opacity=".10"/>{shade}{inner("#5b626c", 1.6, 25)}{inner("#ffffff", 1, 3, .16)}{corners(36, 40, "#c9ced6a0", 1.6)}'
    elif kind == "rare":
        art = f'<path fill-rule="evenodd" d="{band}" fill="url(#white)"/><path fill-rule="evenodd" d="{band}" fill="#000" filter="url(#grain)" opacity=".07"/>{shade}{inner("#8f8a7c", 1.4, 25)}{inner("#b9b3a2", 1.2, 13)}{corners(36, 52, "#f6f1e4", 2)}'
    elif kind == "shiny":
        ridges = "".join(f"M0 {y}H{W}" for y in range(0, H, 5))
        art = f'<path fill-rule="evenodd" d="{band}" fill="url(#silver)"/><g clip-path="url(#band)"><path d="{ridges}" stroke="#fff" stroke-width="1.2" opacity=".22"/></g>{shade}{inner("#f8fcff", 2, 25)}{inner("#5d6c80", 1.4, 22)}{inner("#5d6c80", 1.2, 9, .7)}{inner("#ffffff", 1.2, 10.5, .8)}{corners(37, 62, "#e9f3ff", 2.4)}'
    elif kind == "gold":
        art = f'<path fill-rule="evenodd" d="{band}" fill="url(#gold)"/><g clip-path="url(#band)">{guilloche([(r, 16, 48, 3) for r in range(330, 700, 27)], "#7a4a08", 1.2, .6)}</g>{shade}{inner("#fff4c8", 2.4, 25)}{inner("#7a4a08", 1.6, 21.5)}{inner("#7a4a08", 1.4, 6, .8)}{inner("#fff4c8", 1.4, 7.6, .9)}{corners(37, 78, "#ffdf8a", 2.8)}'
    else:
        art = '<path d="%s" fill="none" stroke="#fff" stroke-width="2" opacity=".30"/>' % rounded(1.5, 34)
    return f"""<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>
<clipPath id="band"><path clip-rule="evenodd" d="{band}"/></clipPath>
<filter id="blur"><feGaussianBlur stdDeviation="4"/></filter>
<filter id="grain" x="0" y="0" width="1" height="1"><feTurbulence baseFrequency=".9" numOctaves="3" result="n"/><feColorMatrix in="n" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1.4 -.4"/><feComposite in2="SourceGraphic" operator="in"/></filter>
<linearGradient id="dark" x2=".6" y2="1"><stop stop-color="#30353d"/><stop offset=".5" stop-color="#14171c"/><stop offset="1" stop-color="#262b32"/></linearGradient>
<linearGradient id="white" x2=".5" y2="1"><stop stop-color="#ffffff"/><stop offset=".55" stop-color="#ece7da"/><stop offset="1" stop-color="#fbf8f0"/></linearGradient>
<linearGradient id="silver" x2=".8" y2="1"><stop stop-color="#f6fafd"/><stop offset=".22" stop-color="#93a1b2"/><stop offset=".42" stop-color="#eef4fa"/><stop offset=".62" stop-color="#8794a6"/><stop offset=".82" stop-color="#f3f8fc"/><stop offset="1" stop-color="#9caaba"/></linearGradient>
<linearGradient id="gold" x2=".8" y2="1"><stop stop-color="#ffedb0"/><stop offset=".22" stop-color="#c98a1c"/><stop offset=".42" stop-color="#ffe28a"/><stop offset=".62" stop-color="#b87412"/><stop offset=".82" stop-color="#ffe9a4"/><stop offset="1" stop-color="#c48418"/></linearGradient>
</defs>{art}</svg>"""


def shoot(page, w, h, html, path, scale_to=None, **save):
    page.set_viewport_size({"width": w, "height": h})
    page.set_content(f"<style>{BASE}</style>{html}")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(60)
    image = Image.open(io.BytesIO(page.screenshot(omit_background=True)))
    if scale_to:
        image = image.resize(scale_to, Image.LANCZOS)
    if path.suffix == ".webp" and not save.pop("clear", False):
        image = image.convert("RGB")
    image.save(path, **({"quality": 90, "method": 5} | save if path.suffix == ".webp" else {}))
    print("Printed", path.relative_to(ROOT), flush=True)


# --- Wrappers, boxes and the rest ----------------------------------------------------

HERO = {"house": (14, 24, 23), "garage": (24, 4, 18), "gas": (18, 23, 14), "lost": (24, 19, 18), "good": (17, 24, 19)}
SHORT = {"house": ("AROUND", "THE HOUSE"), "garage": ("THE", "GARAGE"), "gas": ("GAS", "STATION"), "lost": ("LOST", "&amp; FOUND"), "good": ("THE GOOD", "STUFF")}
MARK = '<svg viewBox="0 0 60 60" width="{s}" height="{s}"><g fill="none" stroke="{c}" stroke-width="3.200" stroke-linejoin="round"><rect x="16" y="5" width="34" height="47" rx="5" transform="rotate(9 33 28)"/><circle cx="25" cy="35" r="17" fill="{f}"/></g><text x="25" y="44.500" text-anchor="middle" font-family="Big" font-size="27" fill="{c}">1</text></svg>'


def cut(set_id, slot):
    return picture(Image.open(CARDS / f"object_{set_id}_{slot:02d}.webp"))


def scene(set_id, row):
    return data(CARDS / f"back_{set_id}_{row}.webp", "image/webp")


def pack(set_id):
    slot = HERO[set_id][0]
    look = LOOKS[set_id][slot // 5]
    a, b = SHORT[set_id]
    ridge = "repeating-linear-gradient(90deg,#fff5 0 2px,#0000 2px 5px,#0006 5px 8px,#0000 8px 11px)"
    crimp = f'position:absolute;left:0;right:0;height:78px;background:{ridge},linear-gradient({look["left"]},{look["mid"]})'
    return f"""<div style="position:relative;width:768px;height:1152px;overflow:hidden;background:#000">
<img src="{scene(set_id, slot // 5)}" style="position:absolute;left:-60px;top:-30px;width:888px">
<img src="{cut(set_id, slot)}" style="position:absolute;left:-24px;top:96px;width:816px;filter:drop-shadow(0 20px 40px #000a)">
<div style="position:absolute;inset:auto 0 0 0;height:560px;background:linear-gradient(transparent,{look['deep']}e8 62%)"></div>
<div style="position:absolute;inset:0;background:linear-gradient(105deg,#fff0 30%,#ffffff26 44%,#fff0 52%,#fff0 70%,#ffffff18 80%,#fff0 88%)"></div>
<div style="position:absolute;top:100px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:12px;font:30px Condensed;letter-spacing:7px;color:#fff;text-shadow:0 2px 8px #000">{MARK.format(s=44, c='#fff', f='#0008')}PENNY SLEEVE</div>
<div style="position:absolute;bottom:150px;left:34px;right:34px;text-align:center;font-family:Big;color:#fff;line-height:.84;filter:drop-shadow(0 5px 0 #000a) drop-shadow(0 8px 26px #000)">
 <div style="font-size:{86 if len(a) > 4 else 100}px;letter-spacing:.02em;color:{look['right']};filter:brightness(1.12)">{a}</div>
 <div style="font-size:{ {'house': 178, 'garage': 214, 'gas': 206, 'lost': 206, 'good': 238}[set_id]}px;background:linear-gradient(#fff 30%,#c6cedb);-webkit-background-clip:text;color:transparent">{b}</div></div>
<div style="position:absolute;bottom:100px;left:0;right:0;text-align:center;font:27px Condensed;letter-spacing:8px;color:#fffd">FIVE CARDS</div>
<div style="{crimp};top:0"></div><div style="{crimp};bottom:0"></div></div>"""


def panel(set_id, layer):
    """The tall panel behind the packs, in three layers so it has depth when the phone tilts."""
    one, two, three = HERO[set_id]
    look = LOOKS[set_id][one // 5]
    a, b = SHORT[set_id]
    if layer == "scene":
        body = f"""<img src="{scene(set_id, one // 5)}" style="position:absolute;left:-30px;top:-570px;width:1460px;filter:saturate(1.1)">
<div style="position:absolute;inset:0;background:radial-gradient(circle at 74% 50%,#0000 22%,{look['deep']}b0 88%),linear-gradient(90deg,{look['deep']}f0 10%,transparent 64%)"></div>"""
    elif layer == "hero":
        body = f"""<img src="{cut(set_id, three)}" style="position:absolute;right:-6px;top:58px;width:330px;filter:brightness(.6) blur(1.200px)">
<img src="{cut(set_id, two)}" style="position:absolute;right:410px;top:62px;width:320px;filter:brightness(.6) blur(1.200px)">
<img src="{cut(set_id, one)}" style="position:absolute;right:150px;top:-4px;width:430px;filter:drop-shadow(0 14px 34px #000c)">
<div style="position:absolute;inset:auto 0 0 0;height:150px;background:linear-gradient(transparent,{look['deep']}e8);-webkit-mask:linear-gradient(90deg,transparent 40%,#000 60%)"></div>"""
    else:
        body = f"""<div style="position:absolute;left:52px;bottom:52px;font-family:Big;line-height:.84;filter:drop-shadow(0 4px 0 #000a) drop-shadow(0 6px 20px #000)">
 <div style="font-size:84px;letter-spacing:.02em;color:{look['right']};filter:brightness(1.12)">{a}</div>
 <div style="font-size:164px;background:linear-gradient(#fff 30%,#c6cedb);-webkit-background-clip:text;color:transparent">{b}</div></div>"""
    return f'<div style="position:relative;width:1400px;height:470px;overflow:hidden">{body}</div>'


def lip(set_id):
    """The low panel in front of the packs. The game prints the label on it."""
    look = LOOKS[set_id][HERO[set_id][0] // 5]
    line = guilloche([(r, 12, 40, 3) for r in range(30, 900, 34)], look["left"], 1.4, .34, 672, 100)
    return f"""<div style="position:relative;width:1344px;height:200px;overflow:hidden;background:linear-gradient({look['mid']},{look['deep']})">
<svg style="position:absolute" width="1344" height="200">{line}</svg>
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,{look['deep']}f4 40%,transparent 74%)"></div>
<div style="position:absolute;inset:0;background:linear-gradient(#fff3,#fff0 6%,#0000 80%,#0008)"></div></div>"""


def card_back():
    rings = [(r, 15, 24, 4) for r in range(60, 360, 34)]
    return f"""<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>
<radialGradient id="g" cy=".5" r=".75"><stop stop-color="#1c2a4a"/><stop offset=".55" stop-color="#0e1428"/><stop offset="1" stop-color="#070a14"/></radialGradient>
<linearGradient id="c" x2=".7" y2="1"><stop stop-color="#ffd9a8"/><stop offset=".4" stop-color="#c97b43"/><stop offset=".6" stop-color="#f3b98a"/><stop offset="1" stop-color="#8a4a22"/></linearGradient>
<clipPath id="w"><path d="{rounded(40, 14)}"/></clipPath></defs>
<rect width="{W}" height="{H}" fill="#0a0d18"/><path d="{rounded(24, 22)}" fill="none" stroke="url(#c)" stroke-width="3"/>
<path d="{rounded(40, 14)}" fill="url(#g)" stroke="url(#c)" stroke-width="1.500"/>
<g clip-path="url(#w)">{guilloche([(r, 22, 36, 4) for r in range(250, 760, 40)], "#c98a58", 1, .26)}{guilloche(rings, "#e6a878", 1, .42)}</g>
<rect x="265" y="342" width="246" height="346" rx="24" transform="rotate(9 388 515)" fill="#0c1222" fill-opacity=".82" stroke="url(#c)" stroke-width="9"/>
<circle cx="350" cy="560" r="134" fill="#0c1222"/><circle cx="350" cy="560" r="124" fill="url(#c)"/><circle cx="350" cy="560" r="106" fill="none" stroke="#6a3416" stroke-width="3"/>
<text x="348" y="628" text-anchor="middle" font-family="Big" font-size="190" fill="#6a3416">1</text>
<text x="375" y="878" text-anchor="middle" font-family="Condensed" font-size="38" letter-spacing="15" fill="#f0c39c">PENNY SLEEVE</text>
<text x="375" y="196" text-anchor="middle" font-family="Condensed" font-size="24" letter-spacing="9" fill="#f0c39c" opacity=".75">ORDINARY LEGENDS</text></svg>"""


def binder_cover():
    return f"""<div style="position:relative;width:900px;height:1200px;background:#15171c">
<svg width="900" height="1200"><defs><linearGradient id="c" x2=".7" y2="1"><stop stop-color="#ffd9a8"/><stop offset=".4" stop-color="#c97b43"/><stop offset=".6" stop-color="#f3b98a"/><stop offset="1" stop-color="#8a4a22"/></linearGradient>
<filter id="n" x="0" y="0" width="1" height="1"><feTurbulence type="turbulence" baseFrequency=".035" numOctaves="4"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 -1.500 0 0 0 .62"/></filter></defs>
<rect width="900" height="1200" fill="#1c1f27"/><rect width="900" height="1200" filter="url(#n)" opacity=".13"/>
<path d="M150 70H800Q830 70 830 100V1100Q830 1130 800 1130H150Z" fill="none" stroke="url(#c)" stroke-width="5"/>
<path d="M170 92H790Q808 92 808 110V1090Q808 1108 790 1108H170Z" fill="none" stroke="url(#c)" stroke-width="2"/>
<rect x="0" width="96" height="1200" fill="#0008"/><rect x="96" width="4" height="1200" fill="#fff" opacity=".08"/>
<g transform="translate(150 -40)">{guilloche([(r, 13, 24, 4) for r in range(150, 260, 26)], "#e6a878", 1.500, .5, 340, 560)}
<rect x="265" y="410" width="190" height="266" rx="20" transform="rotate(9 360 543)" fill="#12151d" stroke="url(#c)" stroke-width="8"/><circle cx="318" cy="585" r="98" fill="url(#c)" stroke="#12151d" stroke-width="8"/><text x="316" y="636" text-anchor="middle" font-family="Big" font-size="146" fill="#6a3416">1</text></g>
<text x="490" y="960" text-anchor="middle" font-family="Big" font-size="96" letter-spacing="5" fill="url(#c)">THE KEEPERS</text></svg></div>"""


def sleeve():
    """A penny sleeve: clear plastic, a little bigger than the card, open at the top."""
    return """<svg width="800" height="1110" viewBox="0 0 800 1110"><defs>
<linearGradient id="a" x2="1" y2=".55"><stop stop-color="#fff" stop-opacity=".20"/><stop offset=".22" stop-color="#fff" stop-opacity=".03"/><stop offset=".40" stop-color="#fff" stop-opacity=".02"/><stop offset=".47" stop-color="#fff" stop-opacity=".22"/><stop offset=".55" stop-color="#fff" stop-opacity=".20"/><stop offset=".60" stop-color="#fff" stop-opacity=".02"/><stop offset="1" stop-color="#fff" stop-opacity=".12"/></linearGradient></defs>
<path d="M6 6H330Q400 34 470 6H794V1094Q794 1104 784 1104H16Q6 1104 6 1094Z" fill="#dfeaff" fill-opacity=".07" stroke="#fff" stroke-opacity=".55" stroke-width="3"/>
<path d="M6 6H330Q400 34 470 6H794V1094Q794 1104 784 1104H16Q6 1104 6 1094Z" fill="url(#a)"/>
<path d="M17 10V1090M783 10V1090M14 1091H786" stroke="#fff" stroke-opacity=".28" stroke-width="2"/></svg>"""


def sticker():
    """A price gun sticker. The game prints the price."""
    wave = "".join(f"Q{x + 10} {6 if up else 14} {x + 20} 10" for up, x in ((i % 2, 20 + i * 20) for i in range(18)))
    low = "".join(f"Q{x - 10} {214 if up else 206} {x - 20} 210" for up, x in ((i % 2, 380 - i * 20) for i in range(18)))
    return f"""<svg width="400" height="240" viewBox="0 0 400 240"><defs><linearGradient id="g" x2=".3" y2="1"><stop stop-color="#ff8a3c"/><stop offset="1" stop-color="#ff5a1f"/></linearGradient>
<filter id="s" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="7" stdDeviation="7" flood-opacity=".55"/></filter></defs>
<path d="M20 10{wave}L380 210{low}Z" fill="url(#g)" filter="url(#s)"/><path d="M34 54H366M34 182H366" stroke="#3a1206" stroke-opacity=".55" stroke-width="2.500"/>
<text x="200" y="44" text-anchor="middle" font-family="Condensed" font-size="28" letter-spacing="9" fill="#3a1206">SOLD</text></svg>"""


def packs(page, art_only=False):
    for entry in SETS:
        shoot(page, 768, 1152, pack(entry["id"]), ART / f"pack_{entry['id']}.webp")
        for layer in (("scene", "hero") if art_only else ("scene", "hero", "title")):
            shoot(page, 1400, 470, panel(entry["id"], layer), ART / f"panel_{entry['id']}_{layer}.webp", clear=layer != "scene")
        if not art_only:
            shoot(page, 1344, 200, lip(entry["id"]), ART / f"lip_{entry['id']}.webp")
    back = ROOT / "art/back.png"
    if back.exists():
        ImageOps.fit(Image.open(back).convert("RGB"), (W, H), Image.LANCZOS).save(ART / "back.webp", quality=94, method=5)
    else:
        shoot(page, W, H, card_back(), ART / "back.webp")
    if art_only:
        return
    shoot(page, 800, 1110, sleeve(), ART / "sleeve.webp", clear=True)
    shoot(page, 400, 240, sticker(), ART / "sticker.webp", clear=True)
    shoot(page, 900, 1200, binder_cover(), ART / "binder.webp", (600, 800))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    chosen = [s for s in SETS if len(sys.argv) < 3 or s["id"] in sys.argv[2:]]
    CARDS.mkdir(parents=True, exist_ok=True)
    if what in ("faces", "sheets"):
        sys.exit({"faces": faces, "sheets": sheets}[what]())
    if what == "art":
        paintings()
    with ThreadPoolExecutor(8) as pool:
        if what in ("all", "cards"):
            ready = [(s["id"], n) for s in chosen for n in range(26) if (STUDIO / f"{s['id']}_{n:02d}_shape.png").exists()]
            list(pool.map(lambda job: object_layers(*job), ready))
            paintings()
    with sync_playwright() as play:
        browser = play.chromium.launch()
        page = browser.new_page()
        if what in ("all", "cards"):
            print_text(page, chosen)
            for kind in RARITY:
                shoot(page, W, H, frame(kind), CARDS / f"frame_{kind}.webp", clear=True)
        if what in ("all", "packs", "art"):
            packs(page, art_only=what == "art")
        browser.close()
