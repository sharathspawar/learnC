# Lesson 0.1 — How C Becomes a Program

**Goal:** understand what happens between typing C and running it, well enough to tell a *compile* error from a *link* error at a glance.

## Mental model

**Python:** you run `python3 app.py`. The interpreter reads your source *every time* and executes it line by line. No source → nothing runs.

**C:** a toolchain turns your source into a standalone binary of machine instructions **once**. After that the source is not needed to run it. Four steps, all hidden behind one `gcc` command:

| Step | Tool | Input → Output | What it does |
|---|---|---|---|
| 1. Preprocess | `cpp` (`gcc -E`) | `.c` → `.i` | Pastes in `#include` files, expands `#define` macros. Still C text. |
| 2. Compile | `cc1` (`gcc -S`) | `.i` → `.s` | Translates C into assembly for *this* CPU. Type errors and syntax errors happen here. |
| 3. Assemble | `as` (`gcc -c`) | `.s` → `.o` | Turns assembly into machine code: an **object file**. Calls to functions in other files are left as unresolved names. |
| 4. Link | `ld` | `.o` files + libraries → executable | Connects every unresolved name to a real definition, and decides where everything goes in memory. A missing definition fails *here*. |

**Why this matters on a microcontroller:** firmware is built by exactly the same four steps, only with `arm-none-eabi-gcc`. For firmware, the link step also uses a *linker script* that places code in **flash** and variables in **RAM**. The `size` tool you meet in this lesson is how firmware engineers check whether a program fits on the chip.

## Predict before you run

Write your guesses in `notes.md` **first**, then run things and correct yourself. The tutor will ask these one at a time.

1. `hello.c` will be about 5 lines long. Roughly how many lines will `hello.i` be after preprocessing, and why?
2. You run `gcc -c` on a file that **calls** a function which is **declared** but **never defined** anywhere. Does `gcc -c` succeed? Does the final link succeed?
3. Your program calls `printf` with a simple string that ends in a newline. When you list the names in `hello.o` with `nm`, will you see `printf`?
4. You build `build/hello`, then delete `hello.c`. Does `./build/hello` still run? What would happen with a Python script?
5. `size build/hello` prints `text`, `data` and `bss`. Guess which of the three is largest for this program.

## Tasks

### A. Write the program
Fill in `hello.c` (it contains only `TODO` comments). The program must print exactly:

```
Hello, embedded world!
```

and exit with status 0. Build it with the strict command from `CLAUDE.md` §5, output to `build/hello`.

### B. Walk the four steps yourself
From this folder, produce each intermediate file in `build/` using a separate `gcc` flag for each step:
`build/hello.i`, `build/hello.s`, `build/hello.o`.
Then inspect them with `wc -l`, `less`, `nm`, `size` and `file`. Record what you find in `notes.md`.

### C. Break it on purpose
In a **scratch copy** of `hello.c`, outside the repo, cause each error once and copy the **first line** of each message into `notes.md`:

1. A **compile error**: call a function that has no declaration at all. (Under `-Werror` this stops the build. Note which step fails.)
2. A **link error**: declare a function's signature but never write its body, and call it. (Note which step fails, and which tool printed the message.)

## Done when

- `./check.sh` passes, and
- you can answer: *"The build failed with `undefined reference to ...`. Which step failed, and what is missing?"*

Then say **`quiz`**, and then **`done`**.
