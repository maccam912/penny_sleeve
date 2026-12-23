"""Listens to every sound and works out how much to turn it up or down.

  python3 tools/levels.py        writes data/levels.json

Generated takes of one sound come out up to 14 dB apart. The game reads the gains, so every
take of a sound is as loud as its goal below. Run it again after changing assets/audio.
"""
import json
from pathlib import Path
import re
import subprocess

import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
RATE = 48000
# The loudest moment of each sound, in LUFS. Reveals climb: rare, shiny, full bleed, gold.
GOAL = {
    "tap": -31, "no": -27, "page": -28, "box_slide": -27, "box_open": -22, "pack_lift": -26,
    "thump": -23, "thump_heavy": -17, "rip_end": -21, "cards_out": -25, "cards_flip": -26, "flick": -24,
    "peel": -26, "snap": -20, "shiny": -16, "bleed": -13, "gold": -10, "sleeve": -23, "binder": -19,
    "sticker": -19, "coins": -21, "jar": -26, "jar_full": -20, "crumple": -26, "row_done": -16, "set_done": -12,
    "tear_loop": -15, "crinkle_loop": -17, "tease": -18, "amb": -38,
}
LONG = {"shiny", "bleed", "gold", "row_done", "set_done", "tear_loop", "crinkle_loop", "tease", "amb"}


def loudest(path, seconds):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(RATE), "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    # The ear's weighting, from ITU-R BS.1770.
    x = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x)
    x = signal.lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], x)
    n = int(seconds * RATE)
    power = np.convolve(np.pad(x * x, (0, n)), np.ones(n) / n, "valid").max()
    return -.691 + 10 * np.log10(power + 1e-12)


if __name__ == "__main__":
    gains = {}
    for path in sorted((ROOT / "assets/audio").glob("*.ogg")):
        name = path.stem
        kind = "amb" if name.startswith("amb_") else re.sub(r"_\d$", "", name)
        gains[name] = round(float(np.clip(GOAL[kind] - loudest(path, .4 if kind in LONG else .1), -40, 9)), 1)
    (ROOT / "data/levels.json").write_text(json.dumps(gains, indent="\t") + "\n")
    print(gains)
