# PRD: learnC in the browser — C or Rust to silicon, see every line happen

Status: **Draft for decision** (no code until approved) · Owner: Sharath · Written 21 Dec 2026
Decisions needed are marked **DECIDE**. Facts not yet checked are marked **VERIFY**.

---

## 1. Problem and context

Beginners and working engineers who want to go from C down to drivers, device trees and bootloaders face three gaps:

1. **Invisible machine.** C hides what happens underneath. Learners type `x = a + b;` or `GPIOA->ODR |= 1 << 5;`
   and never see the registers, memory and instructions it becomes. That is exactly what embedded interviews ask about
   (`volatile`, padding, what an ISR does to the stack).
2. **Scattered resources.** Good pieces exist but in separate places (see §3): a C stepper here, an assembly viewer
   there, DSA animations somewhere else, driver tutorials in long text. No single path joins them top-down.
3. **Setup wall.** Beginners quit before writing line 1 (installing gcc, WSL, flags). Advanced steps need real tools
   (sanitizers, Linux syscalls, a kernel), which a browser alone cannot provide.

This repo already has the path (top-down, stop anywhere): C → Linux application C → kernel driver → device tree →
bootloader/UEFI ([`../README.md`](../README.md)). This PRD is about putting it in the browser and making the machine visible.

**Why it matters to me (owner):** I am a learner on this path myself (Phase 0). Building the teaching layer forces me to
understand each concept well enough to explain it. That only holds if I write the core myself (repo rule, `CLAUDE.md`).

## 2. Who it is for — stop anywhere

| Learner | Starts at | Typically stops after | Wants |
|---|---|---|---|
| Hobbyist / student | Step 1 (C) | Step 2 (drive a Raspberry Pi from C) | zero setup, pictures, small wins |
| Junior embedded engineer | Step 1 or 2 | Step 3–4 (driver, device tree) | interview-ready understanding of registers, memory, concurrency |
| Working engineer changing layer (app → driver/BSP/firmware) | Step 2 or 3 | Step 4–5 | the "why" below the API, real tools |

Every step ends in something complete ("you can now …"), so stopping is a success, not a drop-out.

## 3. Prior art — reuse, don't rebuild (VERIFY each before design)

| Tool | What it does well | What it doesn't do (our gap) |
|---|---|---|
| Python Tutor (pythontutor.com) | steps C code line by line, draws stack, heap, pointers | no assembly/registers, no embedded examples, no path |
| Compiler Explorer (godbolt.org) | live C → assembly as you type, line-colour matched, ARM/x86/RISC-V; open source, has an API | no explanation layer, no stepping of registers |
| CPUlator (ARM), Ripes (RISC-V) | step instructions, show registers/pipeline in the browser | separate from C source and lessons |
| VisuAlgo | animated standard DSA | not embedded-flavoured (ring buffer from an ISR, padding, bit masks), not C |
| WebAssembly clang projects | compile C in the browser | sanitizers / Linux syscalls limited or absent (VERIFY) |

**Our angle:** the teaching layer that joins these, embedded-first, along one top-down path with Excalidraw diagrams.

## 4. Features (what the learner sees)

1. **Path map** — the 5 steps as an Excalidraw staircase, "stop here → you can …" on each step; click to enter a step.
2. **Lessons** — mental model, predict-the-output questions, write from a blank editor, automated check, quiz.
   Content comes from this repo (`basics/`, `linux-app/`, `linux-drivers/`, `PROJECTS.md`).
3. **Live "C → machine" view** — as each line is typed: C line ↔ assembly (colour-linked) ↔ what changes
   (registers, stack, memory, peripheral register bits). Step button animates the change. Target CPU selectable
   (start with one: **DECIDE** ARM Cortex-M vs x86-64).
3a. **Live "build pipeline" view, from the very first line** — every line is animated as it is typed, starting with
   `#include <stdio.h>`, before anything runs:
   - **Preprocess:** `#include` → the header's text is pasted in (show how many lines it adds, where the file lives);
     `#define` → text replaced; `#ifdef` → lines kept or dropped.
   - **Compile:** each C line → its assembly (colour-linked); declarations that produce no code are shown as "no code".
   - **Assemble:** assembly → machine-code bytes, with their addresses.
   - **Link:** where `printf` actually comes from (the C library), how `main` is found, sections (`.text`, `.data`, `.bss`).
   - **Load and run:** the program in memory (code, globals, stack, heap), then line-by-line execution with registers.
   On a microcontroller target the "load" stage shows flash vs RAM instead of an OS loader.
   This is lesson 0.1 ("How C becomes a program") made visible; later lessons reuse the same view.
