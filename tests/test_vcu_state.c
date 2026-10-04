/** Durum makinesi geçiş testleri. Kabul testleri tablosunun (§6.6) PC karşılığı. */
#include "test_util.h"
#include "vcu_state.h"

/** Her şey yolunda, sürüşe hazır bir girdi kümesi. */
static vcu_inputs_t nominal(uint32_t t) {
    vcu_inputs_t in = {0};
    in.now_ms          = t;
    in.bms_alive       = true;
    in.bms_ok          = true;
    in.imd_ok          = true;
    in.mcu_alive       = true;
    in.apps_plausible  = true;
    in.pack_voltage_dv = 1000u; /* 100,0 V */
    in.bus_voltage_dv  = 0u;
    return in;
}

static void step(vcu_ctx_t *ctx, vcu_inputs_t *in, vcu_outputs_t *out, uint32_t dt) {
    in->now_ms += dt;
    vcu_state_step(ctx, in, out);
}

/** Normal yol: INIT -> STANDBY -> PRECHARGE -> READY -> DRIVE */
static void test_happy_path(void) {
    vcu_ctx_t     ctx;
    vcu_outputs_t out;
    vcu_inputs_t  in = nominal(0u);
    vcu_state_init(&ctx, 0u);

    vcu_state_step(&ctx, &in, &out);
    CHECK_EQ(out.state, VCU_STANDBY);
    CHECK(!out.s1_close && !out.s2_close && !out.torque_enable);

    in.start_request = true;
    in.brake         = true;
    step(&ctx, &in, &out, 10u);
    CHECK_EQ(out.state, VCU_PRECHARGE);
    CHECK(out.precharge && out.s2_close && !out.s1_close);

    in.bus_voltage_dv = 960u; /* %96 -> preşarj tamam */
    step(&ctx, &in, &out, 500u);
    CHECK_EQ(out.state, VCU_READY);
    CHECK(out.s1_close && out.s2_close && !out.precharge);
    CHECK(!out.torque_enable); /* fren hâlâ basılı */

    in.brake = false;
    step(&ctx, &in, &out, 10u);
    CHECK_EQ(out.state, VCU_DRIVE);
    CHECK(out.torque_enable);
}

/** Preşarj tamamlanmazsa zaman aşımı -> FAULT (kontaktör yapışması/kısa devre şüphesi). */
static void test_precharge_timeout(void) {
    vcu_ctx_t     ctx;
    vcu_outputs_t out;
    vcu_inputs_t  in = nominal(0u);
    vcu_state_init(&ctx, 0u);
    vcu_state_step(&ctx, &in, &out);

    in.start_request = true;
    in.brake         = true;
    step(&ctx, &in, &out, 10u);
    CHECK_EQ(out.state, VCU_PRECHARGE);

    step(&ctx, &in, &out, VCU_PRECHARGE_TIMEOUT_MS + 10u);
    CHECK_EQ(out.state, VCU_FAULT);
    CHECK_EQ(out.fault, VCU_FAULT_PRECHARGE_TIMEOUT);
    CHECK(!out.s1_close && !out.s2_close && !out.torque_enable);
}

/** Acil durdurma her durumda tek adımda kazanır ve kontaktörleri açar.  [R-A18] */
static void test_estop_wins_everywhere(void) {
    const uint16_t speeds[] = {0u, 300u};
    for (unsigned s = 0u; s < 2u; s++) {
        vcu_ctx_t     ctx;
        vcu_outputs_t out;
        vcu_inputs_t  in = nominal(0u);
        vcu_state_init(&ctx, 0u);
        vcu_state_step(&ctx, &in, &out);
        in.start_request  = true;
        in.brake          = true;
        in.bus_voltage_dv = 960u;
        step(&ctx, &in, &out, 10u);
        step(&ctx, &in, &out, 10u);
        in.brake = false;
        step(&ctx, &in, &out, 10u);
        CHECK_EQ(out.state, VCU_DRIVE);

        in.speed_dkph = speeds[s];
        in.estop      = true;
        step(&ctx, &in, &out, 10u);
        CHECK_EQ(out.state, VCU_FAULT);
        CHECK_EQ(out.fault, VCU_FAULT_ESTOP);
        CHECK(!out.s1_close && !out.s2_close && !out.torque_enable);
        CHECK(out.buzzer);
    }
}

