"""Import, start and run the Godot tests. Optionally build an APK.

  python3 tools/check.py [--apk build/PennySleeve.apk]
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def godot(*args, signing=False):
    env = os.environ.copy()
    if not signing:
        for key in tuple(env):
            if key.startswith("GODOT_ANDROID_KEYSTORE_"):
                del env[key]
    run = subprocess.run([env.get("GODOT_BIN", "godot"), "--headless", *args], cwd=ROOT, text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600, env=env)
    bad = run.returncode or re.search(r"^(?:SCRIPT |SHADER |USER )?ERROR:|^FATAL:|^FAILED:", run.stdout, re.M)
    print(run.stdout, end="", flush=True)
    if bad:
        raise SystemExit("Godot failed " + str(args))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apk", type=Path)
    options = parser.parse_args()
    godot("--editor", "--import")
    # Each test keeps its own save file, so they can run side by side.
    tests = sorted((ROOT / "tests").glob("*_test.gd"))
    with ThreadPoolExecutor(len(tests)) as pool:
        list(pool.map(lambda test: godot("--script", f"res://tests/{test.name}"), tests))
    if options.apk:
        apk = options.apk.resolve()
        apk.parent.mkdir(exist_ok=True, parents=True)
        godot("--export-release", "Android", str(apk), signing=True)
        sdk = Path(os.environ["ANDROID_HOME"]) / "build-tools" / "36.1.0"
        subprocess.run([sdk / "apksigner", "verify", "--verbose", apk], check=True)
        package = subprocess.check_output([sdk / "aapt", "dump", "badging", apk], text=True)
        print(package.splitlines()[0])
        if not package.startswith("package: name='dev.maccam912.penny_sleeve'"):
            sys.exit("Unexpected package")
