/** @file test_util.h  Bağımlılıksız mini test koşucusu.
 *  Unity/Ceedling'e geçilene kadar yeterli; CI'da aynı arayüzü korur. */
#ifndef TEST_UTIL_H
#define TEST_UTIL_H

#include <stdio.h>

static int t_checks;
static int t_fails;

#define CHECK(cond)                                                                                \
    do {                                                                                           \
        t_checks++;                                                                                \
        if (!(cond)) {                                                                             \
            t_fails++;                                                                             \
            printf("  FAIL %s:%d  %s\n", __FILE__, __LINE__, #cond);                               \
        }                                                                                          \
    } while (0)

#define CHECK_EQ(a, b)                                                                             \
    do {                                                                                           \
        t_checks++;                                                                                \
        long long _a = (long long)(a), _b = (long long)(b);                                        \
        if (_a != _b) {                                                                            \
            t_fails++;                                                                             \
            printf("  FAIL %s:%d  %s == %s  (%lld != %lld)\n", __FILE__, __LINE__, #a, #b, _a,     \
                   _b);                                                                            \
        }                                                                                          \
    } while (0)

#define TEST_REPORT(name)                                                                          \
    do {                                                                                           \
        printf("%-28s %3d kontrol, %d hata\n", (name), t_checks, t_fails);                         \
        return (t_fails == 0) ? 0 : 1;                                                             \
    } while (0)

#endif /* TEST_UTIL_H */
