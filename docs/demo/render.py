"""Render docs/demo.mp4 and docs/demo.gif from demo.html. Needs Playwright with Chrome, and ffmpeg. Not needed to use the skill.

  python docs/demo/render.py            everything
  python docs/demo/render.py 8 40       only those seconds, as PNG, in docs/demo/frames
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FRAMES, FPS, WORKERS = HERE / "frames", 15, 6


def shoot(job):
    """Each worker has its own browser and draws one frame of every WORKERS."""
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1280, "height": 720})
        page.goto((HERE / "demo.html").as_uri())
        page.wait_for_load_state("networkidle")
        for t, name in job:
            page.evaluate("t => draw(t)", t)
            page.screenshot(path=str(FRAMES / name))
        browser.close()


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


if __name__ == "__main__":
    FRAMES.mkdir(exist_ok=True)
    if sys.argv[1:]:
        shoot([(float(t), f"at_{t}.png") for t in sys.argv[1:]])
        sys.exit()
    total = 57
    frames = [(i / FPS, f"{i:05}.png") for i in range(total * FPS)]
    with ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(shoot, [frames[k::WORKERS] for k in range(WORKERS)]))
    source = ["-framerate", str(FPS), "-i", str(FRAMES / "%05d.png")]
    ffmpeg(*source, "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(HERE.parent / "demo.mp4"))
    # The GIF is the call only, smaller and slower, for the README.
    ffmpeg("-ss", "4.6", "-t", "46.4", *source, "-vf",
           "fps=6,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=none", str(HERE.parent / "demo.gif"))
