"""Typeset the forecast cards and packaging. Run after tools/cut_skies.gd.

    python3 tools/print/skies.py [crown ...]
    tools/shot.sh bake_sheets skies
    python3 tools/print/skies.py sheets
"""
from concurrent.futures import ThreadPoolExecutor
from html import escape
import io
import json
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

from print import ART, CARDS, ROOT, INK, LAYOUT, MARK, PLATE_CSS, data, pips, shoot

SETS = json.loads((ROOT / 'data/legends.json').read_text())['sets']
WEATHER = [('SUN', '#ffcc57'), ('RAIN', '#62c6ff'), ('GALE', '#69e1be'),
           ('FROST', '#b2deff'), ('STORM', '#c696ff')]
# Pack motif, second motif for the box, foil edge, deep ink.
COVERS = {
    'crown': (19, 23, '#ff9162', '#20101c'),
    'wood': (8, 4, '#acee82', '#051f22'),
    'sea': (1, 14, '#60e9f4', '#0a1b36'),
    'signal': (4, 23, '#ff7673', '#1a0b1b'),
    'sand': (14, 3, '#ffd774', '#391329'),
    'ice': (24, 3, '#b9ebff', '#102041'),
    'sky': (1, 14, '#ffac80', '#1c223c'),
    'monsoon': (4, 3, '#70ffc0', '#002825'),
    'ash': (4, 23, '#ff734a', '#280c1c'),
    'stars': (19, 13, '#c59bff', '#181040')
}
# The visible strip gets shallower on short phones. Keep eyes in the middle of it.
FOCUS = {
    'crown': 'center 25% / cover', 'wood': 'center 45% / cover', 'sea': 'center top / cover',
    'signal': '80% top / 140%', 'sand': 'center 30% / cover', 'ice': 'center 18% / cover',
    'sky': 'center top / cover', 'monsoon': '75% top / 120%', 'ash': 'center top / cover',
    'stars': 'center top / cover'
}

PLATE = PLATE_CSS + """
.fade{inset:0;background:linear-gradient(transparent,#081020bf 23%,#060c1aff 54%,#080c18 100%)}
.words{bottom:41px;left:51px;right:51px}
.row{font-size:24px;letter-spacing:4px;margin-bottom:5px}
.name{font-size:90px;white-space:nowrap}
.flavor{font-size:28px;line-height:1.17;margin:13px auto 15px;min-height:65px;
 display:flex;align-items:center;justify-content:center;text-wrap:balance}
.foot{border-top:2px solid #ffffff2b;padding:8px 4px 0;font-size:28px;height:53px}
.power{display:flex;align-items:center;gap:12px;letter-spacing:2px}
.power b{font:40px Big;line-height:40px}
.num{justify-self:end}
"""


def plate(entry, box, slot):
    row = slot // 5
    weather, tint = WEATHER[row % 5]
    intensity = 1 + (slot + 2 * row + box) % 5  # Duel.power
    rarity = LAYOUT[slot]
    ink, line = INK[rarity]
    inset = 0 if rarity == 3 else 25
    title = entry['name'] if slot == 25 else entry['rows'][row]['title']
    name, story = entry['gold'] if slot == 25 else entry['rows'][row]['cards'][slot % 5]
    number = 'GOLD' if slot == 25 else f'{slot+1:02d}<i>/25</i>'
    return f"""
<div class="fade" style="inset:0 {inset}px {inset}px"></div>
<div class="words">
 <div class="row" style="color:{tint}"><b></b>{escape(title)}<b></b></div>
 <div class="name"><span style="background-image:{ink}">{escape(name)}</span></div>
 <div class="flavor">{escape(story)}</div>
 <div class="foot" style="color:{line}"><span class="power" style="color:{tint}">{weather} <b>{intensity}</b></span>
 <span class="pips">{pips(rarity, line)}</span><span class="num">{number}</span></div>
</div>"""


def print_plates(page, entries):
    page.set_viewport_size({'width': 750, 'height': 420})
    page.set_content(f'<style>{PLATE}</style><div id="all"></div>')
    page.evaluate('document.fonts.ready')

    def save(path, png):
        Image.open(io.BytesIO(png)).save(path, quality=94, alpha_quality=95, method=5)

    with ThreadPoolExecutor(6) as pool:
        writes = []
        for entry in entries:
            box = 5 + SETS.index(entry)
            for slot in range(26):
                card = f"{entry['id']}_{slot:02d}"
                fit = page.evaluate("""async html => {
                  document.getElementById('all').innerHTML = html;
                  await document.fonts.ready;
                  let size = 90, n = document.querySelector('.name');
                  while(n.scrollWidth > 648 && size>44) n.style.fontSize = (--size)+'px';
                  const f = document.querySelector('.flavor');
                  let s = 28;
                  while (f.offsetHeight > 68 && s>24) f.style.fontSize = (--s)+'px';
                  return n.scrollWidth <= 648 && f.offsetHeight <= 68;
                }""", plate(entry, box, slot))
                assert fit, card
                writes.append(pool.submit(save, CARDS / f'text_{card}.webp', page.screenshot(omit_background=True)))
        for job in writes:
            job.result()


