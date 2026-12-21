# Project ideas, one list per layer

Pick 2–3 per layer, starting with ⭐. Not all 50. Same rules as everywhere in this repo: I write the code from a
blank file; the agent gives hints and reviews only ([`CLAUDE.md`](CLAUDE.md)).

🔗 **Thread project: button → LED → sensor reading.** Build it at every layer: plain C, then a Linux app, then my own
driver, then real Raspberry Pi pins, then started by my own bootloader. At the end one project shows the whole stack.

One folder per project: `projects/LN-<name>/` (N = layer) with source, `notes.md` (what broke and why) and a
`README.md` (what it does, how to run it, what I learned). Each project builds clean under §5 of `CLAUDE.md`.

Layer order follows the top-down path in [`README.md`](README.md).

## Layer 1 · C itself (laptop only) — during/after Phase 0

| ✓ | # | Project | What it teaches | Can start after |
|---|---|---|---|---|
| [ ] | 1.1 | ⭐ Hex dump tool (an `xxd` clone) | bytes, `printf` formats, files | lesson 0.6 |
| [ ] | 1.2 | 🔗 Fake register simulator: `uint32_t` "GPIO register", set/clear/toggle macros | masks and shifts | lesson 0.10 |
| [ ] | 1.3 | Ring buffer library with tests | pointers, wrap-around | lesson 0.8 |
| [ ] | 1.4 | Linked-list phonebook with save/load | structs, `malloc`/`free`, AddressSanitizer | lesson 0.11 |
| [ ] | 1.5 | CRC-16 / CRC-32 calculator, checked against Python | bit operations | lesson 0.10 |
| [ ] | 1.6 | Packet encoder/decoder (TLV or SLIP framing) | struct padding, byte order | lesson 0.9 |
| [ ] | 1.7 | My own `printf` (`%d %x %s %c`) | varargs, number → text | lesson 0.8 |
| [ ] | 1.8 | Pool memory allocator | alignment, pointer arithmetic | lesson 0.11 |
| [ ] | 1.9 | Command-line tokenizer (core of a tiny shell) | strings and pointers | lesson 0.8 |
| [ ] | 1.10 | Game of Life in the terminal | 2D arrays, double buffering | lesson 0.6 |

## Layer 2 · Linux application C (threads, mutex, async) — alongside step 2

| ✓ | # | Project | What it teaches | Uses checkpoints |
|---|---|---|---|---|
| [ ] | 2.1 | ⭐🔗 AER-style serial controller: terminal app sends lamp commands over `termios` to a "device" process on a fake serial pair; it replies with status | serial, framing, my own protocol | 2.2, 2.8 |
| [ ] | 2.2 | Sensor logger: reader thread → ring buffer → writer thread to CSV, clean Ctrl-C shutdown | mutex + condition variable, signals | 2.5, 2.6 |
| [ ] | 2.3 | 🔗 GPIO button daemon on `gpio-sim`: wait for edges, debounce with a timer, log presses | GPIO uAPI, timers | 2.3, 2.8 |
| [ ] | 2.4 | Multi-client chat server using `poll()` | sockets, many connections in one thread | 2.7, 2.8 |
| [ ] | 2.5 | Thread pool + job queue (hash every file in a folder) | workers, queue, shutdown flag | 2.5 |
| [ ] | 2.6 | Mini HTTP server returning sensor JSON | sockets, request parsing | 2.7 |
| [ ] | 2.7 | Process supervisor ("systemd-lite"): restart crashed children | `fork`/`exec`, `waitpid`, `SIGCHLD` | 2.6 |
| [ ] | 2.8 | Tiny MQTT-style publish/subscribe broker over TCP | `epoll`, protocol design | 2.7, 2.8 |
| [ ] | 2.9 | Two processes sharing memory: producer + display | `mmap`, shared memory, semaphores | 2.5 |
| [ ] | 2.10 | Folder watcher that syncs on change | `inotify`, `poll` | 2.1, 2.8 |

## Layer 3 · Kernel driver (VM) — step 3

After each one works, compare with the kernel's own version (e.g. `gpio-keys`, `leds-gpio`).

