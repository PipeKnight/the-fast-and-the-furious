/* LD_PRELOAD for comparisons from power-on: the console clock (and what games seed from it) is the same in every run.
   cc -shared -fPIC -o fixed_time.so fixed_time.c */
#include <time.h>
time_t time(time_t *out) {
    const time_t fixed = 1766534400;  /* 24 December 2025, 00:00 UTC */
    if (out) *out = fixed;
    return fixed;
}