/** Hata kilitlidir: sebep geçse bile açık bir reset talebi olmadan çıkılmaz.  [R-A5] */
static void test_fault_is_latched(void) {
    vcu_ctx_t     ctx;
    vcu_outputs_t out;
    vcu_inputs_t  in = nominal(0u);
    vcu_state_init(&ctx, 0u);
    vcu_state_step(&ctx, &in, &out);

    in.bms_alive = false;
    step(&ctx, &in, &out, 10u);
    CHECK_EQ(out.state, VCU_FAULT);

    in.bms_alive = true; /* sebep ortadan kalktı */
    for (int i = 0; i < 100; i++) {
        step(&ctx, &in, &out, 10u);
    }
    CHECK_EQ(out.state, VCU_FAULT); /* kendi kendine çıkmadı */

    in.reset_request = true;
    step(&ctx, &in, &out, 10u);
    CHECK_EQ(out.state, VCU_STANDBY);
    CHECK_EQ(out.fault, VCU_FAULT_NONE);
}

/** Şarj ve sürüş karşılıklı kilitlidir; şarjda tork yetkisi hiç doğmaz.  [R-A10] */
static void test_charge_drive_interlock(void) {
    vcu_ctx_t     ctx;
    vcu_outputs_t out;
    vcu_inputs_t  in = nominal(0u);
    vcu_state_init(&ctx, 0u);
    vcu_state_step(&ctx, &in, &out);

    in.charge_plug = true;
    step(&ctx, &in, &out, 10u);
    CHECK_EQ(out.state, VCU_CHARGE);
    CHECK(!out.torque_enable);

    /* Şarjda sürüş butonu hiçbir şey yapmaz. */
    in.start_request = true;
    in.brake         = true;
    step(&ctx, &in, &out, 10u);
    CHECK_EQ(out.state, VCU_CHARGE);
    CHECK(!out.torque_enable);

    /* Hareket hâlinde fiş algılanırsa hata. */
    in.speed_dkph = 100u;
    step(&ctx, &in, &out, 10u);
    CHECK_EQ(out.state, VCU_FAULT);
    CHECK_EQ(out.fault, VCU_FAULT_PLUG_WHILE_MOVING);
}

/** Değişmez (invariant): torque_enable YALNIZCA DRIVE'da true olabilir.
 *  Rastgele girdi dizileriyle 20.000 adım taranır. */
static void test_invariant_torque_only_in_drive(void) {
    vcu_ctx_t     ctx;
    vcu_outputs_t out;
    vcu_inputs_t  in = nominal(0u);
    vcu_state_init(&ctx, 0u);

    uint32_t rnd       = 12345u;
    int      bad       = 0;
    int      drive_hit = 0;
    for (int i = 0; i < 20000; i++) {
        rnd               = (rnd * 1103515245u) + 12345u;
        const uint32_t r  = rnd >> 16;
        in.now_ms        += 10u;
        in.start_request  = ((r & 1u) != 0u);
        in.brake          = ((r & 2u) != 0u);
        in.charge_plug    = ((r & 4u) != 0u);
        in.estop          = ((r & 8u) == 8u) && ((r & 16u) == 16u); /* seyrek */
        in.reset_request  = ((r & 32u) != 0u);
        in.bus_voltage_dv = ((r & 64u) != 0u) ? 960u : 100u;
        in.speed_dkph     = (uint16_t)(r % 400u);
        in.apps_plausible = ((r & 128u) == 0u) || ((r & 256u) == 0u);

        vcu_state_step(&ctx, &in, &out);

        if (out.torque_enable && (out.state != VCU_DRIVE)) {
            bad++;
        }
        if (out.state == VCU_DRIVE) {
            drive_hit++;
        }
        if (out.state == VCU_FAULT) {
            if (out.s1_close || out.s2_close || out.torque_enable) {
                bad++;
            }
        }
    }
    CHECK_EQ(bad, 0);
    CHECK(drive_hit > 0); /* test gerçekten DRIVE'a uğradı mı */
}

int main(void) {
    test_happy_path();
    test_precharge_timeout();
    test_estop_wins_everywhere();
    test_fault_is_latched();
    test_charge_drive_interlock();
    test_invariant_torque_only_in_drive();
    TEST_REPORT("vcu_state");
}
