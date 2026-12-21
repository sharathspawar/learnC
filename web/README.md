# learnC local IDE — type C, watch it become machine code

Local only: a page in your browser, compiled by **your** gcc on **this** computer. Nothing leaves the machine.
First slice of the PRD in [`../docs/PRD-learnC-web.md`](../docs/PRD-learnC-web.md) (option B, local helper).

```
browser page (static/)  ──POST /build {code}──►  server.py  ──►  build.build(code)   ← YOU write
   editor + 5 panels    ◄──── JSON stages ─────              └──► locmap.map_asm_to_c ← YOU write
```

## Run it

```sh
python3 web/server.py
```
Open the exact URL it prints (it contains a token). Until you write the two functions, the page says
**"Your turn: …"** at the top right. That's expected.

## Who wrote what

| File | Owner | What |
|---|---|---|
| `static/index.html`, `static/style.css`, `static/app.js` | scaffold | editor, pipeline strip, 5 panels, colour-linking C lines ↔ assembly |
| `server.py` | scaffold | serves the page; token + origin check; passes code to `build.build()` |
| `tests/` | scaffold | the checks your code must pass |
| **`locmap.py`** | **you** | map each assembly instruction to its C line using `.loc` (do this first, it's smaller) |
| **`build.py`** | **you** | run preprocess → compile → assemble → link → run safely, return the JSON shape in its docstring |

Rules (same as the rest of the repo, [`../CLAUDE.md`](../CLAUDE.md)): you write both files from the TODO lists in
their docstrings. The agent gives hints (one level at a time) and reviews; it never writes them.

## Check your work

```sh
python3 -m unittest web/tests/test_locmap.py -v     # locmap first
python3 -m unittest web/tests/test_build.py -v      # then build
python3 -m unittest discover -s web/tests -v        # everything (18 tests)
```
All 18 fail on the empty stubs. They were checked against a private reference so they can all pass.
`test_build.py` is safe to run anywhere (no fork bombs or memory hogs; those go in a VM later).

## Safety

`server.py` (done): listens on 127.0.0.1 only, random token per start, refuses other websites (Origin check),
64 KB request limit.
`build.py` (yours): no `shell=True`, a timeout on every command, CPU/memory limits on the learner's program,
output capped, temp folder always deleted. The reviewer checks each of these.

## What you'll learn by writing your two parts

- **locmap:** how the compiler records which C line made which instruction (`.file`, `.loc`, DWARF debug info),
  the same mechanism `gdb` and Compiler Explorer use.
- **build:** the four stages of building C (`gcc -E`, `-S`, `-c`, link), sections (`.text/.data/.bss`), reading
  `objdump`, and how to run untrusted code safely (`subprocess`, timeouts, `resource` limits).

## Next (not in this slice)

Step-through with registers changing (drive `gdb`), the ARM Cortex-M target, and animations: see the PRD phases.
