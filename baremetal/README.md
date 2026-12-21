# Bare-Metal C Roadmap (side track)

> **Side track.** The main path is top-down: C → Linux application C → kernel driver → device tree → boot layer
> ([`../README.md`](../README.md)). Use this roadmap when a step needs it: interrupts and `volatile` before
> the driver step, 7.3 "startup by hand" before the boot layer, or the Edge AI track.

Goal: go from Linux userspace C (the rest of this repo) to register-level firmware on real microcontrollers.

Curriculum: **[erinjense/Learn-Embedded-Systems](https://github.com/erinjense/Learn-Embedded-Systems)** ([web version](https://erinjense.github.io/Learn-Embedded-Systems/)).
Read the module's *learn* resources there; do every *checkpoint* here, in C, under the tutor rules in [`../CLAUDE.md`](../CLAUDE.md).

## Where this leads

Two target roles, one path:

- **Embedded Software Engineer** — register-level drivers, interrupts, DMA, RTOS, debugging, tested firmware (Phases 1–3).
- **AIoT / Edge AI Engineer** — sensor → DSP → on-device inference → BLE, on a microcontroller ([Edge AI track](#edge-ai-track-beyond-the-course) + capstone).

**Start with Phase 0 — [C from zero](../basics/README.md)** (laptop only, lessons 0.1–0.13). This roadmap begins after lesson 0.13.

Every phase ends in something public in this repo that proves the skill in C. This repo is public: keep it building cleanly — it is part of the portfolio.

---

## How to work a checkpoint

1. `lesson <checkpoint topic>` — tutor explains the mental model and creates a `TODO` stub + host test.
2. Write the code yourself in the checkpoint folder.
3. Host-testable logic (bit math, ring buffers, parsers, drivers behind a register interface) → `tests/test_*.c`, built with the strict host flags (CLAUDE.md §5).
4. Firmware → cross-compile with warnings as errors (CLAUDE.md §5, *Target builds*), flash, and verify on the board.
5. `review` → fix what it finds → `sabotage` → find the planted bugs with GDB / the debug probe.
6. Tick the box below and commit.

**Done means:** works on hardware · zero warnings with `-Werror` · host tests pass · you can explain every register write.

## Folder layout

```
baremetal/
  m02-c-for-embedded/cp2.1-bit-toolkit/
  m03-first-board-pico/cp3.3-register-blink/
  ...
  mNN-<module>/cpX.Y-<short-name>/   ← src, tests/, notes.md per checkpoint
```

Write a short `notes.md` per checkpoint: registers used (name, address, bits), what broke, what you measured.

## Setup (none of this is installed yet)

| Item | For | Notes |
|---|---|---|
| Raspberry Pi Pico 2 + Raspberry Pi Debug Probe | Phases 1–2 | RP2350, Cortex-M33 |
| ST NUCLEO-F446RE | Phase 3+ | STM32F446, Cortex-M4F, on-board ST-LINK |
| Nordic nRF52840 DK | Module 16, Edge AI track, capstone | Cortex-M4F + BLE; nRF Connect SDK (Zephyr) |
| IMU breakout (e.g. LSM6DSO / MPU-6050 class, I2C + SPI) | Module 17, Edge AI track | |
| Breadboard, LEDs, resistors, button, potentiometer, multimeter | Phases 1–2 | |
| Cheap 8-channel logic analyzer (+ PulseView/sigrok) | Module 6 onward | |
| I2C sensor breakout (BME280 or similar), an SPI device | Module 6 | |
| `arm-none-eabi-gcc`, `cmake`, `ninja` | All target builds | Ubuntu: `gcc-arm-none-eabi` package, or the Arm GNU Toolchain |
| Pico SDK + `picotool` | Module 3 | or the Raspberry Pi Pico VS Code extension |
| `openocd`, `gdb-multiarch` | Debugging | |
| STM32CubeCLT / CubeMX | Module 8 | |
| Unity (`ThrowTheSwitch/Unity`) | Host tests | vendor into `baremetal/third_party/unity/` |

---

## Phase 1 — Foundations

### Module 1 · Electronics you actually need
- [ ] **1.1** Light an LED correctly: pick the resistor for ~10 mA from 3.3 V, measure the current with the multimeter. Notes only (`m01-electronics/notes.md`).

### Module 2 · C, learned properly
You already cover much of this module's C — reuse, don't redo: [`bitFields.c`](../bitFields.c), [`pointers.c`](../pointers.c), [`structure.c`](../structure.c), [`LIBRARY/stdint.c`](../LIBRARY/stdint.c). Fix their strict-build failures first.
- [ ] **2.1** Bit toolkit — set / clear / toggle / read / field-extract helpers + host tests.
- [ ] **2.2** A fake peripheral — a `struct` mirroring a register block (control, status, 16-byte data); access it through a `volatile` pointer.
- [ ] **2.3** Debugger, not printf — plant an off-by-one in 2.2, find it with GDB watchpoints (a natural `sabotage` target).

### Module 3 · First board: Raspberry Pi Pico 2
- [ ] **3.1** Blink with the SDK; change the period; external LED on a GPIO.
- [ ] **3.2** Debug it with the Debug Probe: breakpoint, step, inspect.
- [ ] **3.3** **Blink from the registers** — no SDK GPIO calls; only the RP2350 datasheet. *First real bare-metal milestone.*
- [ ] **3.4** Hello, UART — print a counter over UART at 115200 baud.

## Phase 2 — Core

### Module 4 · How a microcontroller works
- [ ] **4.1** Read the memory map — RP2350 base addresses: boot ROM, XIP flash, SRAM, SIO, IO_BANK0, Cortex-M33 private peripherals (`notes.md`).
- [ ] **4.2** Watch the CPU work — disassemble your 3.3 blink and step it instruction by instruction.
- [ ] **4.3** Endianness on the desk — inspect a `uint32_t` byte by byte (compare with [`pointers.c`](../pointers.c)).

### Module 5 · Peripherals
Linux bridge: [`LIBRARY/linuxGpio.c`](../LIBRARY/linuxGpio.c) (GPIO through the kernel) vs. here (GPIO through registers); [`LIBRARY/signal.c`](../LIBRARY/signal.c) (signal handler) vs. 5.4 (ISR).
- [ ] **5.1** Button + LED + debounce (input with internal pull-up, polled).
- [ ] **5.2** Timer and PWM from registers — LED at 1 kHz, vary duty.
- [ ] **5.3** Read a knob — ADC from a potentiometer.
- [ ] **5.4** Interrupt-driven button — GPIO IRQ; shared flag is `volatile`; keep the ISR short.
- [ ] **5.5** DMA and watchdog — DMA-copy 256 bytes with no CPU loop; pet / starve the watchdog.

### Module 6 · Communication
Linux bridge: [`LIBRARY/termios.c`](../LIBRARY/termios.c) (UART through the kernel) vs. 6.1 (UART through registers).
- [ ] **6.1** UART from the registers — baud divisor, 8N1, FIFOs; echo.
- [ ] **6.2** I2C sensor from its datasheet (BME280 or similar).
- [ ] **6.3** SPI device from its datasheet.
- [ ] **6.4** Break it and fix it — pull an I2C pull-up, watch the bus on the logic analyzer.

### Module 7 · Toolchain and build
- [ ] **7.1** Build the register blink from the terminal with CMake + make/ninja, no IDE.
- [ ] **7.2** Read the linker map — where every byte of flash/RAM went.
- [ ] **7.3** Startup by hand — your own vector table, reset handler (copy `.data`, zero `.bss`), linker script.
- [ ] **7.4** Version it — Phase 1–2 projects in this repo with a proper `.gitignore`.

## Phase 3 — Professional (STM32 Nucleo-F446RE)

### Module 8 · Stepping up to STM32
- [ ] **8.1** Blink three ways — HAL, LL, direct registers (RM0390 GPIO chapter).
- [ ] **8.2** Port your Pico UART echo and I2C driver to the Nucleo.
- [ ] **8.3** Two toolchains, one project — CubeIDE and terminal CMake build the same code.
- [ ] **8.4** Clock tree — max core clock from the external crystal; verify it.

### Module 9 · Firmware architecture and testing
Reuse: [`circularBuffer.c`](../circularBuffer.c) is your starting point for 9.2.
- [ ] **9.1** Layer it — `hw/`, `drivers/`, `app/`, `bsp/`.
- [ ] **9.2** Ring buffer + interrupt-driven UART — host unit tests for empty, full, wrap-around, overflow.
- [ ] **9.3** Explicit state machine (IDLE → SAMPLING → ALERTING …).
- [ ] **9.4** Test the driver without hardware — sensor driver behind a read/write-register interface, mocked on the host.
- [ ] **9.5** CI — GitHub Actions runs host tests and cross-compiles firmware on every push.

### Module 10 · Real time and RTOS
Linux bridge: [`mutexLock.c`](../mutexLock.c), [`multiThreading.c`](../multiThreading.c), [`LIBRARY/pThread.c`](../LIBRARY/pThread.c) (pthreads) vs. FreeRTOS tasks/mutexes.
- [ ] **10.1** Measure before you assume — superloop timing on the logic analyzer.
- [ ] **10.2** FreeRTOS on the Nucleo — sampling task, UART CLI task, LED task.
- [ ] **10.3** Break it three ways — unprotected shared variable, priority inversion, stack overflow.
- [ ] **10.4** Zephyr blinky and sensor.

### Module 11 · Debugging and measurement
- [ ] **11.1** Fault forensics — null deref, bad function pointer, … → decode the HardFault.
- [ ] **11.2** Watchpoint hunt — find a stray-pointer corruption.
- [ ] **11.3** Interrupt latency, measured (GPIO toggles + logic analyzer).
- [ ] **11.4** Scope the truth — rails, edges, ringing.
- [ ] **11.5** Static analysis — Cppcheck and clang-tidy clean.

## Phase 4 — Specializations

**Required for the target roles:**

| Module | Why |
|---|---|
| [16 · Wireless](https://github.com/erinjense/Learn-Embedded-Systems/blob/main/docs/phase-4-specializations/16-wireless.md) — BLE peripheral, ESP-IDF, MQTT | Write the *device* side of BLE (custom GATT service, notifications) on the nRF52840 DK with nRF Connect SDK |
| [17 · DSP, control, motors](https://github.com/erinjense/Learn-Embedded-Systems/blob/main/docs/phase-4-specializations/17-dsp-control-motors.md) — sampling, filters, fixed point, sensor fusion | The signal-processing front end every edge-AI model needs |
| [12 · Low power](https://github.com/erinjense/Learn-Embedded-Systems/blob/main/docs/phase-4-specializations/12-low-power.md) | Wearables and battery IoT live or die on this |

**Pick at least one more:**

| Module | Why |
|---|---|
| [13 · Robustness](https://github.com/erinjense/Learn-Embedded-Systems/blob/main/docs/phase-4-specializations/13-robustness.md) — reset forensics, stuck I2C bus, CRC-protected config | Production firmware survival skills |
| [14 · Safety and security](https://github.com/erinjense/Learn-Embedded-Systems/blob/main/docs/phase-4-specializations/14-safety-and-security.md) — threat model, signed firmware, RDP | Bootloaders and secure OTA on an MCU |
| [15 · Embedded Linux](https://github.com/erinjense/Learn-Embedded-Systems/blob/main/docs/phase-4-specializations/15-embedded-linux.md) | Already strong here — skim; the `LIBRARY/` folder covers the userspace side |

## Edge AI track (beyond the course)

The course stops at DSP; this track takes a sensor all the way to an on-device prediction. Do it after Modules 9, 16 and 17. Folder: `baremetal/edge-ai/eN-<name>/`.

Resources: [tflite-micro](https://github.com/tensorflow/tflite-micro) (TensorFlow Lite for Microcontrollers) · [CMSIS-DSP](https://github.com/ARM-software/CMSIS-DSP) · [CMSIS-NN](https://github.com/ARM-software/CMSIS-NN) · [Edge Impulse Nordic firmware](https://github.com/edgeimpulse/firmware-nordic-nrf52840dk-nrf5340dk) (reference only) · [nRF Connect SDK](https://github.com/nrfconnect/sdk-nrf).

- [ ] **E1** IMU driver from the datasheet — register-level I2C/SPI, FIFO + data-ready interrupt, DMA if available; driver behind a register interface with host tests (reuse 9.4).
- [ ] **E2** Fixed-rate capture pipeline — timer-triggered sampling into a ring buffer, timestamps, measured jitter; stream raw windows over UART to a Python script on the laptop that saves labelled CSV.
- [ ] **E3** Features on the MCU — windowing, magnitude, RMS, simple filters with CMSIS-DSP; host test compares MCU output against a Python/NumPy reference within tolerance.
- [ ] **E4** Train small, deploy tiny — train a small classifier in Python, quantize to int8, run it with tflite-micro (CMSIS-NN kernels) on the board; record flash, RAM, and inference time per window.
- [ ] **E5** Close the loop — prediction + confidence sent as BLE notifications from your custom GATT service; measure end-to-end latency and current draw.

## Phase 5 — Beyond
- [ ] **18** Using AI well — this repo's `CLAUDE.md` tutor rules are your implementation of it.
- [ ] **19** Capstone — cold-clone build, host tests in CI, design doc, graceful failure, demo video, post-mortem.

**Capstone — separate showcase repo (`c-vs-rust-embedded-benchmark`):** a zero-heap edge IMU anomaly-detection node, built **twice** — bare-metal C first, then a `no_std` Rust port (embassy-stm32) — plus a host CLI.

- **Pipeline:** IMU data-ready interrupt (500 Hz–1 kHz) → I2C DMA reads → static lock-free SPSC ring buffer → fixed-point sliding-window features (magnitude, jerk, RMS) → state-machine alert → framed telemetry (sequence number, timestamp, CRC-16, COBS framing) over UART/USB.
- **Optional AI layer:** an int8 model (tflite-micro) replacing the threshold state machine; BLE notify on an nRF52840 (Edge AI track E5).
- **Repo layout:** `firmware-c/` (Makefile with strict flags, Unity host tests), `firmware-rust/`, `host-cli/`, `docs/` (architecture, logic-analyzer captures), `AGENTS.md` tutor rules imported by `CLAUDE.md` / `GEMINI.md`.
- **Publish a C-vs-Rust table:** flash (`.text` + `.rodata`), static RAM, heap (should be 0), ISR-to-buffer latency (GPIO toggle + logic analyzer), dropped frames in a 10-minute 1 kHz stress test.
- **Rules:** numbers go in the README and the resume **only after they are measured**, with the method stated. Pick a public problem (motion, gesture or machine-vibration anomaly), not one tied to an employer's product.
- **Hardware:** an STM32F4 board (Nucleo-F446RE recommended: genuine on-board debugger + USB serial, and it has CAN; a Black Pill STM32F411 + ST-Link clone is cheaper but has **no CAN controller**), an MPU6050-class IMU, and a logic analyzer (required, not optional).
- **Variant for automotive/industrial roles:** a CAN-to-USB gateway with fault injection — needs a chip with CAN (STM32F446, not F411) and two transceivers.

## After this
Port selected drivers (UART, I2C sensor, ring buffer) to Rust — `esp-rs/no_std-training` or `embassy-rs/embassy` — and compare.
