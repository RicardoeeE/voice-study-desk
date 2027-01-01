"""Study desk: the board and your notes side by side in one browser page. Python 3.9+, no packages.

  python desk.py DIR --notes notes.md [--go 2.1]   put your notes next to the board (Markdown, with $...$ formulas)
  python desk.py DIR --go 2.3                      the open page jumps to that section (a number, or words of its title)
  python desk.py DIR --view board|both|notes       hide or show a side
  python desk.py DIR --sheet lines.txt             change the board (a list of lines, or an .svg)
  python desk.py DIR --sheet lines.txt --drawing figure.svg   the same, with a drawing above the lines
  python desk.py DIR --serve [PORT]                also offer it at a private address of this computer (Ctrl+C stops it)

Open DIR/desk.html once; it follows every change. The notes are only read; their local images are copied to DIR/media.
--serve is for the browser pane of the Claude app, which shows a page opened as a file without the files beside it.
"""
import argparse
import functools
import hashlib
import hmac
import html
import html.parser
import http.server
import json
import os
import re
import secrets
import shutil
import sys
import time
import uuid
from pathlib import Path
from urllib.parse import unquote

import sheet as sheets

HERE = Path(__file__).resolve().parent
MAX_BYTES = 10_000_000  # an image
MAX_NOTES = 2_000_000
MAX_SECONDS = 20
deadline = float("inf")
# Markdown to HTML: what study notes use. Any other HTML is shown as text.
PLACE = re.compile(r'\x00\d*\x00?')
RULE = re.compile(r'\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*')
ITEM = re.compile(r'(\s*)(\d{1,4}[.)]|[-*+])\s+(.*)')
TAG = re.compile(r'''</?(?:(?:details|summary|br|sub|sup|img)(?:\s[^<>]*)?|(?:a|b|i)(?:\s+[\w:-]+\s*=\s*(?:"[^"<>]*"|'[^'<>]*'))*\s*)/?>''', re.I)
FORMULA = re.compile(r'(?<![\\$])\$(?=\S)([^$\n]+?)(?<=\S)\$(?![\d$])')
BLOCK = re.compile(r'\s*(\$\$|\\\[|```|>|#{1,6} |</?details|<summary|<a id)')


SECRET = secrets.token_bytes(32)  # new on every run


def signed(name):
    return "image:" + hmac.new(SECRET, name.encode("utf-8", "replace"), "sha256").hexdigest() + ":" + name


def url(u, base, image=False):
    u = re.sub(r'''\s+(?:"[^"]*"|'[^']*')$''', '', PLACE.sub('', u).strip())  # [text](address "title")
    if not image: return html.escape(u) if re.match(r'https?://|#', u, re.I) else '#'
    if sheets.PICTURE.fullmatch(u): return html.escape(u)
    for name in (u, unquote(u)):
        # Only a path that starts at the notes: no drive, no root, no scheme. So it can never name another computer or a device.
        if re.match(r'[\\/]', name) or re.search(r'[:?*"<>|\x00-\x1f]', name): return '#'
        try:
            if (base / name).is_file(): return html.escape(signed(name))
        except (OSError, ValueError):  # a name the system does not accept
            pass
    return '#'


