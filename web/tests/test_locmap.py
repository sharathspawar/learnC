"""Checks for YOUR locmap.map_asm_to_c(). Run: python3 -m unittest web/tests/test_locmap.py -v"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import locmap  # noqa: E402

# Hand-written assembly in the shape gcc -S -g produces (x86-64), small enough to reason about.
FIXTURE = """\
\t.file\t"prog.c"
\t.text
\t.globl\tmain
\t.type\tmain, @function
main:
.LFB0:
\t.file 1 "prog.c"
\t.loc 1 4 1
\t.cfi_startproc
\tpushq\t%rbp
\t.cfi_def_cfa_offset 16
\tmovq\t%rsp, %rbp
\t.loc 1 5 9
\tmovl\t$3, -4(%rbp)
\t.file 2 "/usr/include/stdio.h"
\t.loc 2 99 1
\t.loc 1 6 12
\tmovl\t-4(%rbp), %eax
\t.loc 1 7 1
\tpopq\t%rbp
\t.cfi_def_cfa 7, 8
\tret
\t.cfi_endproc
"""

EXPECTED = [
    {"text": "main:", "cline": None},
    {"text": ".LFB0:", "cline": None},
    {"text": "pushq %rbp", "cline": 4},
    {"text": "movq %rsp, %rbp", "cline": 4},
    {"text": "movl $3, -4(%rbp)", "cline": 5},
    {"text": "movl -4(%rbp), %eax", "cline": 6},
    {"text": "popq %rbp", "cline": 7},
    {"text": "ret", "cline": 7},
]


def norm(rows):
    """Compare ignoring whitespace differences (tabs vs spaces) in the text."""
    return [{"text": " ".join(r["text"].split()), "cline": r["cline"]} for r in rows]


class TestFixture(unittest.TestCase):
    def test_returns_list_of_dicts(self):
        rows = locmap.map_asm_to_c(FIXTURE)
        self.assertIsInstance(rows, list)
        for r in rows:
            self.assertEqual(set(r), {"text", "cline"}, r)

    def test_maps_each_instruction_to_its_c_line(self):
        self.assertEqual(norm(locmap.map_asm_to_c(FIXTURE)), EXPECTED)

    def test_directives_are_hidden(self):
        for r in locmap.map_asm_to_c(FIXTURE):
            self.assertFalse(r["text"].strip().startswith("."+"loc"), r)
            self.assertFalse(r["text"].strip().startswith(".cfi"), r)

    def test_header_loc_does_not_change_current_line(self):
        rows = norm(locmap.map_asm_to_c(FIXTURE))
        self.assertNotIn(99, [r["cline"] for r in rows], "a .loc for file 2 (a header) must not be used")

    def test_empty_input(self):
        self.assertEqual(locmap.map_asm_to_c(""), [])


@unittest.skipUnless(shutil.which("gcc"), "gcc not installed")
class TestRealGcc(unittest.TestCase):
    """Property checks on real compiler output (exact text differs per gcc version, so no exact match)."""

    def asm_for(self, name):
        src = Path(__file__).parent / "samples" / name
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "prog.s"
            subprocess.run(["gcc", "-S", "-g", "-O0", str(src), "-o", str(out)], check=True, timeout=20)
            return out.read_text(), src.read_text().count("\n")

    def test_lines_are_in_range_and_cover_the_body(self):
        asm, n_lines = self.asm_for("defines.c")
        rows = locmap.map_asm_to_c(asm)
        clines = {r["cline"] for r in rows if r["cline"] is not None}
        self.assertTrue(clines, "no instruction was mapped to a C line")
        self.assertTrue(all(1 <= c <= n_lines for c in clines), clines)
        self.assertIn(8, clines, "the loop body (line 8) must produce instructions")
        self.assertIn(11, clines, "line 11 is inside #ifdef SHOW_EXTRA, which is defined")
        self.assertNotIn(14, clines, "line 14 is inside #ifdef NOT_DEFINED: no code for it")

    def test_no_directive_rows(self):
        asm, _ = self.asm_for("hello.c")
        for r in locmap.map_asm_to_c(asm):
            t = r["text"].strip()
            self.assertTrue(t.endswith(":") or not t.startswith("."), f"directive shown: {t}")


if __name__ == "__main__":
    unittest.main()
