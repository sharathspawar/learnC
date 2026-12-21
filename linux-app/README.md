# Step 2 · Linux application C (layers L7/L6)

**Starts after Phase 0** ([`../basics/README.md`](../basics/README.md)). **Next:** [`../linux-drivers/`](../linux-drivers/README.md).

These are the programs a driver's users write. Learning them first means that in step 3 I already know
what `open`, `read`, `write`, `ioctl` and `poll` expect from the kernel side.

**Exit test for the whole step:** every checkpoint below written from a blank file, no agent-written code,
clean under the strict build in [`../CLAUDE.md`](../CLAUDE.md) §5 (ThreadSanitizer build for thread work).
`../LIBRARY/` has reference notes for each header: read them **after** my own version, to compare.

One folder per checkpoint: `linux-app/aNN-<name>/` with the `.c` file, `notes.md` (what broke and why, in my words)
and, where useful, a `check.sh`.

| ✓ | # | Checkpoint | Done when | Hint (not the answer) | Reference after |
|---|---|---|---|---|---|
| [ ] | 2.1 | Files and errors: copy a file with `open`/`read`/`write`/`close` | copies any size; every failure prints a useful `errno` message | `read` can return fewer bytes than asked; loop until done | `unistd.c`, `fcntl.c`, `errno.c` |
| [ ] | 2.2 | Serial port with `termios` | two programs talk over a virtual serial pair at 115200 8N1, raw mode | make the pair with `socat` (two linked ptys); raw vs canonical mode; `VMIN`/`VTIME` | `termios.c` |
| [ ] | 2.3 | GPIO from user space (character device uAPI) | read a line and wait for an edge on a `gpio-sim` fake chip | the old `/sys/class/gpio` is deprecated; use `/dev/gpiochipN` (libgpiod or the ioctl uAPI) | `linuxGpio.c` |
| [ ] | 2.4 | `ioctl` | query something real (terminal window size, or GPIO chip info) and print it | `ioctl` = "talk to the driver in its own commands"; check the return and `errno` | `sysyIoctl.c` |
| [ ] | 2.5 | Threads and a mutex | two threads increment one counter 1,000,000 times each; exact total | first make it wrong on purpose, see TSan report it, then fix | `pThread.c`, `mutexLock.c` |
| [ ] | 2.6 | Signals | Ctrl-C makes a long loop stop cleanly and close its files | only async-signal-safe work inside the handler; set a flag, act on it in the loop | `signal.c` |
| [ ] | 2.7 | Sockets | TCP client and server exchange a message across two terminals | `socket`, `bind`, `listen`, `accept`, `connect`; partial sends happen | `syssocket/`, `netinetin/` |
| [ ] | 2.8 | Waiting on many things: `poll` / `select` | one program waits on stdin, a socket and the serial pty at once | this is exactly what a driver's `poll` method serves in step 3 | `sysSelect.c` |

**Link to step 3:** 2.2–2.4 and 2.8 are the user side of the driver I write next. In step 3, my `/dev/mychar`
must work with the same calls: `cat`, `echo`, my own `read`/`write` program, and later `poll`.