def inline(s, base):
    if len(s) > 5000: return html.escape(s)
    s, kept = s.replace('\0', ''), []

    def keep(h):
        kept.append(h)
        return f'\x00{len(kept) - 1}\x00'

    def tag(m):
        # Rebuilt from a short list of attributes: notes may come from someone else.
        name = re.match(r'</?(\w+)', m[0])[1].lower()
        if m[0].startswith('</'): return keep(f'</{name}>')
        o = '<' + name
        for a, v1, v2 in re.findall(r'''([a-z]+)\s*=\s*(?:"([^"]*)"|'([^']*)')''', m[0], re.I):
            a, v = a.lower(), html.unescape(PLACE.sub('', v1 or v2))
            if a in ('href', 'src'): o += f' {a}="{url(v, base, image=a == "src")}"'
            elif a == 'id': o += f' id="n-{html.escape(v)}"'  # never the id of a part of the page
            elif a in ('alt', 'title') or a == 'width' and re.fullmatch(r'\d{1,4}%?', v): o += f' {a}="{html.escape(v)}"'
        if name == 'details' and re.search(r'\sopen\b', m[0], re.I): o += ' open'
        return keep(o + '>')

    def image(m):
        alt = html.escape(html.unescape(PLACE.sub('', m[1])))
        return keep(f'<img alt="{alt}" src="{url(html.unescape(m[2]), base, image=True)}">')

    s = re.sub(r'(`+)(.+?)\1', lambda m: keep(f'<code>{html.escape(m[2].strip())}</code>'), s)
    s = re.sub(r'\\\(((?:[^\\]|\\(?![()]))+?)\\\)', lambda m: keep(f'<span class="m">{html.escape(m[1])}</span>'), s)
    s = re.sub(r'(?<!\\)\\\[((?:[^\\]|\\(?!\]))+?)\\\]', lambda m: keep(f'<span class="m">{html.escape(m[1])}</span>'), s)
    s = re.sub(r'\$\$(.+?)\$\$', lambda m: keep(f'<span class="m">{html.escape(m[1])}</span>'), s)
    s = FORMULA.sub(lambda m: keep(f'<span class="m">{html.escape(m[1])}</span>'), s)
    s = re.sub(r'\]\(<([^<>]*)>\)', lambda m: '](' + m[1].replace(' ', '%20').replace('(', '%28').replace(')', '%29') + ')', s)
    s = TAG.sub(tag, s)
    s = html.escape(s)
    s = re.sub(r'!\[([^\[\]]*)\]\(((?:[^()]|\([^()]*\))+)\)', image, s)
    s = re.sub(r'!?\[\[(?:[^\[\]|]*\|)?([^\[\]|]+)\]\]', r'\1', s)
    s = re.sub(r'\[([^\[\]]+)\]\(((?:[^()]|\([^()]*\))+)\)', lambda m: keep(f'<a href="{url(html.unescape(m[2]), base)}">') + m[1] + '</a>', s)
    s = re.sub(r'\*\*(?=\S)((?:[^*]|\*(?!\*))+?)(?<=\S)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<![\w\\])__(?=\S)((?:[^_]|_(?!_))+?)(?<=\S)__(?!\w)', r'<b>\1</b>', s)
    s = re.sub(r'(?<![\w\\_])_(?=[^\s_])([^_]+?)(?<=\S)_(?!\w)', r'<i>\1</i>', s)
    s = re.sub(r'~~(?=\S)([^~]+?)(?<=\S)~~', r'<s>\1</s>', s)
    s = re.sub(r'==(?=\S)([^=]+?)(?<=\S)==', r'<mark>\1</mark>', s)
    s = re.sub(r'(?<![\w*\\])\*(?=[^\s*])([^*]+?)(?<=\S)\*(?![\w*])', r'<i>\1</i>', s)
    s = re.sub(r'\\([\\`*_{}\[\]()#+.!|$-])', r'\1', s)
    for _ in range(9): s = re.sub(r'\x00(\d{1,5})\x00', lambda m: kept[int(m[1])] if int(m[1]) < len(kept) else '', s)
    return s


def cells(l):
    l = l.strip()
    if l.startswith('|'): l = l[1:]
    r, c, code, i = [], '', False, 0
    formulas = {m.start(): m.end() for m in FORMULA.finditer(l)}
    while i < len(l):
        if i in formulas and not code: c += l[i:formulas[i]].replace('\\|', '|'); i = formulas[i]; continue
        if l[i] == '\\' and l[i + 1:i + 2] == '|': c += '|'; i += 2; continue
        if l[i] == '`': code = not code
        if l[i] == '|' and not code: r.append(c); c = ''
        else: c += l[i]
        i += 1
    if c.strip(): r.append(c)
    return [x.strip() for x in r]


