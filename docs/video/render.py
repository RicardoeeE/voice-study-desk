"""Make docs/desk.mp4, desk.gif and desk.png. Not needed to use the skill. Needs Playwright with Chrome, and ffmpeg.

  python docs/video/voices.py claude.mp3 learner.mp3   first, the voices and the timeline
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
    example = ROOT / "example"
    with tempfile.TemporaryDirectory() as d, sync_playwright() as p:
        def desk(*args):  # its exit code is 1 when a sheet has fewer lines than usual
            subprocess.run([sys.executable, str(ROOT / "skills/voice-study-desk/desk.py"), d, *map(str, args)], capture_output=True)
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport=SIZE, device_scale_factor=3)

        def shot(name, wait=1500):
            page.wait_for_timeout(wait)
            page.screenshot(path=str(STILLS / f"{name}.png"))
        thermo, part = example / "thermodynamics", Path(d) / "part.txt"
        desk("--notes", thermo / "notes.md", "--go", "2.1", "--view", "both")
        page.goto((Path(d) / "desk.html").as_uri())
        shot("thermo0", 4200)
        lines = (thermo / "sheet.txt").read_text(encoding="utf-8").splitlines()
        for n in range(1, len(lines)):  # the last one is the question, which comes later
            part.write_text("\n".join(lines[:n]), encoding="utf-8")
            desk("--sheet", part, "--drawing", thermo / "drawing.svg")
            shot(f"thermo{n}")
        slow = (thermo / "sheet_line_3.txt").read_text(encoding="utf-8").splitlines()
        for n in range(1, len(slow) + 1):
            part.write_text("\n".join(slow[:n]), encoding="utf-8")
            desk("--sheet", part, "--drawing", thermo / "drawing.svg")
            shot(f"slow{n}")
        desk("--sheet", thermo / "sheet.txt", "--drawing", thermo / "drawing.svg", "--view", "board")
        shot("question")
        for name, folder, go in (("circuit", "circuits", "3.1"), ("algebra", "linear-algebra", "4.1"), ("bernoulli", "", "1.2")):
            source = example / folder
            drawing = ["--drawing", source / "drawing.svg"] if folder else []
            lines = (source / ("sheet.txt" if folder else "sheet_1.txt")).read_text(encoding="utf-8").splitlines()
            part.write_text(lines[0], encoding="utf-8")
            desk("--sheet", part, *drawing, "--notes", source / "notes.md", "--go", go, "--view", "both")
            shot(f"{name}1", 5200)
            if folder:  # only the drawing, while the question is asked
                desk("--sheet", source / "drawing.svg")
                shot(f"{name}0")
            for n in range(2, len(lines)):
                part.write_text("\n".join(lines[:n]), encoding="utf-8")
                desk("--sheet", part, *drawing)
                shot(f"{name}{n}")
        browser.close()


def shoot(job):
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto((HERE / "edit.html").as_uri())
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
    ffmpeg(*source, "-i", STILLS / "track.wav", "-vf", "scale=in_range=full:out_range=tv,format=yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-movflags", "+faststart", HERE.parent / "desk.mp4")
    ffmpeg("-t", "60.5", *source, "-vf", "fps=4,scale=900:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=80[p];[b][p]paletteuse=dither=none:diff_mode=rectangle",
           HERE.parent / "desk.gif")
    ffmpeg("-i", STILLS / "thermo6.png", "-vf", "scale=1440:-1", HERE.parent / "desk.png")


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
