"""Numbered sheet for a voice lesson, as SVG, and a checker for the spoken script. Python 3.9+, no packages.

  python sheet.py lines.txt sheet.svg   draw it (desk.py --sheet draws it and shows it)
  python sheet.py --script script.md    check the chunks to say: "> **Line 3.** text"

In lines.txt each line is a line of the sheet. $...$ is set as a formula, and inside it ^{...} is an exponent. Start a line with
"blue:", "green:" or "red:" to colour it. Long lines wrap. It does not check the maths. Exit code 1 if something needs a look.
"""
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

COLOURS = {"blue": "#1f5fbf", "green": "#1a7f37", "red": "#b3261e"}
WIDTH, STEP, ROW, LEFT = 620, 54, 38, 72
SIZE = {"text": 27, "formula": 33, "exponent": 21}
FONT = {"text": "Segoe UI, Helvetica Neue, Arial, sans-serif", "formula": "Cambria, STIX Two Text, Times New Roman, serif"}
MAX_WORDS = 45


def pieces(line):
    """Split a line into (text, kind)."""
    for i, part in enumerate(line.split("$")):
        if i % 2 == 0:
            if part:
                yield part, "text"
            continue
        for j, x in enumerate(re.split(r"\^\{([^}]*)\}", part)):
            if x:
                yield x, "exponent" if j % 2 else "formula"


def width(line):
    """Rough width: fonts differ between systems, so this only warns."""
    def one(ch):
        if unicodedata.combining(ch):
            return 0
        if unicodedata.east_asian_width(ch) in "WF":
            return 1
        if ch in "%→←⇒⇔↔":
            return 1
        if ch in "−+=<>±×≈≠≤≥":
            return .7
        return .27 if ch in " .,:;'′|!ijl()[]·" else .85 if ch in "mwMW" else .62 if ch.isupper() else .52
    return sum(one(ch) * SIZE[kind] for x, kind in pieces(line) for ch in x)


def tspan(x, kind):
    x = escape(x)
    if kind == "exponent":
        return (f'<tspan font-family="{FONT["formula"]}" font-size="{SIZE[kind]}" dy="-12">{x}</tspan>'
                '<tspan dy="12" font-size="4"> </tspan>')
    return f'<tspan font-family="{FONT[kind]}" font-size="{SIZE[kind]}">{x}</tspan>'


def wrap(line):
    """Break a line into rows that fit. A formula is never split."""
    units = []
    for i, part in enumerate(line.split("$")):
        units += [f"${part}$"] if i % 2 else [x for x in re.split(r"(\s+|[\u3040-\u30ff\u3400-\u9fff])", part) if x]
    rows = [""]
    for unit in units:
        if rows[-1] and LEFT + width(rows[-1] + unit) > WIDTH - 10 and not unit.isspace():
            rows[-1] = rows[-1].rstrip()
            rows.append("")
        if rows[-1] or not unit.isspace():
            rows[-1] += unit
    return rows


def sheet(lines):
    """Return the SVG and a list of warnings."""
    warnings, body, top = [], [], 12
    if not 7 <= len(lines) <= 12:
        warnings.append(f"{len(lines)} lines (7 to 12 is the usual range)")
    for i, line in enumerate(lines, 1):
        line = re.sub(r"[\x00-\x1f\x7f]", " ", line)
        m = re.match(r"(blue|green|red):\s*(.*)", line)
        colour, text = (COLOURS[m[1]], m[2]) if m else ("#222222", line)
        text = re.sub(rf"^{i}[.)]\s+", "", text)  # the number is already in the circle
        if text.count("$") % 2:
            warnings.append(f"line {i}: a $ is missing")
        outside = "".join(text.split("$")[::2])
        if re.search(r"\^(?!\{)|_\{|\\\S|\^\{[^}]*\{", text) or "^{" in outside or "_" in "".join(text.split("$")[1::2]):
            warnings.append(f"line {i}: something would show up literally. Inside $...$ you can write ^{{...}}, not nested; "
                            "no LaTeX, and subscripts are real characters, such as V₁")
        if re.search(r"\[[^\]]*;[^\]]*\]", text):
            warnings.append(f"line {i}: looks like a matrix, which is not drawn")
        rows = wrap(text)
        if any(LEFT + width(row) > WIDTH - 10 for row in rows):
            warnings.append(f"line {i}: a formula or word may be too wide, look at it")
        if len(rows) > 3:
            warnings.append(f"line {i}: {len(rows)} rows, shorten it")
        y = top + STEP / 2
        body.append(f'<circle cx="34" cy="{y:g}" r="17" fill="#555555"/><text x="34" y="{y + 7:g}" font-size="20" fill="#ffffff" '
                    f'text-anchor="middle" font-family="{FONT["text"]}">{i}</text>')
        for k, row in enumerate(rows):
            body.append(f'<text x="{LEFT}" y="{y + 11 + ROW * k:g}" fill="{colour}" xml:space="preserve">'
                        + "".join(tspan(*x) for x in pieces(row)) + "</text>")
        top += STEP + ROW * (len(rows) - 1)
    height = top + 12
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}">'
            f'<rect width="{WIDTH}" height="{height}" fill="#ffffff"/>' + "".join(body) + "</svg>"), warnings