4. **Animated DSA, embedded-first** — linked list, ring buffer (filled by a simulated interrupt), stack/queue,
   bit masks, struct padding, hash table, sorting/searching; each animated from the learner's own C, not a canned demo.
5. **Concurrency animations (step 2)** — two threads on one counter (race shown), mutex blocking, condition variable
   wake-up, `poll` waiting on several inputs.
6. **Layer animations (steps 3–5, guide only)** — driver `read` path user → kernel → hardware, IRQ top/bottom half,
   device tree → `probe()`, boot sequence. Hands-on work for these happens in a VM / Raspberry Pi, not in the browser.
7. **Excalidraw diagrams everywhere** — source `.excalidraw` kept in the repo so anyone can edit; exported SVG shown.

## 4a. Two modes: C mode and Rust mode

The learner picks a language at the start and can switch any time. Same path, same diagrams, same animations;
the lessons and checks differ.

| Step | C mode | Rust mode | Note |
|---|---|---|---|
| 1 · Language | pointers, memory, structs, bits | ownership, borrowing, `Option`/`Result`, `unsafe` | Rust lesson shows the bug the borrow checker stops, next to the C version that compiles and crashes |
| 2 · Linux app | POSIX: termios, GPIO uAPI, pthreads, sockets, poll | `std`, `nix`/`libc` crates, threads + `Mutex`/`Arc`, async (tokio) | Rust's `Send`/`Sync` make the race from the C lesson a compile error |
| 3 · Kernel driver | C module (`obj-m`) | Rust for Linux (`CONFIG_RUST`, `no_std`, kernel crate) | VERIFY: kernel version and out-of-tree Rust module support in the VM distro |
| 4 · Device tree | same `.dts` overlays | same `.dts` overlays; driver side in Rust | language-independent |
| 5 · Boot | U-Boot (C), EDK II (C) | `uefi` crate for UEFI apps | VERIFY current crate state |
| Side · microcontrollers | registers in C | `embedded-hal`, PAC/HAL crates, `probe-rs` | |

**Live views in Rust mode:** the build pipeline differs (`use`/crates and `cargo` instead of `#include`/preprocessor;
monomorphisation; LLVM IR optional) — the view shows Rust's own stages, not C's relabelled. C → machine view works
the same (Compiler Explorer supports Rust — VERIFY).

**Compile in the browser (option C) for Rust is harder:** compiling `rustc` itself to WebAssembly is large; the Rust
Playground uses a hosted service. VERIFY options; Rust mode may need option B (local `cargo`) from the start.

**Side-by-side lessons** (a feature, not just two copies): the same program in C and Rust, with both assembly outputs,
so learners see what safety costs (often nothing) and what C lets through.

**Cost:** roughly doubles lesson content and checks. **Recommended: build C mode first (phases 1–3), add Rust mode
from phase 4**, starting with side-by-side lessons for step 1. (DECIDE)

## 4b. Later: Python mode

Planned after C and Rust modes. Fits steps 1–2 and the microcontroller side track:
- runs fully in the browser (CPython compiled to WebAssembly, e.g. Pyodide — VERIFY), so it is the easiest mode to host;
- the "machine" view shows **Python bytecode** (`dis`) and the object/reference model instead of registers;
- microcontrollers via **MicroPython** (GPIO, UART, I2C from Python);
- **stops at step 2 by design:** steps 3–5 (kernel, device tree, boot) show "Python stops here; below this layer the
  code is C or Rust", with the side-by-side view explaining why. That boundary is itself a lesson.

## 5. Options: where the code compiles and runs (pick one) — **DECIDE**

