#!/usr/bin/env bash
# Lesson 0.1 automated check. Run from anywhere: ./check.sh
# Reports what is wrong, never how to fix it. Ask the tutor for a `hint`.

cd "$(dirname "$0")" || exit 2
mkdir -p build

pass=0; fail=0
ok()  { echo "  PASS  $1"; pass=$((pass+1)); }
bad() { echo "  FAIL  $1"; [ -n "${2:-}" ] && echo "        → $2"; fail=$((fail+1)); }

echo "Lesson 0.1 check"
echo

# 1. Strict build (CLAUDE.md §5)
echo "[1] Strict build"
if gcc -std=c11 -D_DEFAULT_SOURCE -Wall -Wextra -Werror -pedantic -g \
       -fsanitize=address,undefined hello.c -o build/hello 2> build/compile.log; then
    ok "hello.c builds with -Werror and sanitizers"
else
    bad "hello.c does not build cleanly" "read the FIRST error in build/compile.log:"
    sed -n '1,5p' build/compile.log | sed 's/^/          /'
fi

# 2. Behaviour
echo "[2] Output and exit status"
if [ -x build/hello ] && [ build/hello -nt hello.c ]; then
    out=$(./build/hello 2> build/run.log); status=$?
    expected="Hello, embedded world!"
    if [ "$out" = "$expected" ]; then ok "prints exactly: $expected"
    else bad "output differs from the expected line" "got: '$out'  (check spelling, punctuation, capitals, spaces)"; fi
    if [ "$status" -eq 0 ]; then ok "exit status 0"
    else bad "exit status is $status, expected 0" "what does main return?"; fi
    if [ -s build/run.log ]; then bad "the program wrote to stderr (sanitizer report?)" "see build/run.log"
    else ok "no sanitizer reports"; fi
else
    bad "no up-to-date build/hello to run" "fix [1] first"
fi

# 3. The four steps, done by hand (Task B)
echo "[3] Intermediate files from Task B"
check_stage() { # file  description  test-command
    if [ ! -f "$1" ]; then bad "$1 missing" "produce it with the gcc flag that stops after: $2"
    elif [ ! "$1" -nt hello.c ]; then bad "$1 is older than hello.c" "regenerate it after your last edit"
    elif ! eval "$3"; then bad "$1 exists but is not the output of: $2" "which gcc flag stops after that step?"
    else ok "$1 ($2)"; fi
}
check_stage build/hello.i "preprocessing" "grep -q 'printf' build/hello.i && ! grep -q '^#include' build/hello.i"
check_stage build/hello.s "compiling to assembly" "grep -qE '^main:' build/hello.s"
check_stage build/hello.o "assembling to an object file" "file build/hello.o | grep -q 'relocatable'"

# 4. Notes
echo "[4] notes.md"
todo=$(grep -c 'TODO' notes.md)
if [ "$todo" -eq 0 ]; then ok "notes.md fully answered"
else bad "notes.md still has $todo TODO(s)" "answer them in your own words — predictions first"; fi

echo
echo "Result: $pass passed, $fail failed"
[ "$fail" -eq 0 ] && echo "All checks pass. Say 'quiz', then 'done'."
exit $(( fail > 0 ))