def check_script(text):
    """Yield (title, words, problems) for each quoted chunk."""
    for quote in re.findall(r"(?:^>.*\n?)+", text, re.M):
        quote = " ".join(line.lstrip("> ").strip() for line in quote.splitlines()).strip()
        m = re.match(r"\*\*(.+?)\*\*\s*(.+)$", quote)
        if not m:
            yield quote[:20], len(quote.split()), ["no bold title"]
            continue
        said, problems = m[2], []
        words = len(said.split())
        if words > MAX_WORDS:
            problems.append(f"over {MAX_WORDS} words")
        if re.search(r"[=+<>√′²³·∫$^/\[\]]|\d,\d|\w\(", said):
            problems.append("symbols the voice may misread")
        if len(re.findall(r"[?？]", said)) > 1:
            problems.append("more than one question")
        if "**" in said:
            problems.append("bold inside: is a blank line missing between chunks?")
        yield m[1], words, problems


SVG = "{http://www.w3.org/2000/svg}"
XLINK = "{http://www.w3.org/1999/xlink}"
SHAPES = set("svg g defs symbol use path rect circle ellipse line polyline polygon text tspan textPath title desc style linearGradient radialGradient stop "
             "clipPath mask pattern marker image filter feGaussianBlur feOffset feMerge feMergeNode feFlood feComposite feBlend feColorMatrix switch".split())
PICTURE = re.compile(r"data:image/(?:png|jpeg|gif|webp);base64,[A-Za-z0-9+/=\s]+")


def bad_css(value):
    """Styles may only use plain values and url(#part-of-this-drawing)."""
    plain = re.sub(r"url\(\s*[\"']?#[\w.:-]+[\"']?\s*\)", "", value)
    return re.search(r"[\\@<]|//|https?:|(?:url|src|image|image-set|cross-fade|element|paint|expression)\s*\(", plain, re.I)


def safe_svg(source):
    try:
        return rebuild_svg(source)
    except (RecursionError, MemoryError):
        return None, "it is too complex"


def rebuild_svg(source):
    """Return (drawing, None) or (None, reason). The drawing is written again from its shapes and texts, so nothing else can travel in it."""
    source = re.sub(r"<!DOCTYPE[^\[<>]*>", "", source, count=1)  # the plain one that drawing programs write
    if re.search(r"<!(?:DOCTYPE|ENTITY)", source, re.I):
        return None, "it defines entities"
    try:
        root = ET.fromstring(re.sub(r"\A\s*<\?xml[^>]*\?>", "", source).strip())
    except (ET.ParseError, ValueError) as e:
        return None, f"a browser would not draw it: {e}"
    if root.tag != SVG + "svg":
        return None, 'the root must be <svg xmlns="http://www.w3.org/2000/svg">'
    todo = [root]
    while todo:
        e = todo.pop()
        name = e.tag[len(SVG):]
        for key, value in list(e.attrib.items()):
            plain = key[len(XLINK):] if key.startswith(XLINK) else key
            if plain.lower().startswith("on"):
                return None, f"{plain} is not allowed"
            if plain == "href":
                if not (re.fullmatch(r"#[\w.:-]+", value) or name == "image" and PICTURE.fullmatch(value)):
                    return None, "it links to something outside"
            elif "}" in key or key == "src":
                del e.attrib[key]  # notes of the drawing program
            elif bad_css(value):
                return None, "it loads something from outside"
        if name == "style" and (len(e) or bad_css(e.text or "")):
            return None, "its styles load something from outside"
        for child in list(e):
            if child.tag == SVG + "metadata" or isinstance(child.tag, str) and re.match(r"\{[^}]*(inkscape|sodipodi)", child.tag):
                e.remove(child)
            elif not isinstance(child.tag, str) or not child.tag.startswith(SVG) or child.tag[len(SVG):] not in SHAPES:
                return None, f"<{str(child.tag).rsplit('}', 1)[-1]}> is not allowed"
            else:
                todo.append(child)
    ET.register_namespace("", SVG[1:-1])
    ET.register_namespace("xlink", XLINK[1:-1])
    return ET.tostring(root, encoding="unicode"), None


