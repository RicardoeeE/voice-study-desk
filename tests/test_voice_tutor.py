"""python -m unittest discover tests"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import xml.dom.minidom
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "voice-tutor"))
import call_log  # noqa: E402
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

    def test_board(self):
        with tempfile.TemporaryDirectory() as d:
            code, out = run(sheet.main, str(ROOT / "example" / "sheet_1.txt"), "--board", d + "/new folder")
            self.assertEqual(code, 0)
            self.assertIn("file://", out)
            self.assertEqual(sorted(p.name for p in Path(d, "new folder").iterdir()), ["board.html", "sheet.svg", "version.js"])

    def test_literal_maths_is_reported(self):
        for bad in ("$x_{n}$", "y^{2}", "$e^{x^{2}}$"):
            self.assertIn("literally", " ".join(sheet.sheet([bad] * 7)[1]), bad)

    def test_long_lines_wrap_and_control_characters_go(self):
        svg, warnings = sheet.sheet(["The memory cells stay in the body for years after the first meeting \x01 ok"] * 7)
        xml.dom.minidom.parseString(svg)
        self.assertEqual(warnings, [])
        self.assertGreaterEqual(svg.count("<text"), 7 * 3)
        self.assertEqual(sheet.wrap("a  $x$ b"), ["a  $x$ b"])

    def test_own_svg_is_checked_and_text_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            bad, good, other = Path(d, "bad.svg"), Path(d, "good.svg"), Path(d, "other.txt")
            bad.write_text("<svg><text>a & b</text></svg>", encoding="utf-8")
            good.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
            other.write_text("keep", encoding="utf-8")
            self.assertEqual(run(sheet.main, str(bad), "--board", d + "/b")[0], 1)
            self.assertFalse(Path(d, "b").exists())
            self.assertEqual(run(sheet.main, str(good), "--board", d + "/b")[0], 0)
            self.assertEqual(run(sheet.main, str(other), str(other))[0], 2)
            self.assertEqual(other.read_text(encoding="utf-8"), "keep")

    def test_script(self):
        for name in ("script_1.md", "script_2.md"):
            self.assertEqual(run(sheet.main, "--script", str(ROOT / "example" / name))[0], 0)
        rows = list(sheet.check_script("> **L1.** short\n> but y = 2\n\n> no title\n\n> **L2.** one? two?\n"))
        self.assertEqual([bool(r[2]) for r in rows], [True, True, True])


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
