"""YOUR CODE: run the C build pipeline safely and return each stage's result.

Contract (the page in static/app.js reads exactly this shape; tests/test_build.py checks it):

build(code: str) -> {
  "stages": {
    "preprocess": {"ok": bool, "text": str, "lines_in": int, "lines_out": int, "stderr": str},
    "compile":    {"ok": bool, "asm": [{"text": str, "cline": int | None}], "stderr": str},
    "assemble":   {"ok": bool, "bytes": [{"addr": str, "hex": str, "asm": str}], "stderr": str},
    "link":       {"ok": bool, "sections": {"text": int, "data": int, "bss": int}, "stderr": str},
    "run":        {"ok": bool, "stdout": str, "stderr": str, "exit_code": int | None, "timed_out": bool}
  }
}

- "asm" comes from locmap.map_asm_to_c() (also yours) applied to the compiler's assembly.
- If a stage fails, set "ok": False, put the compiler message in "stderr", and still return
  the later stages with "ok": False (the page greys them out).

TODO (in this order; run `python3 -m unittest discover -s web/tests -v` after each):
  1. Write the C source into a fresh temporary folder (deleted afterwards, even on error).
  2. Preprocess:  gcc -E               -> text, and count lines before/after (what #include added)
  3. Compile:     gcc -S -g -O0        -> assembly text -> locmap.map_asm_to_c()
  4. Assemble:    gcc -c, then objdump -d  -> address, bytes, instruction per line
  5. Link:        gcc -o prog, then `size` -> .text/.data/.bss numbers
  6. Run:         ./prog with a time limit (e.g. 2 s) and capture stdout/stderr/exit code

Safety (the reviewer will check every one):
  - never use shell=True; pass the command as a list
  - every subprocess call gets a timeout
  - limit memory/CPU of the learner's program (hint: the `resource` module + preexec_fn)
  - cap how much output you keep (a `while(1) printf(...)` must not fill the RAM)
  - use the same strict flags as CLAUDE.md §5 where they make sense (warnings are useful to show)

Hints: subprocess.run(..., capture_output=True, text=True, timeout=...), tempfile.TemporaryDirectory,
       objdump -d --no-show-raw-insn is NOT what you want (you need the bytes).
"""
from __future__ import annotations

import locmap  # noqa: F401  (you will use it in step 3)


def build(code: str) -> dict:
    raise NotImplementedError("build() in web/build.py is not written yet. See the TODO list at the top of the file.")