def indent(l): return len(l) - len(l.lstrip())


def own_line(L):
    """Give a $$ that opens at the end of a line of text, or of a list, a line of its own."""
    o, code = [], False
    for l in L:
        s = l.strip()
        if s.startswith('```'): code = not code
        if not code and s.endswith('$$') and not s.startswith(('$$', '>')) and '|' not in s and s.count('$$') % 2:
            m = ITEM.match(l)
            o += [l.rstrip()[:-2], ' ' * (len(m[1]) + len(m[2]) + 1 if m else indent(l)) + '$$']
        else: o.append(l)
    return o


def convert(L, base, depth=0):
    if depth > 20: return '<p>' + html.escape(' '.join(L)) + '</p>'
    L = own_line(L)
    o, i = [], 0
    is_table = lambda k: '|' in L[k] and len(L[k]) < 5000 and k + 1 < len(L) and '|' in L[k + 1] and len(L[k + 1]) < 5000 and RULE.fullmatch(L[k + 1])
    lin = lambda s: inline(s, base)
    while i < len(L):
        if time.monotonic() > deadline: raise ValueError('the notes take too long to read')
        l, s = L[i], L[i].strip()
        if not s: i += 1; continue
        if s.startswith('```'):
            b = []; i += 1
            while i < len(L) and not L[i].strip().startswith('```'): b.append(L[i]); i += 1
            i += 1; o.append('<pre>' + html.escape('\n'.join(b)) + '</pre>'); continue
        mark = '\\]' if s.startswith('\\[') else '$$' if s.startswith('$$') and not re.match(r'\$\$.+?\$\$.', s) else ''
        end = next((k for k in range(i, len(L)) if mark in (s[2:] if k == i else L[k])), None) if mark else None
        if end is not None:  # one that never closes is shown as text, and so does not take the rest of the notes with it
            b = [s[2:]] + [x.strip() for x in L[i + 1:end + 1]]
            b[-1], rest = b[-1].split(mark, 1)
            o.append('<div class="f">' + html.escape('\n'.join(b)) + '</div>')
            i = end + 1
            if rest.strip(): i -= 1; L[i] = rest.strip()  # what comes after the formula is read as one more line
            continue
        if s.startswith('>'):
            b = []
            while i < len(L) and L[i].lstrip().startswith('>'): b.append(re.sub(r'^\s*> ?', '', L[i])); i += 1
            b[0] = re.sub(r'^\[!(\w+)\][+-]?\s*(.*)', lambda m: '**' + (m[2].replace('**', '') or m[1].capitalize()) + '**', b[0])
            o.append('<blockquote>' + convert(b, base, depth + 1) + '</blockquote>'); continue
        if is_table(i):
            r = '<tr>' + ''.join(f'<th>{lin(x)}</th>' for x in cells(l)) + '</tr>'; i += 2
            while i < len(L) and L[i].strip() and '|' in L[i]:
                r += '<tr>' + ''.join(f'<td>{lin(x)}</td>' for x in cells(L[i])) + '</tr>'; i += 1
            o.append(f'<div class="table"><table>{r}</table></div>'); continue
        if re.fullmatch(r'(-{3,}|\*{3,}|_{3,})', s): o.append('<hr>'); i += 1; continue
        if m := re.match(r'(#{1,6}) (.*)', s): o.append(f'<h{len(m[1])}>{lin(m[2])}</h{len(m[1])}>'); i += 1; continue
        if m := ITEM.match(l):
            ind, num, it, blank = len(m[1]), m[2][0].isdigit(), [], False
            while i < len(L):
                x, p = L[i], ITEM.match(L[i])
                if not x.strip():
                    if i + 1 < len(L) and L[i + 1].strip() and (indent(L[i + 1]) > ind or ((q := ITEM.match(L[i + 1])) and len(q[1]) == ind and q[2][0].isdigit() == num)): blank = True; it[-1].append(''); i += 1; continue
                    break
                if p and len(p[1]) <= ind:
                    if len(p[1]) < ind or p[2][0].isdigit() != num: break
                    it.append([p[3]])
                elif indent(x) > ind: it[-1].append(x)
                elif not blank and not BLOCK.match(x) and not is_table(i): it[-1].append(' ' * (ind + 2) + x)
                else: break
                blank = False; i += 1
            r = ''
            for x in it:
                k, text = 1, x[0]
                while k < len(x) and x[k].strip() and not ITEM.match(x[k]) and not BLOCK.match(x[k]) and not x[k].strip().startswith('|'): text += ' ' + x[k].strip(); k += 1
                rest = x[k:]; n = min([indent(y) for y in rest if y.strip()] or [0])
                r += '<li>' + lin(text) + convert([y[n:] for y in rest], base, depth + 1) + '</li>'
            t = 'ol' if num else 'ul'
            o.append(f'<{t}' + (f' start="{int(m[2][:-1])}"' if num else '') + f'>{r}</{t}>'); continue
        if re.match(r'</?details|<summary|<a id', s): o.append(lin(s)); i += 1; continue
        p = [s]; i += 1
        while i < len(L) and L[i].strip() and not BLOCK.match(L[i]) and not ITEM.match(L[i]) and not is_table(i): p.append(L[i].strip()); i += 1
        o.append('<p>' + lin(' '.join(p)) + '</p>')
    return '\n'.join(o)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    for wait in (.05, .1, .2, .4, 0):  # on Windows it fails while the browser is reading the old one
        try:
            return tmp.replace(path)
        except PermissionError:
            if not wait:
                raise
            time.sleep(wait)