| | Option | Good | Bad |
|---|---|---|---|
| A | Website is a guide only; learner compiles in their own terminal | simplest, safest, free hosting | not "all in the browser"; setup wall stays |
| B | Website + **local compile helper** on the learner's machine (page → `localhost` → real gcc, strict flags, sanitizers) | real compiler, real ASan/TSan, Linux syscalls work | **security** (§8), learner installs a helper, OS differences |
| C | **Compiler inside the browser** (clang → WebAssembly) | zero setup, best for beginners | no sanitizers/GDB, limited syscalls/threads (VERIFY) |
| D | Hosted compile service (our server runs code) | zero setup + real gcc | running strangers' code on a server: sandboxing, cost, abuse; not for a solo project |

**Recommended: C for steps 1 and the visual views, B as an optional "advanced mode" for step 2.** A stays as the
fallback (repo already works this way). D rejected: hosting other people's code safely is its own product.
The "C → machine" view (feature 3) can use Compiler Explorer's public API or an in-browser compiler (**DECIDE**, VERIFY
API terms and rate limits).

## 6. User flow (beginner, option C)

1. Opens site → path map → "Step 1 · C" → lesson 0.1.
2. Reads the mental model + Excalidraw diagram → answers predict-the-output (no running yet).
3. Types the program in the editor, starting with `#include`; the build-pipeline view animates each line through
   preprocess → compile → assemble → link, then the live view shows its register/memory effect when run.
4. Presses Check → compiled in the browser → expected output compared → pass/fail with a hint (one level at a time).
5. Passes the 3-question quiz → lesson ticked (stored in the browser) → next lesson.
6. At step 2, offered advanced mode (install local helper) for termios/GPIO/threads with real sanitizers.

## 7. Data flow

- Lesson content: Markdown + `.excalidraw` + test files from this repo → static site build → hosting (GitHub Pages,
  **DECIDE**).
