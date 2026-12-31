# main.py

import sys
import time
import subprocess
from r2 import sync_from_r2, sync_to_r2

def run(cmd):
    print(f"[RUN] Start: {cmd}")
    started = time.monotonic()

    subprocess.run(cmd, shell=True, check=True)

    elapsed = time.monotonic() - started
    print(f"[RUN] Complete elapsed={elapsed:.2f}s: {cmd}")


def champion():
    run("python scraper/champion_scraper.py")
    run("python scraper/championdata_scraper.py")
    run("python scraper/make_ai_input.py")


def patch():
    run("python scraper/champion_scraper.py")
    run("python scraper/patch_scraper.py")
    run("python scraper/champion_lane.py")


def ai():
    run("python scraper/response_ai.py")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage:")
        print("python main.py champion")
        print("python main.py patch")
        print("python main.py ai")
        sys.exit(1)

    mode = sys.argv[1]

    if mode not in ("champion", "patch", "ai"):
        raise ValueError(f"unknown mode: {mode}")

    sync_from_r2(mode)

    try:
        if mode == "champion":
            champion()
        elif mode == "patch":
            patch()
        elif mode == "ai":
            ai()

        sync_to_r2(mode)

    except Exception:
        print(f"[RUN] mode={mode} failed; R2 upload skipped")
        raise