| ✓ | # | Project | What it teaches |
|---|---|---|---|
| [ ] | 3.1 | ⭐🔗 `/dev/mychar`: echo back what's written (weekend 1) | module basics, char device, `copy_*_user` |
| [ ] | 3.2 | `/dev/counter` with `ioctl` reset/read, tested with my layer-2 `ioctl` program | defining ioctl commands |
| [ ] | 3.3 | Ring-buffer device with blocking `read` and `poll` | wait queues, sleep/wake |
| [ ] | 3.4 | Fake sensor: kernel timer makes readings, exposed in `sysfs` | kernel timers, sysfs attributes |
| [ ] | 3.5 | 🔗 Button driver on `gpio-sim`: IRQ + debounce timer + press count (weekend 2) | interrupts, top/bottom half |
| [ ] | 3.6 | Statistics in `debugfs` | debug interfaces vs permanent API |
| [ ] | 3.7 | Virtual LED in the LED framework (`/sys/class/leds`, "heartbeat" trigger) | using a subsystem |
| [ ] | 3.8 | Button as a keyboard key via the input subsystem, checked with `evtest` | input subsystem, "don't reinvent" |
| [ ] | 3.9 | Platform driver bound from a device tree node in QEMU ARM | `of_match_table`, `probe()` |
| [ ] | 3.10 | IIO driver for a fake sensor | standard sensor framework |

## Layer 4 · Device tree / BSP (Raspberry Pi) — step 4

| ✓ | # | Project | What it teaches |
|---|---|---|---|
| [ ] | 4.1 | ⭐ Overlay enabling an extra UART, used by my layer-2 serial program | same skill as the STM32 `.dts` UART edit |
| [ ] | 4.2 | LED and button through `gpio-leds` / `gpio-keys` overlays, no C code | what device tree alone can do |
| [ ] | 4.3 | 🔗 My layer-3 button driver bound via my own overlay's `compatible` | DT → driver binding |
| [ ] | 4.4 | I2C temperature sensor (e.g. BME280) with the existing kernel driver, read via IIO sysfs | I2C, existing drivers |
| [ ] | 4.5 | SPI ADC (e.g. MCP3008): overlay + my own SPI driver | SPI driver |
| [ ] | 4.6 | PWM LED brightness or fan speed | PWM subsystem |
| [ ] | 4.7 | DS18B20 temperature sensor on 1-Wire | 1-Wire |
| [ ] | 4.8 | Decompile the Pi's live device tree (`dtc -I fs`) and document its pin settings | reading a real BSP |
| [ ] | 4.9 | Custom Pi image with Buildroot, my driver + overlay built in | image building |
| [ ] | 4.10 | My own Yocto layer (`meta-sharath`) with recipes for driver + overlay | BSP job skill |

## Layer 5 · Bootloader / UEFI — step 5

| ✓ | # | Project | What it teaches |
|---|---|---|---|
| [ ] | 5.1 | ⭐ Boot the Pi through U-Boot | bootloader chain |
| [ ] | 5.2 | A/B boot slots with a U-Boot script, fall back if the new kernel fails | the idea behind OTA updates |
| [ ] | 5.3 | Read/change U-Boot variables from Linux (`fw_printenv` / `fw_setenv`) | bootloader ↔ OS handoff |
| [ ] | 5.4 | 🔗 Custom U-Boot command that blinks my LED before Linux starts | U-Boot internals |
| [ ] | 5.5 | Network boot: kernel over TFTP, root filesystem over NFS from the laptop | fast driver dev loop |
| [ ] | 5.6 | Measure boot time per stage, then cut it | profiling boot |
| [ ] | 5.7 | EDK II "Hello UEFI" app in QEMU + OVMF (free, no hardware) | UEFI build, PE/COFF |
| [ ] | 5.8 | UEFI app printing the memory map and drawing on screen (GOP) | what firmware sees |
| [ ] | 5.9 | UEFI app reading a file from the EFI system partition | UEFI protocols |
| [ ] | 5.10 | Secure Boot with my own keys in OVMF | signed firmware basics |