- Learner code: stays in the browser (option C) or goes only to `localhost` (option B). **Never sent to our server.**
- Progress: browser local storage. No accounts in v1. (Export/import as a file so progress isn't lost.)
- Analytics: privacy-friendly page and lesson-completion counts only, no code, no personal data (**DECIDE** tool).

## 8. Security (option B local helper) — must be solved before B is built

Risk: a helper on `localhost` that compiles and runs code can be called by **any** website the learner visits
(drive-by code execution).
Minimum controls: bind to 127.0.0.1 only; random secret token shown once and pasted into the site; strict `Origin`
check (our site only); no shell — fixed `gcc` argv; run with CPU/time/memory limits in a temp dir; no network for the
compiled program; off by default, started by the learner. Threat model reviewed before release.

## 9. Edge cases

Infinite loops (time limit + stop button) · huge output (truncate) · undefined behaviour shown differently per
compiler/optimisation level (explain, don't hide) · old browsers / low-memory phones (graceful "use a laptop" message) ·
offline use · lesson content updated while a learner is mid-lesson · learners on Windows/macOS for option B ·
accessibility (animations need text equivalents, keyboard control, reduced-motion setting).

## 10. Tests and how each is verified

- Every lesson's reference solution passes its check; an empty stub fails it (same rule as `basics/*/check.sh`).
- Live view: for a fixed set of C snippets, the shown assembly matches a known-good compiler output.
- Build-pipeline view: for `#include`/`#define`/`#ifdef` samples, the preprocessed text matches `gcc -E`; section
  sizes match `size` on the linked binary.
- Animations: snapshot tests of each step state; manual review on desktop + phone widths.
- Option B helper: a hostile test page on another origin must be refused; resource limits proven with a fork bomb and
  an infinite loop.
- Accessibility check (keyboard only, screen reader labels) on the path map and one lesson.

## 11. Phasing — small pieces, each finished before the next

| Phase | Deliverable | Done when |
|---|---|---|
| 0 | This PRD approved; prior-art VERIFY items checked | decisions in §5/§13 recorded here |
| 1 | Static site: path map + Phase 0 lessons as pages, Excalidraw diagrams, compile in own terminal (option A) | live on hosting, all links work |
| 2 | **One** animated lesson end to end: lesson 0.1 with the build-pipeline view (`#include` → preprocess → compile → assemble → link → run), in-browser compile (option C) | 5 real learners complete it; feedback recorded |
| 3 | Rest of Phase 0 (live C → registers view) + embedded DSA set, starting with the ring buffer | — |
| 4 | Step 2 concurrency animations + optional local helper (option B), after §8 review | hostile-origin test passes |
| 5 | Layer animations for steps 3–5 (guide only) | — |

My own Phase 0 progress comes first: phase 2 starts only after I finish lessons 0.1–0.8 myself.

## 12. Success metric

- **Now:** 0 learners besides me; repo stars/forks as of 21 Dec 2026 (record the number when this PRD is approved).
- **Target (3 months after phase 2 launch):** 50 learners finish at least one full lesson; 10 finish Phase 0;
  at least 5 pieces of written feedback.
- **Read from:** lesson-completion counts (§7 analytics) + GitHub stars/issues.
- **Check date:** 3 months after the phase 2 launch date, written back into this section.
- **Owner's own metric:** I finish Phase 0 (lessons 0.1–0.13) writing every line myself.

## 13. Open decisions (DECIDE)

0. Rust mode timing: from phase 4 after C mode (recommended), or both from the start. Python mode later still (§4b).

1. Compile option: C + B (recommended), or another.
2. Live view: Compiler Explorer API vs in-browser compiler; first target CPU (ARM Cortex-M recommended: embedded focus).
3. Hosting: GitHub Pages (free, static) or other.
4. Licence for lessons and diagrams (e.g. CC BY-SA for content, MIT for code).
5. Name and domain (or stay `sharathspawar.github.io/learnC`).
6. Analytics tool, or none in v1.
7. Funding approach (§13b), after phase 2 shows real learner numbers.

## 13a. Hosting cost (estimates, VERIFY before deciding)

The design keeps running costs near zero: the site is static files, and learners' code compiles **on their own
device** (in the browser, option C, or the local helper, option B). We run no servers that execute code.

| Item | Option | Cost |
|---|---|---|
| Site hosting | GitHub Pages (public repo) or Cloudflare Pages | free (GitHub Pages soft limits ~1 GB site, ~100 GB/month bandwidth — VERIFY) |
| In-browser compilers (C/Rust/Python → WebAssembly) | downloaded by the learner's browser from our static site or a CDN | free; only bandwidth (large files: VERIFY size per compiler) |
| Live C → assembly view | Compiler Explorer public API | free, rate-limited; heavy use may need self-hosting later (then a server cost) — VERIFY terms |
| Analytics | Cloudflare Web Analytics / GoatCounter free tier, or none | free |
| Custom domain (optional) | `.dev` / `.com` / `.in` from a registrar | roughly ₹800–1,500 a year — VERIFY |
| Hosted compile service (option D) | rejected | would be a VPS from roughly ₹500–2,000+ a month plus security work |

**Expected total: ₹0 a year on `sharathspawar.github.io/learnC`, or about ₹1,000 a year with a custom domain.**
Costs only appear if we self-host Compiler Explorer or add option D.

## 13b. Funding (how the cost is covered) — DECIDE later, after phase 2

Cost is about ₹0–1,000 a year (§13a), so funding is not a blocker. Options, cheapest first:

1. **Donations:** GitHub Sponsors, Buy Me a Coffee, or a UPI link on the site. Covers the domain alone.
2. **Paid extras, core always free:** live workshops / cohorts, completion certificates, a PDF/book version of the
   path, mentoring for job seekers.
3. **Sponsorship:** a dev-board maker or electronics brand sponsors the hardware steps (only once there are real
   learner numbers, §12).
4. **Career value:** a public, working learning platform is a portfolio piece for embedded and AI roles; this is the
   main return, not money.

**Rules before earning anything:**
- Check my employment agreement for side projects, outside income and ownership of what I build; build it on my own
  time and my own laptop.
- No commercial link to my employer (for example affiliate links to boards it sells) without the employer's written OK
  (conflict of interest).
- The core path and lessons stay free and open (licence, §13 item 4).

## 14. Deployment and rollback

Static site from this repo via CI on merge to `main` (phases 1–3). Rollback = revert the merge; previous build
redeploys. Option B helper ships as a separate signed release; can be withdrawn without touching the site.

## 15. Not in scope (v1)

Accounts, certificates, payments, a hosted compile service (option D), running kernel code in the browser, mobile app.
