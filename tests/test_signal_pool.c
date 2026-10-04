/** "Eski veri = yok veri" kuralının testi (§4.3.2 kural 3). */
#include "signal_pool.h"
#include "test_util.h"

static void test_timeout(void) {
    sigpool_init();
    int32_t v = 0;

    /* Hiç yazılmamış sinyal geçersizdir — sıfır değil, GEÇERSİZ. */
    CHECK(!sigpool_get(SIG_PACK_VOLTAGE, 0u, &v));

    sigpool_set(SIG_PACK_VOLTAGE, 1000, 1000u);
    CHECK(sigpool_get(SIG_PACK_VOLTAGE, 1000u, &v));
    CHECK_EQ(v, 1000);

    /* Zaman aşımı sınırında hâlâ geçerli */
    CHECK(sigpool_get(SIG_PACK_VOLTAGE, 1000u + sig_timeout_ms(SIG_PACK_VOLTAGE), &v));
    /* Bir ms sonra geçersiz */
    CHECK(!sigpool_get(SIG_PACK_VOLTAGE, 1001u + sig_timeout_ms(SIG_PACK_VOLTAGE), &v));
}

static void test_fallback(void) {
    sigpool_init();
    /* Güvenli varsayım: BYS deşarj limiti bilinmiyorsa 0 W (tork yok). */
    CHECK_EQ(sigpool_get_or(SIG_BMS_DCL, 0u, 0), 0);
    sigpool_set(SIG_BMS_DCL, 4200, 100u);
    CHECK_EQ(sigpool_get_or(SIG_BMS_DCL, 150u, 0), 4200);
    CHECK_EQ(sigpool_get_or(SIG_BMS_DCL, 5000u, 0), 0); /* zaman aşımı -> varsayım */
}

static void test_stale_count(void) {
    sigpool_init();
    CHECK_EQ(sigpool_stale_count(0u), (int)SIG_COUNT);
    sigpool_set(SIG_APPS_A, 10, 0u);
    CHECK_EQ(sigpool_stale_count(0u), (int)SIG_COUNT - 1);
}

int main(void) {
    test_timeout();
    test_fallback();
    test_stale_count();
    TEST_REPORT("signal_pool");
}
