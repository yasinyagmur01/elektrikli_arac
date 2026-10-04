/** Tork sınırlayıcı testleri: 5 kW savunması ve APPS makullüğü.  [R-A7, R-C3] */
#include "test_util.h"
#include "torque_limiter.h"

static tq_inputs_t base(uint32_t t) {
    tq_inputs_t in = {0};
    in.now_ms             = t;
    in.torque_enable      = true;
    in.max_torque_mnm     = 60000;  /* 60 Nm */
    in.motor_speed_mrad_s = 100000; /* 100 rad/s ~ 955 rpm */
    in.bms_dcl_w          = 0;      /* bilinmiyor */
    return in;
}

/** Güç sınırı: tam gaz bile 4500 W'ı aşmaz. */
static void test_power_cap(void) {
    tq_ctx_t     ctx;
    tq_outputs_t out;
    tq_inputs_t  in = base(0u);
    tq_init(&ctx);

    in.apps_a_pct = 100u;
    in.apps_b_pct = 100u;
    tq_step(&ctx, &in, &out);

    const long long p_mw = (long long)out.torque_cmd_mnm * (long long)in.motor_speed_mrad_s;
    CHECK(p_mw / 1000000LL <= (long long)TQ_POWER_LIMIT_W);
    CHECK(out.power_limited);

    /* Hız arttıkça izin verilen tork düşer — güç sabit kalır. */
    in.motor_speed_mrad_s = 300000;
    tq_step(&ctx, &in, &out);
    const long long p2 = ((long long)out.torque_cmd_mnm * 300000LL) / 1000000LL;
    CHECK(p2 <= (long long)TQ_POWER_LIMIT_W);
}

/** Yavaş hızda güç sınırı bağlamaz; tork pedalla doğrusaldır. */
static void test_linear_below_cap(void) {
    tq_ctx_t     ctx;
    tq_outputs_t out;
    tq_inputs_t  in = base(0u);
    tq_init(&ctx);
    in.motor_speed_mrad_s = 10000; /* 10 rad/s: 60 Nm * 10 = 600 W < 4500 W */

    in.apps_a_pct = 50u;
    in.apps_b_pct = 50u;
    tq_step(&ctx, &in, &out);
    CHECK_EQ(out.torque_cmd_mnm, 30000);
    CHECK(!out.power_limited);
}

/** BYS deşarj limiti kural limitinden küçükse o bağlar. */
static void test_bms_dcl_binds(void) {
    tq_ctx_t     ctx;
    tq_outputs_t out;
    tq_inputs_t  in = base(0u);
    tq_init(&ctx);
    in.apps_a_pct = 100u;
    in.apps_b_pct = 100u;
    in.bms_dcl_w  = 1000;
    tq_step(&ctx, &in, &out);
    const long long p = ((long long)out.torque_cmd_mnm * (long long)in.motor_speed_mrad_s) / 1000000LL;
    CHECK(p <= 1000);
}

/** APPS farkı: 100 ms'den kısa sürüyorsa tork kesilmez, uzunsa kesilir ve kilitlenir. */
static void test_apps_plausibility_timing(void) {
    tq_ctx_t     ctx;
    tq_outputs_t out;
    tq_inputs_t  in = base(0u);
    tq_init(&ctx);
    in.motor_speed_mrad_s = 10000;

    in.apps_a_pct = 50u;
    in.apps_b_pct = 50u;
    tq_step(&ctx, &in, &out);
    CHECK(out.torque_cmd_mnm > 0);

    /* 90 ms boyunca tutarsız: henüz kesilmemeli */
    in.apps_b_pct = 80u;
    for (uint32_t t = 10u; t <= 90u; t += 10u) {
        in.now_ms = t;
        tq_step(&ctx, &in, &out);
    }
    CHECK(!out.apps_implausible);
    CHECK(out.torque_cmd_mnm > 0);

    /* 100 ms'i geçti: tork 0 ve kilit */
    in.now_ms = 110u;
    tq_step(&ctx, &in, &out);
    CHECK(out.apps_implausible);
    CHECK_EQ(out.torque_cmd_mnm, 0);

    /* Kanallar düzelse bile pedal tam bırakılmadan tork geri gelmez. */
    in.apps_b_pct = 50u;
    in.now_ms     = 200u;
    tq_step(&ctx, &in, &out);
    CHECK(out.apps_implausible);
    CHECK_EQ(out.torque_cmd_mnm, 0);

    in.apps_a_pct = 0u;
    in.apps_b_pct = 0u;
    in.now_ms     = 300u;
    tq_step(&ctx, &in, &out);
    CHECK(!out.apps_implausible);
}

/** Fren basılıyken ve yetki yokken tork her koşulda sıfırdır. */
static void test_gates(void) {
    tq_ctx_t     ctx;
    tq_outputs_t out;
    tq_inputs_t  in = base(0u);
    tq_init(&ctx);
    in.apps_a_pct = 100u;
    in.apps_b_pct = 100u;

    in.brake = true;
    tq_step(&ctx, &in, &out);
    CHECK_EQ(out.torque_cmd_mnm, 0);

    in.brake         = false;
    in.torque_enable = false;
    tq_step(&ctx, &in, &out);
    CHECK_EQ(out.torque_cmd_mnm, 0);
}

int main(void) {
    test_power_cap();
    test_linear_below_cap();
    test_bms_dcl_binds();
    test_apps_plausibility_timing();
    test_gates();
    TEST_REPORT("torque_limiter");
}
