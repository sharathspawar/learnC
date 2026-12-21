# Phase 0 — C from Zero

Start here. No hardware needed: everything runs on the laptop.
Each lesson teaches one idea from first principles, compares it with Python, and says why it matters on a microcontroller.
This is **step 1** of the top-down path in [`../README.md`](../README.md). After lesson 0.13, continue with
**step 2, Linux application C**, in [`../linux-app/README.md`](../linux-app/README.md).
(Side track: microcontrollers in [`../baremetal/README.md`](../baremetal/README.md).)

## How a lesson works

1. Say **`lesson`** — the tutor opens the next unchecked lesson below.
2. **Mental model** — a short explanation of what is really happening (compiler, memory, CPU).
3. **Predict the output** — answer each question *before* running anything. Wrong guesses are the point: they show exactly what to learn.
4. **You write the code** — every lesson folder has a `.c` file with only `// TODO:` comments. You write all of it.
5. **`check`** — runs the lesson's `check.sh`: strict build (`-Werror` + sanitizers), expected output, notes filled in.
6. **`review`** — line-by-line feedback, never corrected code.
7. **`quiz`** — 3 questions. Then **`done`** ticks the box below.
8. Every few lessons: **`sabotage`** — find planted bugs with GDB or AddressSanitizer.

Stuck? Say **`hint`**. You get one level at a time: a question → the exact line and rule → the fix in plain English. Never the code.

There is no schedule. Move on when you pass, not before.

## Lessons

| ✓ | # | Lesson | Folder | Why it matters on a microcontroller |
|---|---|---|---|---|
| [ ] | 0.1 | How C becomes a program: preprocess, compile, assemble, link, run | [`l01-how-c-becomes-a-program`](l01-how-c-becomes-a-program/) | Firmware is a binary you flash, not a script |
| [ ] | 0.2 | Variables, types and bytes: `sizeof`, `int` vs `int8_t` / `uint32_t` | `l02-types-and-bytes` | Registers have exact bit widths |
| [ ] | 0.3 | Integer math: overflow, division, signed vs unsigned | `l03-integer-math` | The most common silent firmware bug |
| [ ] | 0.4 | Control flow: `if`, loops, `switch` | `l04-control-flow` | State machines later |
| [ ] | 0.5 | Functions, scope, the stack, pass-by-value | `l05-functions-and-the-stack` | Small RAM, stack overflows |
| [ ] | 0.6 | Arrays and strings: no bounds checks, the `'\0'` terminator | `l06-arrays-and-strings` | Buffer overruns |
| [ ] | 0.7 | Pointers I: addresses, `&`, `*` | `l07-pointers-1` | A hardware register *is* an address — **order your board around here** |
| [ ] | 0.8 | Pointers II: pointer arithmetic, arrays vs pointers, `const` | `l08-pointers-2` | Walking buffers, DMA |
| [ ] | 0.9 | Structs, unions, enums and padding | `l09-structs-and-layout` | Register blocks, protocol packets |
| [ ] | 0.10 | Binary, hex, masks and shifts | `l10-bits-and-masks` | Setting and clearing register bits |
| [ ] | 0.11 | Memory: stack vs heap, `malloc` / `free`, AddressSanitizer | `l11-memory` | Why firmware avoids the heap |
| [ ] | 0.12 | Multi-file programs: headers, `static` / `extern`, Makefiles, `volatile` | `l12-multi-file` | How real firmware is organised |
| [ ] | 0.13 | Debugging with GDB: breakpoints, watchpoints, stepping | `l13-gdb` | The everyday skill on real hardware |

Lesson folders are created by the tutor when you reach them (only 0.1 exists so far).

## Commands

| Say | What happens |
|---|---|
| `lesson` | Start or continue the next unchecked lesson |
| `check` | Run the lesson's automated check and explain failures (hints, not fixes) |
| `hint` | Next hint level for what you're stuck on |
| `review` | Line-by-line review of your `.c` file |
| `quiz` | 3 questions on the lesson |
| `done` | Tick the lesson — only after `check` passes and the quiz is answered |
| `sabotage` | Debugging drill with planted bugs |

## The rule for the old files

The root `*.c` files and `LIBRARY/` are **reference notes**. Don't copy from them during a lesson. The test of a lesson is writing the program from a blank file. Read them afterwards to compare.
