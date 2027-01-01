"""python -m unittest discover tests"""
import contextlib
import functools
import html.parser
import http.client
import http.server
import io
import json
import os
import re
import shlex
import sys
import tempfile
import threading
import time
import unittest
import xml.dom.minidom
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "voice-study-desk"))
import call_log  # noqa: E402
import desk  # noqa: E402
import sheet  # noqa: E402


def why_not(source):
    return sheet.safe_svg(source)[1]


def run(f, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = f(list(args))
    return code, out.getvalue()


class Demo(unittest.TestCase):
    def test_the_demo_command_in_the_skill_works(self):
        skill = ROOT / "skills" / "voice-study-desk"
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        example = skill / re.search(r"`<example>` = `<skill>/([^`]+)`", text)[1]
        command = re.search(r"`python '<skill>/desk\.py' (voice-study/demo [^`]+)`", text)[1]
        with tempfile.TemporaryDirectory() as tmp:
            args = [a.replace("<example>", str(example)) for a in shlex.split(command)]
            args[0] = str(Path(tmp) / args[0])
            code, out = run(desk.main, *args)
            self.assertEqual(code, 0, out)
            self.assertTrue((Path(args[0]) / "sheet.svg").is_file())


class Sheet(unittest.TestCase):
    def test_example_is_clean_and_valid_svg(self):
        for name in ("sheet.txt", "sheet_solution.txt"):
            lines = (ROOT / "examples/differential-equations" / name).read_text(encoding="utf-8").splitlines()
            svg, warnings = sheet.sheet(lines)
            self.assertEqual(warnings, [])
            xml.dom.minidom.parseString(svg)

    def test_second_sheet_starts_like_the_first(self):
        a, b = [(ROOT / "examples/differential-equations" / n).read_text(encoding="utf-8").splitlines() for n in ("sheet.txt", "sheet_solution.txt")]
        self.assertEqual(a[:-1], b[:len(a) - 1])

    def test_escapes_and_warns(self):
        svg, warnings = sheet.sheet(["a < b & c", "$x^2$", r"$\frac{1}{2}$", "$[1 2; 3 4]$", "$x", "w" * 40, "ok"])
        xml.dom.minidom.parseString(svg)
        text = " ".join(warnings)
        for part in ("line 2", "line 3", "line 4: looks like a matrix", "line 5: a $", "line 6: a formula or word may be too wide"):
            self.assertIn(part, text)
        self.assertNotIn("line 1:", text)

    def test_literal_maths_is_reported(self):
        for bad in ("$x_{n}$", "y^{2}", "$e^{x^{2}}$", "$V_1$", r"$p\,V$"):
            self.assertIn("literally", " ".join(sheet.sheet([bad] * 7)[1]), bad)

    def test_long_lines_wrap_and_control_characters_go(self):
        svg, warnings = sheet.sheet(["The memory cells stay in the body for years after the first meeting \x01 ok"] * 7)
        xml.dom.minidom.parseString(svg)
        self.assertEqual(warnings, [])
        self.assertGreaterEqual(svg.count("<text"), 7 * 3)
        self.assertEqual(sheet.wrap("a  $x$ b"), ["a  $x$ b"])

    def test_script(self):
        for name in ("script.md", "script_solution.md"):
            self.assertEqual(run(sheet.main, "--script", str(ROOT / "examples/differential-equations" / name))[0], 0)
        rows = list(sheet.check_script("> **L1.** short\n> but y = 2\n\n> no title\n\n> **L2.** one? two?\n"))
        self.assertEqual([bool(r[2]) for r in rows], [True, True, True])


class Desk(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name, "my desk")
        self.example = ROOT / "examples/differential-equations"

    def state(self):
        return json.loads((self.dir / "now.js").read_text(encoding="utf-8")[5:-1])

    def run_desk(self, *args):
        return run(desk.main, str(self.dir), *map(str, args))

    def test_notes_and_sheet(self):
        code, out = self.run_desk("--sheet", self.example / "sheet.txt", "--notes", self.example / "notes.md", "--go", "1.2", "--view", "both")
        self.assertEqual(code, 0, out)
        self.assertIn("file://", out)
        first = self.state()
        self.assertEqual((first["go"][1], first["view"][1]), ("1.2", ""))
        page = (self.dir / "desk.html").read_text(encoding="utf-8")
        for part in ("<h3>1.2 Bernoulli</h3>", "<table>", 'class="f"', first["notes"]):
            self.assertIn(part, page)
        self.assertNotIn("@BODY@", page)
        self.assertTrue((self.dir / "katex/katex.min.js").is_file())
        self.run_desk("--sheet", self.example / "sheet_solution.txt")
        second = self.state()
        self.assertEqual([first[k] for k in ("notes", "go", "view")], [second[k] for k in ("notes", "go", "view")])
        self.assertNotEqual(first["sheet"], second["sheet"])

    def test_images_are_copied_and_remote_ones_are_not_fetched(self):
        base = self.dir.parent
        for name in ("a b.png", "c (1).png", "d e.png", "ñ.png"):
            (base / name).write_bytes(b"x")
        (base / "secret.txt").write_text("x", encoding="utf-8")
        (base / "n.md").write_text('![i](a%20b.png) ![i](<c (1).png>)\n\n![i](d e.png)\n\n<img src="ñ.png">\n\n![s](secret.txt)\n', encoding="utf-8")
        self.run_desk("--notes", base / "n.md")
        self.assertEqual(len(list((self.dir / "media").iterdir())), 4)
        self.assertNotIn("file:///", (self.dir / "desk.html").read_text(encoding="utf-8").split("<article>")[1].split("</article>")[0])

    def test_serve_is_private(self):
        self.run_desk("--sheet", self.example / "sheet.txt")
        (self.dir / "private.md").write_text("x", encoding="utf-8")
        handler = type("H", (desk.Handler,), {"key": "k3y"})
        with desk.Server(("127.0.0.1", 0), functools.partial(handler, directory=str(self.dir))) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            cross = {"Sec-Fetch-Site": "cross-site"}
            for path, headers, status in (
                    ("/k3y/desk.html", {}, 200), ("/k3y/now.js?1", {}, 200), ("/k3y/sheet.svg", {}, 200), ("/k3y/katex/katex.min.js", {}, 200),
                    ("/desk.html", {}, 404), ("/wrong/desk.html", {}, 404), ("//desk.html", {}, 404), ("/k3y/", {}, 404), ("/k3y/private.md", {}, 404), ("/k3y/media/", {}, 404),
                    ("/k3y/../k3y/desk.html", {}, 404), ("/k3y/media/..%2fdesk.html", {}, 404), ("/k3y/desk.html", {"Host": "evil.example"}, 404), ("/k3y/desk.html", {"Host": "localhost.evil.example"}, 404), ("/k3y/now.js", cross, 404)):
                con = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                con.request("GET", path, headers={"Host": "localhost", **headers})
                answer = con.getresponse()
                answer.read()
                self.assertEqual(answer.status, status, (path, headers))
                self.assertIsNone(answer.getheader("Access-Control-Allow-Origin"))
                if status == 200:
                    self.assertEqual(answer.getheader("Content-Security-Policy") == "frame-ancestors 'none'", path.endswith("/desk.html"), path)
                con.close()
            server.shutdown()

    def test_serve_uses_a_new_address_each_time(self):
        keys = []
        with mock.patch.object(desk, "Server", side_effect=lambda address, handler: keys.append((address[0], handler.func.key)) or self.skip_serving()):
            for _ in range(2):
                with self.assertRaises(KeyError):
                    desk.serve(self.dir, 0)
        self.assertEqual({a for a, _ in keys}, {"127.0.0.1"})
        self.assertEqual(len({k for _, k in keys}), 2)
        self.assertTrue(all(len(k) > 20 for _, k in keys))

    def skip_serving(self):
        raise KeyError

    def test_views_and_limits(self):
        for view, shown in (("board", "only-board"), ("both", ""), ("notes", "only-notes")):
            self.run_desk("--view", view)
            self.assertEqual(json.loads((self.dir / "now.js").read_text(encoding="utf-8")[5:-1])["view"][1], shown)
        (self.dir.parent / "big.md").write_text("x" * (desk.MAX_NOTES + 1), encoding="utf-8")
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            run(desk.main, str(self.dir), "--notes", str(self.dir.parent / "big.md"))
        for n in (0, 100):
            (self.dir.parent / "lines.txt").write_text("a\n" * n, encoding="utf-8")
            self.assertIsNone(sheet.load(self.dir.parent / "lines.txt")[0])

    def test_every_script_needs_the_key(self):
        self.run_desk("--notes", self.example / "notes.md")
        page = (self.dir / "desk.html").read_text(encoding="utf-8")
        key = re.search(r"script-src 'nonce-([\w-]{20,})'", page)[1]
        self.assertEqual(len(re.findall(r"<script\b", page)), page.count(f'<script nonce="{key}"'))
        self.assertIn("default-src 'none'", page)
        self.assertNotIn("unsafe", page)
        self.run_desk("--notes", self.example / "notes.md")
        self.assertNotIn(key, (self.dir / "desk.html").read_text(encoding="utf-8"))

    def test_drawings_with_active_content_are_rejected(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">%s</svg>'
        for bad in ("<script>a</script>", '<rect onload="a"/>', "<foreignObject/>", '<image href="http://x/a.png"/>', '<image xlink:href="//x/a.png"/>', '<a href="#x"/>',
                    "<style>@import 'x';</style>", "<style>*{fill:url(//x/a)}</style>", '<rect style="fill:url( http://x )"/>', "<style>@im\\port 'x'</style>",
                    '<animate attributeName="href"/>', '<h:div xmlns:h="http://www.w3.org/1999/xhtml"/>', '<use href="data:image/svg+xml,x"/>'):
            self.assertIsNotNone(why_not(svg % bad), bad)
        self.assertIsNotNone(why_not('<!DOCTYPE svg [<!ENTITY a "b">]>' + svg % "&a;"))
        for good in ('<rect fill="url(#g)"/>', '<use xlink:href="#g"/>', "<style>text{font-size:20px}</style>", '<text style="fill:#333">a</text>'):
            self.assertIsNone(why_not(svg % good), good)
        self.assertIsNone(why_not(sheet.sheet(["a $x^{2}$"] * 7)[0]))

    def test_styles_of_a_drawing_stay_in_it(self):
        css = "/* a */ text, .a:is(.b, .c) &gt; circle{fill:red} *{opacity:0} [x='}text{fill:red}']{fill:red} text{fill:blue"
        drawing = f'<svg xmlns="http://www.w3.org/2000/svg" class="a" viewBox="0 0 9 9"><style>{css}</style></svg>'
        root = sheet.ET.fromstring(sheet.with_drawing(sheet.sheet(["one"])[0], sheet.safe_svg(drawing)[0]))
        style = root.find(f".//{sheet.SVG}style").text
        inside = ":where(.drawing, .drawing *)"
        self.assertIn(f"text{inside}, .a:is(.b, .c) > circle{inside} {{fill:red}}", style)
        for rule in style.splitlines():
            self.assertTrue(rule.split(" {")[0].endswith(inside), rule)
        self.assertEqual([e.get("class") for e in root if e.tag.endswith("svg")], ["a drawing", None])
        self.assertEqual(sheet.only_inside("""[a="b c"] :root{x:y} [a="]{x:y}"""), f"""[a="b c"] .drawing{inside} {{x:y}}""")

    def test_drawings_are_rebuilt(self):
        ns = 'xmlns="http://www.w3.org/2000/svg"'
        svg, reason = sheet.safe_svg(f'<?xml version="1.0" encoding="GBK"?><svg {ns}><title><![CDATA[\u4e2d]]><!--]]><script>a</script>--></title></svg>')
        self.assertIsNone(reason)
        self.assertNotIn("script", svg)
        self.assertNotIn("<?xml", svg)
        self.assertIsNone(why_not(f'<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN"\n "http://www.w3.org/x.dtd"><svg {ns}><g/></svg>'))
        self.assertIsNotNone(why_not(f'<svg {ns}>' + '<g>' * 20000 + '</g>' * 20000 + '</svg>'))
        for bad in (r'<rect style="fill:\\75 rl(http://x)"/>', '<style><g/>@import "http://x";</style>', "<style>a{background:image-set('http://x' 1x)}</style>",
                    r'<style>@\\69mport "http://x"</style>', '<rect fill="url(//x/a)"/>', '<use href="http://x#a"/>', '<style>a{b:src("x")}</style>',
                    '<x:include xmlns:x="http://www.w3.org/2001/XInclude" href="a"/>', '<feImage href="http://x"/>'):
            self.assertIsNotNone(why_not(f"<svg {ns}>{bad}</svg>"), bad)

    def test_last_gate(self):
        """Even if convert() let anything through, the page body only has what the gate writes."""
        raw = ('<script>a</script><img src="file:////evil/x.png"><img src="//evil/x.png"><img src="file://evil/x.png"><svg onload=a><p onclick=a class="x" style="a">t</p>'
               '<a href="javascript:a">b</a><a href="file:///C:/x">c</a><iframe src=x></iframe><p id="notes">d</p><base href="http://evil"><meta http-equiv=refresh>')
        with mock.patch.object(desk, "convert", return_value=raw), mock.patch.object(Path, "is_file", side_effect=AssertionError("looked at")):
            out = desk.render("x", self.dir, self.dir)
        self.assertEqual(out, "a<i>[image: not shown]</i><i>[image: not shown]</i><i>[image: not shown]</i><p>t</p><a>b</a><a>c</a><p>d</p>")

    def test_hostile_notes_contact_nobody(self):
        seen = []
        real = Path.is_file
        with mock.patch.object(Path, "is_file", lambda p: seen.append(str(p)) or real(p)), mock.patch.object(Path, "exists", lambda p: seen.append(str(p)) or False):
            for text in ('src="file:////evil/share/x.png"', '<img alt="src=//evil/zz/x.png data-pwn=1 "> <img title="\0 0 \0">', "`\0 0 \0`", r"\0 9 \0", 'src="file://["',
                         "9" * 5000 + ". a", "![](a%00.png)", "![](file://evil/a.png)", "![](/%5cevil/a.png)", '![<img alt="src=file:///%3F%3F/UNC/evil/s/a.png ">](x.png)', "![](%5C%3F%3F%5CUNC%5Cevil%5Ca.png)", '<img src="\\??\\UNC\\evil\\a.png">',
                         "![](C:/x/evil.png)", "![](x.png:evil)", "![`x`](a.png)", "![](image:" + "0" * 64 + ":evil.png)", "![](%5C%5Cevil%5Ca.png)", r'<img src="\\\\?\\UNC\\evil\\a.png">'):
                out = desk.render(text, self.dir, self.dir)
                self.assertNotRegex(out, r'<[^>]*(evil|pwn)[^>]*>', text)
        self.assertFalse([p for p in seen if not p.startswith(str(self.dir))], seen)

    def test_big_images_are_not_shown(self):
        self.dir.mkdir(parents=True)
        (self.dir / "ok.png").write_bytes(b"x" * 3)
        (self.dir / "big.png").write_bytes(b"x" * 4)
        with mock.patch.object(desk, "MAX_BYTES", 3):
            out = desk.render("![a](ok.png) ![b](big.png)", self.dir, self.dir)
        self.assertEqual((out.count("<img"), "[b: not shown]" in out), (1, True))

    def test_a_file_that_is_not_utf8_is_named(self):
        bad = self.dir.parent / "notes.md"
        bad.write_bytes(bytes([0xF1]))
        for f, args in ((desk.main, (str(self.dir), "--notes", str(bad))), (desk.main, (str(self.dir), "--sheet", str(bad))),
                        (sheet.main, ("--script", str(bad)))):
            with self.assertRaisesRegex(UnicodeError, "notes.md is not in UTF-8: open it and save it as UTF-8"):
                run(f, *args)

    def test_bad_drawings_do_not_stop_it(self):
        self.dir.mkdir(parents=True)
        (self.dir / "latin.svg").write_bytes("<svg>\u00f1</svg>".encode("latin-1"))
        (self.dir / "ok.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            out = desk.render("![a](latin.svg) ![b](ok.svg)", self.dir, self.dir)
        self.assertIn("[a: not shown]", out)
        self.assertRegex(out, r'<img alt="b" src="media/[0-9a-f]{12}\.svg">')

    def test_images_are_read_once(self):
        self.dir.mkdir(parents=True)
        (self.dir / "a.png").write_bytes(b"x")
        with mock.patch.object(desk, "copy_image", wraps=desk.copy_image) as copy:
            out = desk.render("![a](a.png)\n\n" * 200 + "![b](" + "n" * 300 + ".png)", self.dir, self.dir)
        self.assertEqual((copy.call_count, out.count("<img")), (2, 200))  # a.png and the refused one

    def test_notes_cannot_hang_it(self):
        start = time.monotonic()
        for text in (">" * 5000, "[" * 5000, "![" * 5000, "**" * 5000, "a|b\n" + "-" * 5000 + "!", "<img " + "a=" * 5000, "$a " * 5000, "\n".join(" " * i + "- a" for i in range(500)), "[" * 60000, "**a " * 20000, "\n".join(["[[" * 2400] * 40),
                     "\n".join(["**a " * 1200] * 40), "\n".join(["`" * k + "a" for k in range(1, 90)]), "|x\n" + " " * 100000 + "x|", "\n\n".join(["\\(" * 2400] * 60)):
            desk.render(text, self.dir, self.dir)
        self.assertLess(time.monotonic() - start, 20)

    def test_every_example_works(self):
        for folder in sorted(p for p in self.example.parent.iterdir() if p.is_dir()):
            code, out = self.run_desk("--sheet", folder / "sheet.txt", *(["--drawing", folder / "drawing.svg"] if (folder / "drawing.svg").exists() else []), "--notes", folder / "notes.md", "--view", "both")
            self.assertEqual(code, 0, (folder.name, out))
            svg = (self.dir / "sheet.svg").read_text(encoding="utf-8")
            self.assertIsNone(why_not(svg), folder.name)
            self.assertEqual(xml.dom.minidom.parseString(svg).documentElement.getAttribute("width"), "620")

    def test_numbers_are_not_repeated_and_long_sheets_with_a_drawing_warn(self):
        self.assertIn(">Start: 5. ok<", sheet.sheet(["1. Start: 5. ok"] + ["a"] * 6)[0])
        self.assertIn(">3. is not its number<", sheet.sheet(["3. is not its number"] + ["a"] * 6)[0])
        long = self.dir.parent / "long.txt"
        long.write_text("\n".join(["a line that is long enough to need a second row, for sure"] * 8), encoding="utf-8")
        code, out = self.run_desk("--sheet", long, "--drawing", self.example.parent / "circuits/drawing.svg")
        self.assertEqual(code, 1)
        self.assertIn("look small", out)
        self.assertIn("a long line takes two rows", out)

    def test_a_bad_drawing_is_not_shown(self):
        bad = self.dir.parent / "bad.svg"
        bad.write_text('<svg xmlns="http://www.w3.org/2000/svg"><script>a</script></svg>', encoding="utf-8")
        self.assertEqual(self.run_desk("--sheet", self.example / "sheet.txt", "--drawing", bad)[0], 1)
        self.assertFalse((self.dir / "sheet.svg").exists())

    def test_unknown_section_is_reported(self):
        code, out = self.run_desk("--notes", self.example / "notes.md", "--go", "9.9")
        self.assertEqual((code, self.state().get("go")), (1, None))
        self.assertIn("No section 9.9", out)

    def test_works_without_notes(self):
        self.assertEqual(self.run_desk("--sheet", self.example / "sheet.txt")[0], 0)
        self.assertIn("No notes yet", (self.dir / "desk.html").read_text(encoding="utf-8"))

    def test_bad_svg_is_not_shown(self):
        bad = self.dir.parent / "bad.svg"
        bad.write_text("<svg><text>a & b</text></svg>", encoding="utf-8")
        self.assertEqual(self.run_desk("--sheet", bad)[0], 1)
        self.assertFalse((self.dir / "sheet.svg").exists())

    def test_sections_by_number_or_title(self):
        notes = self.dir.parent / "n.md"
        notes.write_text("---\ntag: x\n---\n# Chapter 3\n\n## 2.1. Heat\n\n## Second *law*\n\n## 12.10 End\n", encoding="utf-8")
        for go, code in (("3", 0), ("2.1", 0), ("second law", 0), ("2.10", 1), ("12.1", 1), ("third", 1)):
            self.assertEqual(self.run_desk("--notes", notes, "--go", go)[0], code, go)
        self.assertNotIn("tag: x", (self.dir / "desk.html").read_text(encoding="utf-8"))

    def test_real_notes_lose_nothing(self):
        show = lambda text: desk.render(text, self.dir, self.dir)
        f = lambda x: f'<div class="f">{x}</div>'
        for text, wanted in (
                ("If a<b and c>d then", "<p>If a&lt;b and c&gt;d then</p>"),
                ("<b>x</b> <i>y</i>", "<p><b>x</b> <i>y</i></p>"),
                ("$$\nx\n$$.\n\n## Next", f("\nx\n") + "\n<p>.</p>\n<h2>Next</h2>"),
                ("So $$\nx\n$$\n## Next", "<p>So</p>\n" + f("\nx\n") + "\n<h2>Next</h2>"),
                ("- $$\n  x\n  $$\n- y", "<ul><li>" + f("\nx\n") + "</li><li>y</li></ul>"),
                ("$$\nopen\n\n## Next", "<p>$$ open</p>\n<h2>Next</h2>"),
                ("\\[x\\] and \\[y\\]", f("x") + '\n<p>and <span class="m">y</span></p>'),
                ("\\[x\\]\n\ny", f("x") + "\n<p>y</p>"),
                ("> [!note] A **b**", "<blockquote><p><b>A b</b></p></blockquote>"),
                ('[a](https://e.com "T")', '<p><a href="https://e.com">a</a></p>'),
                ("```\na $$\n```", "<pre>a $$</pre>")):
            self.assertEqual(show(text), wanted, text)
        table = show("| a | b |\n|---|---|\n| $|x|$ | $5 |\n| $5 | $6 |")
        self.assertEqual(re.findall("<td>(.*?)</td>", table), ['<span class="m">|x|</span>', "$5", "$5", "$6"])

    def test_common_markdown(self):
        for text, part in (("_a_ and __b__", "<i>a</i> and <b>b</b>"), ("~~a~~ ==b==", "<s>a</s> <mark>b</mark>"), ("snake_case_name", "snake_case_name"),
                           (r"\(x^2\)", '<span class="m">x^2</span>'), ("[[Heat|see heat]]", "see heat"), ("costs \\$5 and \\$6", "costs $5 and $6"),
                           ("> [!tip] Look", "<b>Look</b>"), ("\\[\nx\n\\]", 'class="f"'), ("$a_1$ and $b_1$", '<span class="m">a_1</span>')):
            self.assertIn(part, desk.convert(text.split("\n"), self.dir), text)

    def test_a_busy_port_is_reported(self):
        with desk.Server(("127.0.0.1", 0), desk.Handler) as server:
            self.assertEqual(self.run_desk("--serve", server.server_port)[0], 1)

    def test_other_computers_are_never_contacted(self):
        with mock.patch.object(Path, "exists", side_effect=AssertionError("looked at")):
            for bad in ("![a](//evil.example/x.png)", r"![a](\\\\evil\\x.png)", "![a](%2F%2Fevil/x.png)", '<img src="/&#47;evil/x.png">', r"![a](/\\evil/x.png)"):
                self.assertNotIn("evil", re.sub(r'alt="[^"]*"', "", desk.convert([bad], self.dir)), bad)

    def test_notes_cannot_run_scripts(self):
        for bad in ('<img src="x"onerror="alert(1)">', "<img src=x onerror=alert(1)>", '<a href="java&#115;cript:alert(1)">', "<details ontoggle='alert(1)' open>",
                    '![x" onerror="alert(1)](a.png)', '[a](java&#115;cript:alert(1))', '<b style="x" onclick="alert(1)">'):
            found = []
            parser = html.parser.HTMLParser()
            parser.handle_starttag = lambda tag, attrs: found.append((tag, dict(attrs)))
            parser.feed(desk.convert([bad], self.dir))
            for tag, attrs in found:
                self.assertLessEqual(set(attrs), {"id", "alt", "title", "width", "href", "src", "open"}, bad)
                self.assertNotRegex(attrs.get("href") or "", r"(?i)^\s*(java|vb|data)", bad)
        body = desk.convert(["<script>alert(1)</script>", '<img src="x.png" onerror="alert(1)">', "[a](javascript:alert(1))", "a < b"], self.dir)
        self.assertNotIn("<script", body)
        self.assertNotIn("onerror", body)
        self.assertNotIn('href="javascript', body)
        self.assertIn("a &lt; b", body)


class Repository(unittest.TestCase):
    def test_links_between_files_work(self):
        for page in [*ROOT.glob("*.md"), *ROOT.glob("docs/*.md"), *ROOT.glob("examples/**/README.md")]:
            text = page.read_text(encoding="utf-8")
            for link in re.findall(r'\]\(([^)\s]+)\)|(?:src|href)="([^"]+)"', text):
                target = (link[0] or link[1]).split("#")[0]
                if target and not target.startswith("http"):
                    self.assertTrue((page.parent / target).exists(), f"{page.name}: {target}")


class CallLog(unittest.TestCase):
    def test_calls(self):
        def line(t, who, text):
            return json.dumps({"subtype": "voice_call_talk", "timestamp": t, "content": f"<x>\n{who} (voice): {text}"})
        rows = [line("2026-01-01T10:00:00Z", "User", "hi"), line("2026-01-01T10:00:05Z", "Claude", "one two three"),
                "not json voice_call_talk", '{"subtype": "voice_call_talk"}',
                line("2026-01-01T11:00:00Z", "User", "again"), line("2026-01-01T11:02:00Z", "Claude", "second\ncall")]
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": d}):
            p = Path(d, "projects", "x", "abcdef12.jsonl")
            p.parent.mkdir(parents=True)
            p.write_text("\n".join(rows), encoding="utf-8")
            self.assertEqual(run(call_log.main, "--all")[1].count("abcdef12"), 2)
            code, out = run(call_log.main, "--last", "abcdef12")
            self.assertEqual(code, 0)
            self.assertIn("2 min", out)
            self.assertIn("second\ncall", out)
            self.assertNotIn("one two three", out)
            self.assertEqual(run(call_log.main, "--last", "zzzzzz")[0], 1)
            p.with_name("abcdef99.jsonl").write_text("", encoding="utf-8")
            self.assertIn("Several", run(call_log.main, "--last", "abcdef")[1])
            self.assertEqual(run(call_log.main, "--last", "*")[0], 1)


if __name__ == "__main__":
    unittest.main()
