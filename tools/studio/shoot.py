"""Shoots card objects with Blender, a few at a time.

  python3 tools/studio/shoot.py [house:1,2 gas ...] [--draft] [--missing]

Blender's GPU jobs sometimes stall, so every batch has a time limit and is tried again.
--missing skips objects whose picture is newer than their model file.
"""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build/studio"
BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")
SETS = ("house", "garage", "gas", "lost", "good")
AT_ONCE, BATCH = 3, 5


def shoot(set_id, slots, flags, tries=3):
    left = list(slots)
    for attempt in range(tries):
        run = subprocess.Popen([BLENDER, "-b", "--factory-startup", "-P", str(HERE / "studio.py"), "--",
                                f"{set_id}:{','.join(map(str, left))}", *flags], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            log, _ = run.communicate(timeout=15 + (6 if "--draft" in flags else 22) * len(left))
        except subprocess.TimeoutExpired:
            run.kill()
            log, _ = run.communicate()
        done = [int(line.split()[2]) for line in log.splitlines() if line.startswith("SHOT")]
        left = [s for s in left if s not in done]
        if not left:
            return []
        if "Error" in log:
            print("\n".join(line for line in log.splitlines() if "Error" in line or "models/" in line), file=sys.stderr)
            if f"m{left[0]:02d}" in log or attempt == tries - 1:
                left = left[1:] and left  # a broken model fails the same way every time
                return left or [slots[-1]]
    return left


if __name__ == "__main__":
    flags = [a for a in sys.argv[1:] if a == "--draft"]
    jobs = []
    for want in [a for a in sys.argv[1:] if not a.startswith("--")] or SETS:
        set_id, _, chosen = want.partition(":")
        slots = [int(n) for n in chosen.split(",")] if chosen else list(range(26))
        if "--missing" in sys.argv:
            made = (HERE / "models" / f"{set_id}.py").stat().st_mtime
            slots = [s for s in slots if not all((OUT / f"{set_id}_{s:02d}_{kind}.png").exists() and (OUT / f"{set_id}_{s:02d}_{kind}.png").stat().st_mtime > made for kind in ("color", "shape"))]
        jobs += [(set_id, slots[i:i + BATCH], flags) for i in range(0, len(slots), BATCH)]
    with ThreadPoolExecutor(AT_ONCE) as pool:
        failed = [f"{job[0]}:{s}" for job, left in zip(jobs, pool.map(lambda j: shoot(*j), jobs)) for s in left]
    print("Shot", sum(len(j[1]) for j in jobs) - len(failed), "objects." + (" Failed: " + " ".join(failed) if failed else ""))
    sys.exit(bool(failed))
