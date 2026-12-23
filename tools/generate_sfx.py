#!/usr/bin/env python3
"""Generate Penny Sleeve's sounds with ElevenLabs. Requires numpy, ffmpeg and oggenc.

The key comes from ELEVENLABS_API_KEY, or from the file ELEVENLABS_KEY_FILE names (mode 600),
and is never written anywhere else. Existing files are kept, so a rerun only fills gaps.
  tools/generate_sfx.py --list
  tools/generate_sfx.py --all
  tools/generate_sfx.py coins_1 thump
  tools/generate_sfx.py --remix          redo the trimming and levels without calling the API
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
import urllib.error
import urllib.request

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
DESTINATION = PROJECT / "assets/audio"
RAW = PROJECT / "build/audio_raw"
KEY_FILE = Path(os.environ.get("ELEVENLABS_KEY_FILE") or Path.home() / ".config/elevenlabs.key")
ENDPOINT = "https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128"
RATE = 44100
CLOSE = " Very close dry studio foley recording, immediate onset, clean silence after. No voices, no music."
QUIET = " Quiet steady room recording with an even level from start to end for a seamless loop. No voices, no music, no sudden sounds."

# name: (seconds, loop, longest kept, peak level, prompt)
CUES = {
    # The wrapper.
    "tear_loop": (4, True, 4, .8, "A foil trading card wrapper being torn slowly and continuously by hand. Constant crisp crackling metallic plastic rip with dense tiny pops, no pauses, even intensity."),
    "crinkle_loop": (5, True, 5, .6, "Fingers gently handling a small foil trading card booster pack. Constant soft light crinkles of thin metallic plastic, delicate and even, no tearing."),
    "rip_end": (.6, False, .5, .8, "The final snap of a foil snack wrapper strip tearing completely free. One quick crisp rip." + CLOSE),
    "crumple_1": (.9, False, .8, .7, "One hand crushing a small foil candy wrapper into a ball in one quick squeeze, crisp crackle." + CLOSE),
    "crumple_2": (.9, False, .8, .7, "A thin metallic chip bag balled up fast in a fist, one short dense crunch." + CLOSE),
    "pack_lift": (.5, False, .4, .55, "A foil trading card pack plucked out of a cardboard display box, a short slippery plastic swish with one small crinkle." + CLOSE),
    "thump": (.5, False, .4, .8, "A small sealed deck of cards dropped flat on a wooden table from a low height. One soft rounded thump." + CLOSE),
    "thump_heavy": (.6, False, .5, .9, "A thick heavy hardcover book dropped flat onto a solid wooden table. One deep dull low thud with weight." + CLOSE),
    # Cards.
    "cards_out": (.6, False, .5, .6, "A small stack of glossy trading cards sliding smoothly out of a foil wrapper, one short silky swish." + CLOSE),
    "cards_flip": (.5, False, .35, .55, "A small stack of five trading cards turned over in the hand, one soft papery flap." + CLOSE),
    "flick_1": (.5, False, .3, .6, "One glossy playing card slid quickly off the top of a deck with a thumb. A single short crisp flick." + CLOSE),
    "flick_2": (.5, False, .3, .6, "A single trading card dealt fast off a small stack, light papery snap." + CLOSE),
    "flick_3": (.5, False, .3, .6, "One stiff card brushed off another card with a thumb, tiny dry swish and tick." + CLOSE),
    "snap_1": (.5, False, .4, .6, "One stiff trading card set down on a wooden table with a soft satisfying snap." + CLOSE),
    "snap_2": (.5, False, .4, .6, "A single thick card pressed onto a tabletop, gentle clean click." + CLOSE),
    # The good part. Several of each, so no two hits in a row sound the same.
    "tease": (4, True, 4, .5, "Continuous delicate shimmering glass and tiny crystal chimes, airy magical glitter texture, sustained and even with no melody."),
    "shiny_1": (2.2, False, 2.2, .75, "A bright rising magical shimmer. Glass chimes and a soft harp sweep climbing upward into a warm sparkling tail. One single reward sound, no voices."),
    "shiny_2": (2.2, False, 2.2, .75, "Quick ascending celesta sparkle blooming into a silky crystalline shimmer. Delightful collectible card reveal, one gesture, no voices."),
    "shiny_3": (2.2, False, 2.2, .75, "Silver wind chimes swept upward by hand, followed by a soft glowing bell tone that fades. Joyful and light, no voices."),
    "shiny_4": (2.2, False, 2.2, .75, "A vibraphone glissando rising into glittering icy sparkle dust. Warm and rewarding, one gesture, no voices."),
    "bleed_1": (3.2, False, 3.2, .92, "One huge deep soft cinematic thump like a giant felt drum in a dark theater, then a warm wide orchestral swell of glowing harmonics fading slowly. No voices."),
    "bleed_2": (3.2, False, 3.2, .92, "A single massive low sub bass hit followed by a breathtaking airy choir-like synth bloom with sparkling overtones, slow fade. No words."),
    "bleed_3": (3.2, False, 3.2, .92, "A deep resonant concert bass drum boom, then a rising shimmer of bowed cymbal and warm brass chord that opens up and fades. No voices."),
    "gold_1": (5, False, 5, .95, "An explosion of triumph. Giant gong and cymbal crash, bright brass fanfare chord, cascading golden bells and glittering coins raining down, long shining tail. No voices."),
    "gold_2": (5, False, 5, .95, "Spectacular jackpot reveal. Thunderous impact, radiant major orchestral hit, church bells pealing and a waterfall of sparkling gold chimes. No voices."),
    "gold_3": (5, False, 5, .95, "A heavenly golden burst. Deep boom, soaring string and horn chord, shimmering tubular bells and a long rain of tiny golden glitter. No voices."),
    # Putting it down.
    "sleeve": (.6, False, .5, .6, "A trading card sliding snugly into a thin plastic penny sleeve, one short slick plastic swish ending in a soft tap." + CLOSE),
    "binder": (.7, False, .6, .85, "A thick ring binder closing shut. One solid satisfying padded thunk." + CLOSE),
    "sticker": (.5, False, .35, .75, "A price sticker slapped onto a card with a retail pricing gun. One sharp click and a flat papery slap." + CLOSE),
    "peel": (.6, False, .5, .5, "A small paper sticker peeled slowly off a glossy card, soft sticky tearing sound." + CLOSE),
    "coins_1": (1, False, .9, .7, "Three or four metal coins dropped on a wooden counter, bright cheerful clinks that settle quickly." + CLOSE),
    "coins_2": (1, False, .9, .7, "A few coins tossed into an open cash register drawer, quick bright jingle." + CLOSE),
    "coins_3": (1.8, False, 1.7, .8, "A generous handful of coins poured onto a wooden counter, rich bright cascade that settles." + CLOSE),
    "jar_1": (.5, False, .4, .55, "One stiff playing card dropped into an empty glass jar, tiny light tick against the glass." + CLOSE),
    "jar_2": (.5, False, .4, .55, "A small paper card falling into a glass mason jar with other cards, soft papery tap with a faint glass ring." + CLOSE),
    "jar_full": (1.6, False, 1.6, .75, "A metal lid popped off a glass mason jar, then a happy little bright three note bell flourish. No voices."),
    "row_done": (2, False, 2, .75, "A small brass desk bell dings twice, followed by a warm quick rising chime flourish. Cheerful achievement, no voices."),
    "set_done": (4, False, 4, .9, "A warm triumphant little brass and bell fanfare in a cozy hobby shop, ending in a shower of soft sparkles. No voices."),
    # The shop.
    "box_open": (1, False, .9, .75, "A cardboard trading card display box popped open along its perforated edge, crisp cardboard rip and a hollow pat." + CLOSE),
    "box_slide": (.6, False, .5, .5, "A light cardboard box slid a short way across a wooden table and stopping." + CLOSE),
    "page": (.6, False, .5, .5, "One stiff plastic binder page full of cards turned over, soft plastic flap." + CLOSE),
    "tap": (.5, False, .2, .45, "One tiny soft wooden click, like a small button pressed." + CLOSE),
    "no": (.5, False, .3, .5, "One soft dull knock on a cardboard box, a gentle low thud." + CLOSE),
    # Rooms.
    "amb_house": (20, True, 20, .32, "Inside a cozy kitchen at night. Soft refrigerator hum, a faint wall clock ticking in the next room, very light rain on the window." + QUIET),
    "amb_garage": (20, True, 20, .32, "Inside a suburban garage with the door closed during steady rain on the roof, soft low patter and a faint hum of a chest freezer." + QUIET),
    "amb_gas": (20, True, 20, .32, "Inside a small gas station store late at night. Soft buzz of fluorescent lights and drink coolers, very distant highway wash." + QUIET),
    "amb_lost": (20, True, 20, .32, "A quiet empty basement office at a train station. Low ventilation air, soft distant rumble of a train passing far away." + QUIET),
    "amb_good": (20, True, 20, .32, "A quiet wood-paneled study at night. Gentle fireplace crackling softly and a slow distant grandfather clock ticking." + QUIET),
}


def api_key():
    value = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not value:
        try:
            with KEY_FILE.open(encoding="utf-8") as handle:
                info = os.fstat(handle.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
                    raise ValueError(f"Use a key file owned by you with mode 600: {KEY_FILE}")
                value = handle.read(2048).strip()
        except FileNotFoundError:
            pass
    if not value or not value.isascii() or not value.isprintable() or any(c.isspace() for c in value):
        raise ValueError(f"Set ELEVENLABS_API_KEY or put the raw key in {KEY_FILE} (mode 600).")
    return value


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # A redirect must never forward the private key.


def fetch(name, key):
    seconds, loop, _, _, prompt = CUES[name]
    body = json.dumps({"text": prompt, "duration_seconds": seconds, "loop": loop,
                       "model_id": "eleven_text_to_sound_v2"}).encode()
    for attempt in range(4):
        request = urllib.request.Request(ENDPOINT, data=body, headers={
            "Content-Type": "application/json", "Accept": "audio/mpeg", "xi-api-key": key})
        try:
            with urllib.request.build_opener(NoRedirect()).open(request, timeout=120) as reply:
                sound = reply.read()
            break
        except urllib.error.HTTPError as error:
            error.close()
            if error.code != 429 or attempt == 3:
                raise ValueError(f"{name}: ElevenLabs returned HTTP {error.code}.") from None
            time.sleep(4 * (attempt + 1))
    if len(sound) < 512 or not (sound[:3] == b"ID3" or (sound[0] == 0xFF and sound[1] & 0xE0 == 0xE0)):
        raise ValueError(f"{name}: unexpected audio from ElevenLabs.")
    (RAW / f"{name}.mp3").write_bytes(sound)


def finish(name):
    """Trim the wait off the front, match levels and close the loops."""
    _, loop, longest, peak, _ = CUES[name]
    decoded = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", RAW / f"{name}.mp3", "-ar", str(RATE), "-ac", "2",
                              "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(decoded, "<f4").reshape(-1, 2).astype(float)
    loud = np.abs(x).max(1)
    if loop:
        x = x[RATE // 20:-RATE // 20]
        fade = min(len(x) // 4, RATE // 2)
        ramp = np.sin(np.linspace(0, np.pi / 2, fade))[:, None]
        x = np.concatenate([x[-fade:] * ramp[::-1] + x[:fade] * ramp, x[fade:-fade]])
    else:
        start = max(0, int(np.argmax(loud > loud.max() * .06)) - RATE // 500)
        x = x[start:start + int(longest * RATE)]
        x[:64] *= np.linspace(0, 1, 64)[:, None]
        fade = min(len(x) // 2, int(RATE * (.09 if longest < 1 else .5)))
        x[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))[:, None] ** 2
    # Loops are matched by loudness and one-shots by peak.
    x *= (peak * .22 / np.sqrt(np.mean(x ** 2))) if loop else peak / np.abs(x).max()
    x = np.tanh(x * 1.02) if loop else x
    if not name.startswith(("amb", "shiny", "bleed", "gold", "set", "row")):
        x = x.mean(1, keepdims=True)
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["oggenc", "-Q", "-r", "-B", "16", "-C", str(x.shape[1]), "-R", str(RATE), "-q", "5",
                    "-o", DESTINATION / f"{name}.ogg", "-"], input=pcm, check=True)


def make(name, key):
    if not (RAW / f"{name}.mp3").exists():
        fetch(name, key)
    finish(name)
    return name


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cues", nargs="*")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--all", action="store_true", help="fill in every missing sound (uses API credits)")
    parser.add_argument("--remix", action="store_true", help="reprocess the recordings already in build/audio_raw")
    args = parser.parse_args()
    if args.list or not (args.all or args.cues or args.remix):
        for cue, (seconds, loop, *_) in CUES.items():
            print(f"{cue:14s} {seconds:4.1f}s  {'loop' if loop else 'one-shot'}")
        sys.exit()
    DESTINATION.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    if args.remix:
        wanted = [n for n in CUES if (RAW / f"{n}.mp3").exists()]
    else:
        wanted = [n for n in (args.cues or CUES) if not (DESTINATION / f"{n}.ogg").exists()]
    unknown = [n for n in wanted if n not in CUES]
    if unknown:
        parser.error("unknown cues: " + ", ".join(unknown))
    failures = []
    secret = "" if args.remix else api_key()
    with ThreadPoolExecutor(3) as pool:
        for cue, job in [(n, pool.submit(make, n, secret)) for n in wanted]:
            try:
                print("Wrote", job.result(), flush=True)
            except (ValueError, OSError, subprocess.CalledProcessError) as error:
                failures.append(str(error))
    if failures:
        sys.exit("\n".join(failures))
