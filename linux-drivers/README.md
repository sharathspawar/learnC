# Steps 3–4 · Linux drivers (L4) and device tree (L3): 2 weekends in a VM, decide, then Raspberry Pi

**Starts after step 2** ([`../linux-app/README.md`](../linux-app/README.md)), which comes after Phase 0. Full path: [`../README.md`](../README.md).
A kernel module needs pointers, structs, function pointers and locking (Phase 0), and I need to know what
`open`/`read`/`ioctl`/`poll` expect from the user side (step 2). Starting earlier would test those, not driver work.

Goal: find out, cheaply, whether Linux driver / BSP work suits me before changing direction.
Background reading: [`Linux-App-to-Driver-UEFI-BSP-Guide.pdf`](Linux-App-to-Driver-UEFI-BSP-Guide.pdf)
(user space → kernel driver → device tree / BSP → UEFI, and where an STM32 `.dts` UART edit sits).

Folders: one per step, `linux-drivers/wNN-<name>/` (source, `Makefile`, `notes.md`), same rules as `basics/`.

**Rules for this plan**
- I write every line myself. No agent writes code. Agent gives hints, reviews, explains concepts only.
- Docs allowed: kernel.org docs, man pages, LDD3 book (free online).
- Each step: write down what broke and why, in my own words. That log is the result, not the code.
- Stop after 2 weekends and answer the decision questions at the bottom honestly.

---

## Weekend 1: Linux kernel module in a VM (free)

**Why a VM:** a kernel bug crashes the whole machine. The laptop has work on it. Let the VM crash.

| Step | Goal | Done when | Hint (not the answer) | Read |
|---|---|---|---|---|
| 0 | Ubuntu VM (QEMU or VirtualBox), kernel headers installed | `uname -r` matches `/lib/modules/$(uname -r)/build` exists | package name has "linux-headers" + the kernel version | — |
| 1 | "hello" module | `insmod` prints in `dmesg`, `rmmod` prints goodbye | needs `module_init`, `module_exit`, `MODULE_LICENSE`; Makefile uses `obj-m` and the kernel build dir | kernel.org: "Building External Modules" |
| 2 | Module parameter | `insmod hello.ko name=sharath` changes the message | one macro declares a parameter | `module_param` docs |
| 3 | Character device | `/dev/mychar` appears; `cat` returns a fixed string | register a major/minor, fill `file_operations`, create the class + device so udev makes the node | LDD3 ch. 3 |
| 4 | Write then read back | `echo hi > /dev/mychar` then `cat` returns "hi" | user pointers are not safe to touch directly; one helper copies in, one copies out; check the return value | `copy_from_user` docs |
| 5 | Break it on purpose | understand the oops | read past the buffer end, or skip the copy helper; read the oops in `dmesg` and find the line | "Bug hunting" in kernel docs |
| 6 | Two writers at once | no garbage when two shells write together | which lock can sleep? which cannot? you are in process context here | "Unreliable Guide to Locking" |

## Weekend 2: GPIO interrupt driver in the same VM, with fake GPIO (free)

**Why not an ESP32:** It can't run Linux (no MMU), so it teaches MCU firmware, not the Linux
driver job. Stay on Linux: VM now, Raspberry Pi later (phase 3).

`gpio-sim` is a kernel module that creates fake GPIO lines. You change a line's level from the shell,
and a driver's interrupt handler fires as if a real pin toggled.

| Step | Goal | Done when | Hint | Read |
|---|---|---|---|---|
| 0 | `gpio-sim` available in the VM | a fake chip with a few lines shows in `gpiodetect` | check `modinfo gpio-sim`; it is set up through configfs under `/sys/kernel/config/`; `gpiod` tools package | kernel docs: "gpio-sim" |
| 1 | Toggle a line from user space | `gpioset`/`gpioget` change and read it | the sim exposes a "pull" per line you can flip | libgpiod docs |
| 2 | Driver that claims the line | your module gets a GPIO descriptor and reads its value | modern API uses descriptors (`gpiod_*`), not old integer GPIO numbers | kernel docs: "GPIO descriptor consumer interface" |
| 3 | Interrupt on edge | flipping the line prints from your handler in `dmesg` | turn the GPIO into an IRQ number, then request the IRQ with an edge flag; free it on exit | `request_irq` docs |
| 4 | Break the atomic rule | see what happens | inside the handler, sleep or take a mutex; read the "scheduling while atomic" / "sleeping function called from invalid context" message | "Unreliable Guide to Locking" |
| 5 | Fix: split the work | handler stays tiny, slow work runs later | top half / bottom half: threaded IRQ or a workqueue | `request_threaded_irq`, workqueue docs |
| 6 | Join with weekend 1 | `cat /dev/mychar` returns the press count | shared counter touched from IRQ and from read: which lock is legal in both places? | LDD3 ch. 5 |

**Link to my real work:** this is the driver side of the PDF (layer 4). My STM32 `.dts` UART edit was
layer 3, which told an existing driver where the hardware is.

## Phase 3 (only if weekends 1–2 go well): Raspberry Pi, real hardware

Buy then, not now. Same Linux, same driver code, now with real pins:
- write a **device tree overlay** (`dtoverlay` in the boot config) to describe my button/LED: layer 3, like the STM32 edit
- the weekend 2 driver binds via a `compatible` string from that overlay instead of the fake chip
- real-hardware problems: wrong pin, bouncing button, pull-up missing; measure, don't guess
- optional later: cross-compile the kernel on the laptop (Buildroot/Yocto)

## Later · Step 5: boot layer (L2), not planned yet

Plan it only when step 4 is done. Direction for now:
- **U-Boot on the Raspberry Pi first.** ARM embedded jobs ask for U-Boot, TF-A and device tree; closest to Yocto work.
- **Then a UEFI taster, free:** EDK II "hello" UEFI application in QEMU + OVMF, no hardware (PDF part 2).
- UEFI as a career is a small, specialised market (x86 server makers, silicon vendors, cloud infrastructure).
  Decide after the taster, not before.
- Bare-metal prep that helps here: [`../baremetal/README.md`](../baremetal/README.md) 7.3 "startup by hand"
  (vector table, reset handler, linker script) is the microcontroller version of UEFI's first phase.

## Decision after 2 weekends (answer honestly, in writing)

1. Did I finish steps 1–4 of each weekend **without an agent writing code**? Which steps did I get stuck on, and for how long?
2. Did debugging a crash / a hardware mistake feel interesting or draining?
3. Could I explain to an interviewer: process vs atomic context, why `copy_from_user`, what a devicetree does?
4. Did the interrupt work (weekend 2) feel worth buying a Raspberry Pi for?

**Then:**
- Both went well → buy the Raspberry Pi, do phase 3, and consider Edge AI / AIoT roles that use both halves of my experience.
- Only weekend 1 went well → repeat weekend 2 before buying anything.
- Neither → stay on the AI/LLM path; the blocker is the same either way: writing core code myself, daily agent-free hour.
