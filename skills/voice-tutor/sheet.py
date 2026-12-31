"""Numbered sheet for a voice lesson, as SVG, and a checker for the spoken script. Python 3.9+, no packages.

  python sheet.py lines.txt --board DIR    draw the sheet and show it on DIR/board.html (open that page once; it follows changes)
  python sheet.py lines.txt sheet.svg      only draw it
  python sheet.py drawing.svg --board DIR  show an SVG of your own
  python sheet.py --script script.md       check the chunks to say: "> **Line 3.** text"

In lines.txt each line is a line of the sheet. $...$ is set as a formula, and inside it ^{...} is an exponent. Start a line with
"blue:", "green:" or "red:" to colour it. Long lines wrap. It does not check the maths. Exit code 1 if something needs a look.
"""
import hashlib
import re
import shutil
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
        units += [f"${part}$"] if i % 2 else [x for x in re.split(r"(\s+)", part) if x]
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
        if text.count("$") % 2:
            warnings.append(f"line {i}: a $ is missing")
        outside = "".join(text.split("$")[::2])
        if re.search(r"\^(?!\{)|_\{|\\[A-Za-z]|\^\{[^}]*\{", text) or "^{" in outside:
            warnings.append(f"line {i}: something would show up literally. Inside $...$ you can write ^{{...}}, not nested; "
                            "no subscripts and no LaTeX")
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


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)  # the board never reads half a file


def main(args):
    if len(args) == 2 and args[0] == "--script":
        rows = list(check_script(Path(args[1]).read_text(encoding="utf-8-sig")))
        for title, words, problems in rows:
            print(f"{title:<22}{words:>3} words  {'CHECK: ' + ', '.join(problems) if problems else 'OK'}")
        if not rows:
            print('No chunks found. Write them as: > **Line 1.** text')
        return int(not rows or any(r[2] for r in rows))
    if len(args) == 3 and args[1] == "--board":
        target = Path(args[2]) / "sheet.svg"
    elif len(args) == 2 and args[0] != "--board" and args[1].lower().endswith(".svg"):
        target = Path(args[1])
    else:
        print(__doc__)
        return 2
    source = Path(args[0]).read_text(encoding="utf-8-sig")
    if args[0].lower().endswith(".svg"):
        try:
            if ET.fromstring(source).tag != "{http://www.w3.org/2000/svg}svg":
                raise ET.ParseError('the root must be <svg xmlns="http://www.w3.org/2000/svg">')
        except ET.ParseError as e:
            print(f"Not shown, a browser would not draw this SVG: {e}")
            return 1
        svg, warnings = source, []
    else:
        svg, warnings = sheet([line.strip() for line in source.splitlines() if line.strip()])
    write(target, svg)
    if len(args) == 3:
        page = target.with_name("board.html")
        shutil.copyfile(Path(__file__).with_name("board.html"), page)
        write(target.with_name("version.js"), f'version("{hashlib.sha256(svg.encode()).hexdigest()[:12]}")')
        print("Board:", page.resolve().as_uri())
    print("\n".join(warnings) or "OK")
    return int(bool(warnings))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, UnicodeError) as e:
        sys.exit(f"Could not read or write a file (text files must be UTF-8): {e}")
