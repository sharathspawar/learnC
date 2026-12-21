"""Checks for YOUR build.build(). Run: python3 -m unittest web/tests/test_build.py -v

Safe to run on any machine: no fork bombs or memory hogs here. Those belong in a VM later.
"""
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build  # noqa: E402

SAMPLES = Path(__file__).parent / "samples"
STAGES = ["preprocess", "compile", "assemble", "link", "run"]


def run(name):
    return build.build((SAMPLES / name).read_text())["stages"]


class TestContract(unittest.TestCase):
    def test_shape(self):
        s = run("hello.c")
        self.assertEqual(set(s), set(STAGES))
        self.assertTrue({"ok", "text", "lines_in", "lines_out", "stderr"} <= set(s["preprocess"]))
        self.assertTrue({"ok", "asm", "stderr"} <= set(s["compile"]))
        self.assertTrue({"ok", "bytes", "stderr"} <= set(s["assemble"]))
        self.assertTrue({"ok", "sections", "stderr"} <= set(s["link"]))
        self.assertTrue({"ok", "stdout", "stderr", "exit_code", "timed_out"} <= set(s["run"]))
        self.assertEqual(set(s["link"]["sections"]), {"text", "data", "bss"})


class TestHappyPath(unittest.TestCase):
    def test_all_stages_ok_and_output(self):
        s = run("hello.c")
        for name in STAGES:
            self.assertTrue(s[name]["ok"], f"{name} failed: {s[name].get('stderr')}")
        self.assertEqual(s["run"]["stdout"], "hello\n")
        self.assertEqual(s["run"]["exit_code"], 0)
        self.assertFalse(s["run"]["timed_out"])

    def test_include_adds_lines(self):
        pp = run("hello.c")["preprocess"]
        self.assertEqual(pp["lines_in"], 7)
        self.assertGreater(pp["lines_out"], 100, "#include <stdio.h> should paste in hundreds of lines")
        self.assertIn("printf", pp["text"])

    def test_define_and_ifdef(self):
        s = run("defines.c")
        text = s["preprocess"]["text"]
        self.assertNotIn("#define", text)
        self.assertNotIn("TIMES", text, "TIMES should be replaced by 3")
        self.assertIn("total + 100", text, "SHOW_EXTRA is defined: its line stays")
        self.assertNotIn("total = -1", text, "NOT_DEFINED is not defined: its line is dropped")
        self.assertEqual(s["run"]["exit_code"], 103, "0+1+2 + 100")

    def test_asm_rows_mapped(self):
        asm = run("defines.c")["compile"]["asm"]
        self.assertTrue(any(r["cline"] == 8 for r in asm))

    def test_bytes(self):
        rows = run("hello.c")["assemble"]["bytes"]
        self.assertTrue(rows)
        for r in rows[:5]:
            int(r["addr"], 16)
            self.assertRegex(r["hex"], r"^[0-9a-f]{2}( [0-9a-f]{2})*$")

    def test_sections(self):
        sec = run("globals.c")["link"]["sections"]
        self.assertGreater(sec["text"], 0)
        self.assertGreaterEqual(sec["data"], 4, "int counted = 42 lives in .data")
        self.assertGreaterEqual(sec["bss"], 400, "int zeroed[100] lives in .bss")


class TestFailuresAndLimits(unittest.TestCase):
    def test_compile_error_stops_later_stages(self):
        s = run("compile_error.c")
        self.assertTrue(s["preprocess"]["ok"])
        self.assertFalse(s["compile"]["ok"])
        self.assertIn("error", s["compile"]["stderr"])
        for name in ["assemble", "link", "run"]:
            self.assertFalse(s[name]["ok"], name)

    def test_infinite_loop_is_stopped(self):
        t = time.monotonic()
        r = run("forever.c")["run"]
        self.assertTrue(r["timed_out"])
        self.assertLess(time.monotonic() - t, 15, "the time limit must stop it well within 15 s")

    def test_output_is_capped(self):
        r = run("flood.c")["run"]
        self.assertLess(len(r["stdout"]), 1_000_000, "keep at most ~1 MB of output")

    def test_no_files_left_behind(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as watch:
            old = tempfile.tempdir
            tempfile.tempdir = watch  # build() must use the tempfile module, so it writes here
            try:
                run("hello.c")
            finally:
                tempfile.tempdir = old
            self.assertEqual(os.listdir(watch), [], "build() left temporary files behind")


if __name__ == "__main__":
    unittest.main()