class Gate(html.parser.HTMLParser):
    """Last gate: writes the page body again with only these tags and attributes, whatever convert() produced."""
    TAGS = set("p a b i s mark br hr sub sup img details summary table tr th td div span pre code blockquote ul ol li h1 h2 h3 h4 h5 h6".split())

    def __init__(self, base, folder):
        super().__init__(convert_charrefs=True)
        self.base, self.folder, self.out, self.images = base, folder, [], {}

    def handle_starttag(self, tag, attrs):
        if tag not in self.TAGS:
            return
        keep = {}
        for name, value in attrs:
            value = value or ""
            if name in keep:
                continue
            if name == "class" and value in ("f", "m", "table") or name in ("start", "width") and re.fullmatch(r"\d{1,4}%?", value) or name in ("alt", "title"):
                keep[name] = value
            elif name == "id" and value.startswith("n-"):
                keep[name] = value
            elif name == "open" and tag == "details":
                keep[name] = ""
            elif name == "href" and tag == "a" and re.match(r"https?://|#", value, re.I):
                keep[name] = value
            elif name == "src" and tag == "img":
                if value not in self.images:  # each one is read once, however many times it appears
                    if time.monotonic() > deadline:
                        raise ValueError("the notes take too long to read")
                    self.images[value] = value if sheets.PICTURE.fullmatch(value) else copy_image(value, self.base, self.folder)
                src = self.images[value]
                if src:
                    keep[name] = src
        if tag == "img" and "src" not in keep:
            self.out.append("<i>[" + html.escape(keep.get("alt") or "image") + ": not shown]</i>")
            return
        self.out.append(f"<{tag}" + "".join(f' {n}="{html.escape(v)}"' for n, v in keep.items()) + ">")

    def handle_endtag(self, tag):
        if tag in self.TAGS and tag not in ("br", "hr", "img"):
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        self.out.append(html.escape(data))


