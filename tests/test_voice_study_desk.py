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
import sys
import tempfile
import threading
import unittest
import xml.dom.minidom
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "voice-study-desk"))
import call_log  # noqa: E402
import desk  # noqa: E402
import sheet  # noqa: E402


def run(f, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = f(list(args))
    return code, out.getvalue()


class Sheet(unittest.TestCase):
    def test_example_is_clean_and_valid_svg(self):
        for name in ("sheet_1.txt", "sheet_2.txt"):
            lines = (ROOT / "example" / name).read_text(encoding="utf-8").splitlines()
            svg, warnings = sheet.sheet(lines)
            self.assertEqual(warnings, [])
            xml.dom.minidom.parseString(svg)

    def test_second_sheet_starts_like_the_first(self):
        a, b = [(ROOT / "example" / n).read_text(encoding="utf-8").splitlines() for n in ("sheet_1.txt", "sheet_2.txt")]
        self.assertEqual(a[:-1], b[:len(a) - 1])

    def test_escapes_and_warns(self):
        svg, warnings = sheet.sheet(["a < b & c", "$x^2$", r"$\frac{1}{2}$", "$[1 2; 3 4]$", "$x", "w" * 40, "ok"])
        xml.dom.minidom.parseString(svg)
        text = " ".join(warnings)
        for part in ("line 2", "line 3", "line 4: looks like a matrix", "line 5: a $", "line 6: a formula or word may be too wide"):
            self.assertIn(part, text)
        self.assertNotIn("line 1:", text)

    def test_literal_maths_is_reported(self):
        for bad in ("$x_{n}$", "y^{2}", "$e^{x^{2}}$"):
            self.assertIn("literally", " ".join(sheet.sheet([bad] * 7)[1]), bad)

    def test_long_lines_wrap_and_control_characters_go(self):
        svg, warnings = sheet.sheet(["The memory cells stay in the body for years after the first meeting \x01 ok"] * 7)
        xml.dom.minidom.parseString(svg)
        self.assertEqual(warnings, [])
        self.assertGreaterEqual(svg.count("<text"), 7 * 3)
        self.assertEqual(sheet.wrap("a  $x$ b"), ["a  $x$ b"])

    def test_script(self):
        for name in ("script_1.md", "script_2.md"):
            self.assertEqual(run(sheet.main, "--script", str(ROOT / "example" / name))[0], 0)
        rows = list(sheet.check_script("> **L1.** short\n> but y = 2\n\n> no title\n\n> **L2.** one? two?\n"))
        self.assertEqual([bool(r[2]) for r in rows], [True, True, True])


class Desk(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name, "my desk")
        self.example = ROOT / "example"

    def state(self):
        return json.loads((self.dir / "now.js").read_text(encoding="utf-8")[5:-1])

    def run_desk(self, *args):
        return run(desk.main, str(self.dir), *map(str, args))

    def test_notes_and_sheet(self):
        code, out = self.run_desk("--sheet", self.example / "sheet_1.txt", "--notes", self.example / "notes.md", "--go", "1.2", "--view", "both")
        self.assertEqual(code, 0, out)
        self.assertIn("file://", out)
        first = self.state()
        self.assertEqual((first["go"][1], first["view"][1]), ("1.2", ""))
        page = (self.dir / "desk.html").read_text(encoding="utf-8")
        for part in ("<h3>1.2 Bernoulli</h3>", "<table>", 'class="f"', first["notes"]):
            self.assertIn(part, page)
        self.assertNotIn("@BODY@", page)
        self.assertTrue((self.dir / "katex/katex.min.js").is_file())
        self.run_desk("--sheet", self.example / "sheet_2.txt")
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

    def test_serve_only_answers_this_computer(self):
        self.run_desk("--sheet", self.example / "sheet_1.txt")
        handler = functools.partial(desk.Handler, directory=str(self.dir))
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            for path, host, status in (("/desk.html", "127.0.0.1", 200), ("/now.js", "localhost:1", 200), ("/desk.html", "evil.example", 403), ("/media/", "localhost", 404),
                                       ("/../bad.txt", "localhost", 404)):
                con = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                con.request("GET", path, headers={"Host": host})
                self.assertEqual(con.getresponse().status, status, (path, host))
                con.close()
            server.shutdown()

    def test_unknown_section_is_reported(self):
        code, out = self.run_desk("--notes", self.example / "notes.md", "--go", "9.9")
        self.assertEqual((code, self.state().get("go")), (1, None))
        self.assertIn("No section 9.9", out)

    def test_works_without_notes(self):
        self.assertEqual(self.run_desk("--sheet", self.example / "sheet_1.txt")[0], 0)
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
