"""Put the generated voices in order and write the timeline that edit.html follows. Needs ffmpeg.

  python docs/video/voices.py claude.mp3 learner.mp3

Each file has its lines in the order of SCRIPT, with two seconds of silence between them. Writes stills/track.wav and stills/timeline.js.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "stills"
# who, text on screen, pause before it, what the board does: (pictures from the previous line's end to this one's, zoom)
SCRIPT = [
    ("Me", "Why is the work the area under the curve?", .4, ["thermo0"], None),
    ("Claude", "Because you're adding up pressure,|times a little bit of volume, all the way along.", .5, [f"thermo{n}" for n in range(1, 7)], None),
    ("Me", "Wait, I'm lost on line 3.", .9, [], "line"),
    ("Claude", "Line 3, slower. Pressure times volume never changes here: it's always 200.|So the pressure is 200, divided by the volume.", .5, ["slow1", "slow2", "slow3", "slow4"], "all"),
    ("Claude", "It's in your notes too: section 2.1, under “Why”.", .5, ["thermo6"], "notes"),
    ("Me", "Ah, okay. And in this circuit, why 8 volts?", .6, ["circuit0"], "all"),
    ("Claude", "There's one path, so one current: 2 amps.|Through 4 ohms, that makes 8 volts.", .4, [f"circuit{n}" for n in range(1, 7)], None),
    ("Me", "What is an eigenvector, really?", .7, ["algebra0"], None),
    ("Claude", "It's a vector the matrix doesn't turn. It only makes it longer.", .4, [f"algebra{n}" for n in range(1, 7)], None),
    ("Me", "How does this one become linear?", .7, ["bernoulli1"], None),
    ("Claude", "Divide by y squared, and call one over y, u. Now it's linear.", .4, [f"bernoulli{n}" for n in range(2, 8)], None),
    ("Claude", "Your turn. To get twice the work, what must the final volume be?", .8, ["question"], None),
    ("Me", "Hmm... nine litres?", 1.1, [], None),
    ("Claude", "Yes. The logarithm of 9 is twice the logarithm of 3.", .5, [], None),
]


def lines(path, n):
    """[(start, end)] of the n lines of a file, found by the silences."""
    log = subprocess.run(["ffmpeg", "-i", str(path), "-af", "silencedetect=noise=-38dB:d=1.2", "-f", "null", "-"], capture_output=True, text=True).stderr
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout)
    gaps = list(zip([float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)], [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]))
    cuts = [(a, b) for a, b in gaps if a > .2 and b < total - .2]
    marks = [(a, b) for a, b in zip([0] + [b for _, b in cuts], [a for a, _ in cuts] + [total])]
    assert len(marks) == n, f"{path}: {len(marks)} lines found, {n} expected"
    return [(max(0, a - .05), min(total, b + .12)) for a, b in marks]


def main(claude, learner):
    OUT.mkdir(exist_ok=True)
    files = {"Claude": claude, "Me": learner}
    left = {who: lines(p, sum(s[0] == who for s in SCRIPT)) for who, p in files.items()}
    t, shots, caps, cam, parts, zoom = 0.0, [], [], [[0, "all"]], [], "all"
    for who, text, pause, pictures, look in SCRIPT:
        before, (a, b) = t, left[who].pop(0)
        start = t + pause
        t = start + b - a
        parts.append((files[who], a, b, start))
        for k, name in enumerate(pictures):  # one by one while it speaks; a single picture is there from the start
            shots.append([round(before + pause * .6 + (t - before) * .86 * k / max(1, len(pictures)), 2), name])
        chunks = text.split("|")
        at = start
        for c in chunks:
            length = (b - a) * len(c) / sum(map(len, chunks))
            caps.append([round(at - .1, 2), round(at + length + .25, 2), who, c])
            at += length
        if look:
            cam += [[round(before + .05, 2), zoom], [round(before + .95, 2), look]]
            zoom = look
    shots[0][0] = 0  # there is a picture from the first frame
    end = round(t + .9, 2)
    total = round(end + 5.5, 1)
    (OUT / "timeline.js").write_text(f"window.LINE={json.dumps({'shots': shots, 'caps': caps, 'cam': cam, 'end': end, 'total': total}, ensure_ascii=False)}", encoding="utf-8")
    inputs, graph = [], []
    for k, (path, a, b, start) in enumerate(parts):
        inputs += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(path)]
        graph.append(f"[{k}]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st={b - a - .05:.3f}:d=0.05,adelay={int(start * 1000)}:all=1[a{k}]")
    mix = "".join(f"[a{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur={total},atrim=0:{total}[out]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(graph) + ";" + mix, "-map", "[out]", "-ar", "48000", str(OUT / "track.wav")], check=True)
    print(f"{total} s, {len(parts)} lines")


if __name__ == "__main__":
    main(*sys.argv[1:])
