# learnC: top-down from C to the device layer

C first, then Linux applications, then step down one layer at a time until I am at the hardware.
Each layer uses the one above it as its test tool: my own application code is what exercises my driver.

## The path (main track, in order)

```
1. C itself                          basics/          Phase 0, lessons 0.1–0.13
2. Linux application C   (L7/L6)     linux-app/       termios, GPIO uAPI, ioctl, threads, sockets, poll
3. Kernel driver         (L4)        linux-drivers/   VM: char device, then GPIO interrupt with gpio-sim
4. Device tree / BSP     (L3)        linux-drivers/   Raspberry Pi: device tree overlay, driver binds via compatible
5. Bootloader / UEFI     (L2)        later            U-Boot on the Pi, then EDK II "hello" in QEMU + OVMF
```

Layer numbers (L7…L2) follow the 7-layer stack in
[`linux-drivers/Linux-App-to-Driver-UEFI-BSP-Guide.pdf`](linux-drivers/Linux-App-to-Driver-UEFI-BSP-Guide.pdf).

| Step | Start when | Done when (exit test) |
|---|---|---|
| 1 · C | now | every box in [`basics/README.md`](basics/README.md) ticked: `check.sh` passes and quiz answered, written from a blank file |
| 2 · Linux app | step 1 done | every checkpoint in [`linux-app/README.md`](linux-app/README.md) written from a blank file, no agent code, strict build clean |
| 3 · Driver (VM) | step 2 done | [`linux-drivers/`](linux-drivers/README.md) weekends 1–2 done and the decision questions answered in writing |
| 4 · Device tree (Pi) | step 3 says "continue" | the weekend 2 driver binds to a real button through my own overlay |
| 5 · Boot layer | step 4 done | decided then; plan is written when I get there, not before |

**Why top-down:** I already know Linux from the user side (system administration, Yocto at work). Starting there,
every step down has a working layer above it to test with, and I learn what a driver's caller expects before
writing the driver.

**Rule for every step:** I write the code from a blank file. The agent gives hints, reviews and explains;
it never writes the solution (see [`CLAUDE.md`](CLAUDE.md)). An exit test passed with agent-written code does not count.

## Projects

[`PROJECTS.md`](PROJECTS.md): 10 project ideas per layer (pick 2–3, start with ⭐), plus one 🔗 thread project
(button → LED → sensor) built again at every layer. Project code goes in `projects/LN-<name>/`.

## Side track

[`baremetal/`](baremetal/README.md): microcontrollers bottom-up (registers, ISRs, startup code, RTOS, Edge AI).
Not the main path. Dip in when a layer above needs it, for example interrupts and `volatile` before step 3,
or "startup by hand" (7.3) before step 5.

## Reference material

Root `*.c` files and [`LIBRARY/`](LIBRARY/) are reference notes (one file per header). Read them after writing
my own version, never during.
