# Lesson 0.1 — Notes

Replace every `TODO` with your own answer. `check.sh` fails while any `TODO` remains.

## Predictions (write these BEFORE running anything)

1. Lines in `hello.i`, and why: TODO
2. Does `gcc -c` succeed with a declared-but-undefined function? Does the link? TODO
3. Will `nm hello.o` show `printf`? TODO
4. Does `./build/hello` run after deleting `hello.c`? Python comparison: TODO
5. Largest of `text` / `data` / `bss`: TODO

## What actually happened

| Step | Command you used | What you observed |
|---|---|---|
| Preprocess | TODO | TODO |
| Compile to assembly | TODO | TODO |
| Assemble to object | TODO | TODO |
| Link | TODO | TODO |

- `wc -l build/hello.i`: TODO
- In `build/hello.s`, the label for `main` and one instruction you recognise: TODO
- `nm build/hello.o` output, and what `U` means: TODO
- `size build/hello` output: TODO
- `file build/hello` output: TODO

## Which predictions were wrong, and why

TODO

## Errors on purpose (Task C)

- Compile error, first line of the message: TODO
  - Which step failed: TODO
- Link error, first line of the message: TODO
  - Which step failed, and which tool printed it: TODO

## In one sentence: compile error vs link error

TODO
