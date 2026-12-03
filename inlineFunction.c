#include <stdio.h>

// 'static inline': in C99/C11 a plain 'inline' definition is only an inline hint and emits
// no external symbol, so the linker fails if the compiler chooses not to inline (as at -O0).
// 'static' gives this file its own copy. (Header files use 'static inline' for the same reason.)
static inline int square(int x) {
    return x * x;
}

int main() {
    int num = 5;
    printf("Square of %d is %d\n", num, square(num));
    return 0;
}


// Explanation:

//     The inline keyword tells the compiler to insert the function's code directly at the point of call, rather than performing a regular function call.