def painting(key, slot):
    return data(CARDS / f'sky_{key}_{slot:02d}.webp', 'image/webp')


def packaging(page, entry):
    key = entry['id']
    subject, background, tint, deep = COVERS[key]
    a, b = map(escape, entry['name'].upper().rsplit(' ', 1))
    art = painting(key, subject)
    sky = painting(key, background)
    ridge = 'repeating-linear-gradient(90deg,#fff5 0 2px,#0000 2px 5px,#0006 5px 8px,#0000 8px 11px)'
    strip = f'position:absolute;left:0;right:0;height:78px;background:{ridge},linear-gradient({tint},{deep})'
    title = f"""<div style="font-family:Big;line-height:.86;filter:drop-shadow(0 5px 0 #0009) drop-shadow(0 8px 17px #000)">
      <div style="font-size:83px;letter-spacing:.035em;color:{tint}">{a}</div>
      <div style="font-size:{146 if len(b) > 6 else 168}px;background:linear-gradient(#fff 38%,#c8d1dc 92%);-webkit-background-clip:text;color:transparent">{b}</div></div>"""
    pack = f"""<div style="position:relative;width:768px;height:1152px;overflow:hidden;background:{deep}">
      <img src="{art}" style="position:absolute;width:860px;top:40px;left:-46px">
      <div style="position:absolute;inset:0;background:linear-gradient(#050711e6 5%,transparent 23%,transparent 47%,{deep} 77%),linear-gradient(106deg,#fff0 34%,#fff2 48%,#fff0 52%)"></div>
      <div style="position:absolute;top:100px;width:100%;display:flex;justify-content:center;align-items:center;gap:12px;font:30px Condensed;letter-spacing:7px;color:white;text-shadow:0 2px 8px black">{MARK.format(s=44,c='#fff',f='#0008')}PENNY SLEEVE</div>
      <div style="position:absolute;bottom:186px;left:0;right:0;text-align:center">{title}</div>
      <div style="position:absolute;bottom:112px;width:100%;text-align:center;font:30px Condensed;letter-spacing:8px;color:{tint}">WEATHER SERIES</div>
      <div style="{strip};top:0"></div><div style="{strip};bottom:0"></div></div>"""
    shoot(page, 768, 1152, pack, ART / f'pack_{key}.webp')
    layers = {
        'scene': f'<div style="height:470px;background:linear-gradient(90deg,{deep} 0%,{deep}bb 35%,{deep}22 80%),url({sky}) center / cover"></div>',
        'hero': f'<div style="height:470px;width:900px;margin-left:auto;background:linear-gradient(0deg,{deep}ab,transparent 24%),url({art}) {FOCUS[key]};mask-image:linear-gradient(90deg,transparent,#000 31%,#000 88%,transparent)"></div>',
        'title': f'<div style="position:absolute;left:54px;bottom:56px">{title}</div>'
    }
    for layer, html in layers.items():
        shoot(page, 1400, 470, html, ART / f'panel_{key}_{layer}.webp', clear=layer != 'scene')


def editions(page):
    for file, label, ink in [('misprint', 'MISPRINT', '#ff769b'), ('prism', 'PRISM FOIL', '#74ffde'), ('alt', 'ALT ART', '#edbfff')]:
        stamp = f"""<div style="font:34px Condensed;letter-spacing:4px;color:{ink};display:flex;justify-content:center;
          align-items:center;gap:14px;width:294px;height:68px;margin:3px;background:#090d1af7;border:3px solid {ink};
          border-radius:8px"><span style="width:16px;height:16px;transform:rotate(45deg);background:{ink}"></span>{label}</div>"""
        shoot(page, 300, 75, stamp, ART / f'edition_{file}.webp', clear=True)


if __name__ == '__main__':
    if 'sheets' in sys.argv:
        for entry in SETS:
            file = 'sheet_' + entry['id']
            Image.open(ROOT / f'build/shots/{file}.png').save(CARDS / f'{file}.webp', quality=92, method=5)
        sys.exit()
    chosen = [entry for entry in SETS if len(sys.argv) == 1 or 'packs' in sys.argv or entry['id'] in sys.argv]
    with sync_playwright() as play:
        browser = play.chromium.launch()
        page = browser.new_page()
        editions(page)
        if 'packs' not in sys.argv:
            print_plates(page, chosen)
        for entry in chosen:
            packaging(page, entry)
        browser.close()
