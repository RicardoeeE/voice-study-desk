"""Make docs/desk.mp4, desk.gif and desk.png. Not needed to use the skill. Needs Playwright with Chrome, and ffmpeg.

  python docs/video/render.py stills       photograph the real page while desk.py changes it
  python docs/video/render.py 8 18 26      only those seconds, to look at them
  python docs/video/render.py video        every frame, then the MP4 and the GIF
"""
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT, STILLS, FRAMES = HERE.parent.parent, HERE / "stills", HERE / "frames"
FPS, WORKERS = 30, 6
SIZE = {"width": 1280, "height": 720}


def stills():
    STILLS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
        def desk(*args):
            subprocess.run([sys.executable, str(ROOT / "skills/voice-study-desk/desk.py"), d, *map(str, args)], check=True, capture_output=True)
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport=SIZE, device_scale_factor=3)
        shot = lambda name: (page.wait_for_timeout(4200), page.screenshot(path=str(STILLS / f"{name}.png")))
        desk("--sheet", ROOT / "example/sheet_1.txt", "--notes", ROOT / "example/notes.md", "--go", "1.2", "--view", "both")
        page.goto((Path(d) / "desk.html").as_uri())
        shot("both")
        box = page.locator("nav button").first.bounding_box()
        k = 1536 / SIZE["width"]
        (STILLS / "board.js").write_text(f"window.BOARD=[{(box['x'] + box['width'] / 2) * k:.0f},{(box['y'] + box['height'] / 2) * k:.0f}]", encoding="utf-8")
        page.locator("nav button").first.click()
        page.mouse.move(5, 700)
        shot("board")
        desk("--sheet", ROOT / "example/sheet_2.txt", "--view", "both")
        shot("solution")
        browser.close()


def shoot(job):
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto((HERE / "edit.html").as_uri())
        page.add_script_tag(path=str(STILLS / "board.js"))
        page.wait_for_function("[...document.images].every(i => i.complete && i.naturalWidth)")
        for t, name in job:
            page.evaluate("t => draw(t)", t)
            page.screenshot(path=str(FRAMES / name), type="jpeg", quality=95)
        total = page.evaluate("TOTAL")
        browser.close()
    return total


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True)


def video():
    total = shoot([])
    frames = [(i / FPS, f"{i:05}.jpg") for i in range(int(total * FPS))]
    with ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(shoot, [frames[k::WORKERS] for k in range(WORKERS)]))
    source = ["-framerate", FPS, "-i", FRAMES / "%05d.jpg"]
    ffmpeg(*source, "-vf", "scale=in_range=full:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-movflags", "+faststart", HERE.parent / "desk.mp4")
    ffmpeg("-ss", "3.2", "-t", "28.6", *source, "-vf", "fps=8,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=80[p];[b][p]paletteuse=dither=none:diff_mode=rectangle",
           HERE.parent / "desk.gif")
    ffmpeg("-i", STILLS / "both.png", "-vf", "scale=1440:-1", HERE.parent / "desk.png")


if __name__ == "__main__":
    FRAMES.mkdir(exist_ok=True)
    if sys.argv[1:] == ["stills"]:
        stills()
    elif sys.argv[1:] == ["video"]:
        shutil.rmtree(FRAMES)
        FRAMES.mkdir()
        video()
    else:
        shoot([(float(t), f"at_{t}.jpg") for t in sys.argv[1:]])
