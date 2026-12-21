#define TIMES 3
#define SHOW_EXTRA

int main(void)
{
    int total = 0;
    for (int i = 0; i < TIMES; i++) {
        total = total + i;
    }
#ifdef SHOW_EXTRA
    total = total + 100;
#endif
#ifdef NOT_DEFINED
    total = -1;
#endif
    return total;
}