def copy_image(value, base, folder):
    """Copy an image of the notes next to the page and return its new address, or None. Only url() can sign one, so notes cannot make it up."""
    name = value.split(":", 2)[-1]
    if not hmac.compare_digest(value.encode("utf-8", "replace"), signed(name).encode("utf-8", "replace")):
        return None
    path = base / name
    suffix = path.suffix.lower()
    if suffix not in (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp") or not path.is_file() or path.stat().st_size > MAX_BYTES:
        return None
    new = "media/" + hashlib.sha256(str(path).encode("utf-8", "replace")).hexdigest()[:12] + suffix
    (folder / "media").mkdir(parents=True, exist_ok=True)
    if suffix == ".svg":
        try:
            svg, reason = sheets.safe_svg(path.read_text(encoding="utf-8-sig"))
        except UnicodeError:
            svg, reason = None, "it is not in UTF-8"
        if reason:
            print(f"Drawing not shown, {reason}: {path.name}")
            return None
        write(folder / new, svg)
    else:
        shutil.copyfile(path, folder / new)
    return new


def render(text, base, folder):
    global deadline
    deadline = time.monotonic() + MAX_SECONDS
    gate = Gate(base, folder)
    gate.feed(convert(text.replace("\0", "").splitlines(), base))
    gate.close()
    return "".join(gate.out)


class Handler(http.server.SimpleHTTPRequestHandler):
    """Serves only the files of the desk, under a random address, to pages of this same desk."""
    key = ""
    ALLOWED = re.compile(r"(desk\.html|now\.js|sheet\.svg|media/[0-9a-f]{12}\.[a-z]+|katex/katex\.min\.(js|css)|katex/fonts/[\w-]+\.woff2)")
    TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml",
             ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp", ".woff2": "font/woff2"}

    def allowed(self):
        """The file to send, or None."""
        if self.headers.get("Host", "").rsplit(":", 1)[0] not in ("127.0.0.1", "localhost"):
            return None
        prefix, path = f"/{self.key}/", self.path.split("?", 1)[0]
        if not self.key or not hmac.compare_digest(path[:len(prefix)].encode(), prefix.encode()):
            return None
        name = path[len(prefix):]
        if not self.ALLOWED.fullmatch(name):
            return None
        if self.headers.get("Sec-Fetch-Site", "none") not in ("none", "same-origin") and name != "desk.html":
            return None
        file, root = (Path(self.directory) / name).resolve(), Path(self.directory).resolve()
        return file if root in file.parents and file.is_file() else None

    def do_GET(self, body=True):
        file = self.allowed()
        if file is None:
            return self.send_error(404)
        for wait in (.02, .05, .1, 0):  # on Windows it fails while desk.py is replacing it
            try:
                data = file.read_bytes()
                break
            except PermissionError:
                if not wait:
                    return self.send_error(503)
                time.sleep(wait)
        self.send_response(200)
        self.send_header("Content-Type", self.TYPES.get(file.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if body:
            self.wfile.write(data)

    def do_HEAD(self):
        self.do_GET(body=False)

    def end_headers(self):
        for name, value in (("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "no-referrer"),
                            ("Cross-Origin-Resource-Policy", "same-origin"), ("Content-Security-Policy", "frame-ancestors 'none'" if self.path.split("?")[0].endswith("/desk.html") else "default-src 'none'; style-src 'unsafe-inline'; sandbox")):
            self.send_header(name, value)
        super().end_headers()

    def log_message(self, *args):
        pass


class Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # on Windows it would let two desks share a port
    daemon_threads = True


def serve(folder, port):
    handler = type("DeskHandler", (Handler,), {"key": secrets.token_urlsafe(16)})
    with Server(("127.0.0.1", port), functools.partial(handler, directory=str(folder))) as server:
        print(f"Desk: http://127.0.0.1:{server.server_port}/{handler.key}/desk.html", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def js(x):
    return json.dumps(x).replace("</", "<\\/")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dir", type=Path)
    p.add_argument("--notes", type=Path)
    p.add_argument("--sheet", type=Path)
    p.add_argument("--drawing", type=Path)
    p.add_argument("--go")
    p.add_argument("--serve", type=int, nargs="?", const=8765, metavar="PORT")
    p.add_argument("--view", choices=["board", "both", "notes"])
    a = p.parse_args(argv)
    if a.drawing and not a.sheet:
        p.error("--drawing goes with --sheet")
    page, now = a.dir / "desk.html", a.dir / "now.js"
    state = json.loads(now.read_text(encoding="utf-8")[5:-1]) if now.is_file() else {"notes": "", "sheet": ""}
    code = 0
    if a.sheet:
        svg, warnings = sheets.load(a.sheet)
        if svg is None:
            print("\n".join(warnings))
            return 1
        if a.drawing:
            drawing, problems = sheets.load(a.drawing) if a.drawing.suffix.lower() == ".svg" else (None, ["--drawing takes an .svg"])
            if drawing is None:
                print("\n".join(problems))
                return 1
            rows = sheets.size(sheets.ET.fromstring(svg))[1] / sheets.STEP
            if rows > 8.5:
                warnings.append("with a drawing above, this many rows look small: use 7 or 8 short lines")
            svg = sheets.with_drawing(svg, drawing)
        write(a.dir / "sheet.svg", svg)
        state["sheet"] = uuid.uuid4().hex[:8]
        print("\n".join(warnings) or "Sheet OK")
        code = int(bool(warnings))
    if a.notes and a.notes.suffix.lower() not in (".md", ".markdown", ".txt"):
        p.error("notes must be a Markdown file")
    if a.notes or not page.is_file():
        if a.notes and a.notes.stat().st_size > MAX_NOTES:
            p.error("the notes are over 2 MB: open one section or chapter")
        text = re.sub(r"\A---\n.*?\n---\n", "", a.notes.read_text(encoding="utf-8-sig"), flags=re.S) if a.notes else "# Your notes\n\nNo notes yet. Ask Claude to open them here."
        base = a.notes.resolve().parent if a.notes else a.dir.resolve()
        state["notes"] = uuid.uuid4().hex[:8]
        values = {"@NONCE@": secrets.token_urlsafe(16), "@DOC@": js(str(a.notes.resolve()) if a.notes else ""), "@NOTES@": js(state["notes"]), "@BODY@": render(text, base, a.dir)}
        write(page, re.sub("|".join(values), lambda m: values[m[0]], (HERE / "desk.html").read_text(encoding="utf-8")))
        shutil.copytree(HERE / "katex", a.dir / "katex", dirs_exist_ok=True)
    if a.go:
        body = page.read_text(encoding="utf-8")
        titles = [html.unescape(re.sub(r"<[^>]+>", "", t)).strip() for t in re.findall(r"<(?:h[1-4]|summary)[^>]*>(.*?)</(?:h[1-4]|summary)>", body)]
        number = re.fullmatch(r"\d+(\.\d+)*", a.go)
        if not any(re.match(r"\D*" + re.escape(a.go) + r"(?!\d|\.\d)", t) if number else a.go.lower() in t.lower() for t in titles):
            print(f"No section {a.go} in the notes; the page stays where it is.")
            code, a.go = 1, None
    # Each order has its own id, so a new one does not cancel another that the page has not read yet.
    if a.go:
        state["go"] = [uuid.uuid4().hex[:8], a.go]
    if a.view:
        state["view"] = [uuid.uuid4().hex[:8], {"board": "only-board", "both": "", "notes": "only-notes"}[a.view]]
    write(now, "DESK(" + json.dumps(state) + ")")
    print("Desk:", page.resolve().as_uri(), flush=True)
    if a.serve is not None:
        try:
            serve(a.dir.resolve(), a.serve)
        except OverflowError:
            print("The port goes from 0 to 65535. Try --serve without a number.")
            return 1
        except OSError:
            print(f"Port {a.serve} is busy: another desk may be using it. Try --serve {a.serve + 1}.")
            return 1
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (OSError, ValueError) as e:
        sys.exit(f"Could not read or write a file (text files must be UTF-8): {e}")