def size(root):
    """Width and height of a drawing, from its viewBox or its own size."""
    box = re.split(r"[\s,]+", root.get("viewBox", "").strip())
    w, h = box[2:] if len(box) == 4 else (root.get("width", ""), root.get("height", ""))
    w, h = (float(m[0]) if (m := re.match(r"\d+(?:\.\d+)?", x)) else 0 for x in (w, h))
    return (w, h) if w and h else (WIDTH, WIDTH * .6)


def only_inside(css):
    """Rewrite the styles of a drawing so that they reach the drawing and not the lines below. bad_css() has already refused every @rule."""
    rules = []
    for names, values in re.findall(r"([^{}]*)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", " ", css, flags=re.S)):
        names = [re.sub(r":root\b", ".drawing", n.strip()) for n in re.split(r",(?![^(]*\))", names)]
        if all(names) and not re.search(r"[\"']", re.sub(r"=\s*([\"'])[\w .:#-]*\1", "", "".join(names))):
            rules.append(", ".join(f"{n}:where(.drawing, .drawing *)" for n in names) + " {" + values + "}")
    return "\n".join(rules)


def with_drawing(lines_svg, drawing_svg, most=400):
    """Put a drawing above the numbered lines, both already checked."""
    top, low = ET.fromstring(drawing_svg), ET.fromstring(lines_svg)
    top.set("class", (top.get("class", "") + " drawing").strip())
    for e in top.iter(SVG + "style"):
        e.text = only_inside(e.text or "")
    w, h = size(top)
    k = min((WIDTH - 40) / w, most / h)
    if not top.get("viewBox"):
        top.set("viewBox", f"0 0 {w:g} {h:g}")
    head = h * k + 24
    for e, x, y, ew, eh in ((top, (WIDTH - w * k) / 2, 12, w * k, h * k), (low, 0, head, WIDTH, size(low)[1])):
        for name, value in zip(("x", "y", "width", "height"), (x, y, ew, eh)):
            e.set(name, f"{value:.1f}")
    total = head + size(low)[1]
    root = ET.Element(SVG + "svg", {"width": str(WIDTH), "height": f"{total:.0f}", "viewBox": f"0 0 {WIDTH} {total:.0f}"})
    ET.SubElement(root, SVG + "rect", {"width": str(WIDTH), "height": f"{total:.0f}", "fill": "#ffffff"})
    root.extend((top, low))
    return ET.tostring(root, encoding="unicode")


def read(path):
    try:
        return Path(path).read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise UnicodeError(f"{Path(path).name} is not in UTF-8: open it and save it as UTF-8") from None


def load(path):
    """Read a list of lines, or an SVG of your own. Return (svg or None, warnings)."""
    source = read(path)
    if str(path).lower().endswith(".svg"):
        svg, reason = safe_svg(source)
        return svg, [f"Drawing not shown: {reason}"] if reason else []
    lines = [line.strip() for line in source.splitlines() if line.strip()]
    if not 1 <= len(lines) <= 99:
        return None, [f"Sheet not shown: it has {len(lines)} lines, and 7 to 12 is the usual range"]
    return sheet(lines)


def main(args):
    if len(args) == 2 and args[0] == "--script":
        rows = list(check_script(read(args[1])))
        for title, words, problems in rows:
            print(f"{title:<22}{words:>3} words  {'CHECK: ' + ', '.join(problems) if problems else 'OK'}")
        if not rows:
            print("No chunks found. Write them as: > **Line 1.** text")
        return int(not rows or any(r[2] for r in rows))
    if len(args) != 2 or args[0].startswith("-") or not args[1].lower().endswith(".svg"):
        print(__doc__)
        return 2
    svg, warnings = load(args[0])
    if svg is not None:
        Path(args[1]).write_text(svg, encoding="utf-8")
    print("\n".join(warnings) or "OK")
    return int(bool(warnings))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, UnicodeError) as e:
        sys.exit(f"Could not read or write a file: {e}")
