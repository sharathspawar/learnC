"""YOUR CODE: map each assembly instruction to the C source line it came from.

When gcc compiles with -g, the assembly (-S) contains debug directives such as:

    .file 1 "prog.c"
    .loc 1 5 9          <- "what follows comes from file 1, line 5, column 9"
    movl  $0, %eax
    .cfi_def_cfa 7, 8   <- other directives: not instructions

map_asm_to_c(asm_text: str) -> list[dict]
    One entry per line you want to SHOW on the page, in order:
        {"text": "movl  $0, %eax", "cline": 5}
    - "cline" = the C line number from the most recent .loc for the main source file, else None
    - labels (e.g. "main:") are shown, with the current cline (or None)
    - a line ending with ":" is a LABEL, even if it starts with "." (e.g. ".LFB0:", ".L3:"): show it
    - hide pure directives (lines starting with "." that are not labels: .loc, .cfi_*, .file, .section, .globl …)
    - every real instruction must appear

TODO:
  1. Read line by line. Track the "current C line" when you meet a .loc directive.
  2. Decide for each line: directive (hide) / label (show) / instruction (show).
  3. Only follow .loc for the learner's file. .file lines give each file a number; .loc lines for other files
     (e.g. headers, inline functions) must not change the current line. (Think: when would code come from a header?)

What real gcc 15 output looks like (DWARF 5) — your parser must handle all three forms:
    .file   "prog.c"                       <- no number: just the source name, not a mapping
    .file 0 "/build/dir" "/full/path/prog.c"   <- file 0 = directory + main file (DWARF 5)
    .file 1 "/full/path/prog.c"            <- file 1, same file again
    .loc 1 7 33 discriminator 3            <- extra words after the column: ignore them
Hint: decide "is this the learner's file?" by the file NAME, not by assuming the number is always 1.
Check yourself: python3 -m unittest web/tests/test_locmap.py -v
"""
from __future__ import annotations


def map_asm_to_c(asm_text: str) -> list[dict]:
    raise NotImplementedError("map_asm_to_c() in web/locmap.py is not written yet.")
