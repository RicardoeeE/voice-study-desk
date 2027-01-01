"""Put the generated voices in order and write the timeline that edit.html follows. Needs ffmpeg.

  python tools/video/voices.py claude.mp3 learner.mp3

Each voice can have several files, with commas. Their lines go with two seconds of silence between them; SCRIPT says which one goes where. Writes stills/track.wav and stills/timeline.js.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "stills"
# who, which of its lines, text on screen, pause before it, what the board does: (pictures from the previous line's end to this one's, zoom)
SCRIPT = [
    ("Me", 0, "Why is the work the area under the curve?", .4, ["thermo0"], None),
    ("Claude", 0, "Because you're adding up pressure,|times a little bit of volume, all the way along.", .5, [f"thermo{n}" for n in range(1, 7)], None),
    ("Me", 1, "Wait, I'm lost on line 3.", .8, [], "line"),
    ("Claude", 1, "Line 3, slower. Pressure times volume never changes here: it's always 200.|So the pressure is 200, divided by the volume.", .5, ["slow1", "slow2", "slow3", "slow4"], "all"),
    ("Claude", 2, "It's in your notes too: section 2.1, under “Why”.", .4, ["thermo6"], "notes"),
    ("Claude", 6, "Your turn. To get twice the work, what must the final volume be?", .6, ["question"], "all"),
    ("Me", 5, "Hmm... nine litres?", .8, [], None),
    ("Claude", 7, "Yes. The logarithm of 9 is twice the logarithm of 3.", .4, [], None),
    ("Me", 2, "Ah, okay. And in this circuit, why 8 volts?", .5, ["circuit0"], None),
    ("Claude", 3, "There's one path, so one current: 2 amps.|Through 4 ohms, that makes 8 volts.", .4, [f"circuit{n}" for n in range(1, 7)], None),
    ("Me", 3, "What is an eigenvector, really?", .5, ["algebra0"], None),
    ("Claude", 4, "It's a vector the matrix doesn't turn. It only makes it longer.", .4, [f"algebra{n}" for n in range(1, 7)], None),
    ("Me", 6, "And not for studying? Can you plan my day?", .8, ["day0"], None),
    ("Claude", 8, "Sure. The fixed things first, the hard one while you're fresh,|and some time left empty on purpose.", .4, [f"day{n}" for n in range(1, 7)], None),
    ("Me", 7, "Which fridge should I buy?", .5, ["buy0"], None),
    ("Claude", 9, "The cheap one costs more after 6 years. Look where the lines cross.", .4, [f"buy{n}" for n in range(1, 7)], None),
    ("Me", 8, "And will this sofa fit?", .5, ["sofa0"], None),
    ("Claude", 10, "Yes. And you still have 1.25 metres to walk past.", .4, [f"sofa{n}" for n in range(1, 7)], None),
]


def lines(path):
    """[(file, start, end)] of the lines of a file, found by the silences."""
    log = subprocess.run(["ffmpeg", "-i", str(path), "-af", "silencedetect=noise=-38dB:d=1.2", "-f", "null", "-"], capture_output=True, text=True).stderr
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout)
    gaps = list(zip([float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)], [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]))
    cuts = [(a, b) for a, b in gaps if a > .2 and b < total - .2]
    marks = [(a, b) for a, b in zip([0] + [b for _, b in cuts], [a for a, _ in cuts] + [total])]
    return [(path, max(0, a - .05), min(total, b + .12)) for a, b in marks]


def main(claude, learner):
    OUT.mkdir(exist_ok=True)
    voices = {who: [x for path in files.split(",") for x in lines(path)] for who, files in (("Claude", claude), ("Me", learner))}
    for who, found in voices.items():
        need = max(s[1] for s in SCRIPT if s[0] == who) + 1
        assert len(found) == need, f"{who}: {len(found)} lines found, {need} expected"
    t, shots, caps, cam, parts, zoom = 0.0, [], [], [[0, "all"]], [], "all"
    for who, which, text, pause, pictures, look in SCRIPT:
        before, (path, a, b) = t, voices[who][which]
        start = t + pause
        t = start + b - a
        parts.append((path, a, b, start))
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
    total = round(end + 8, 1)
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
