#include "vcu_state.h"

static void enter(vcu_ctx_t *ctx, vcu_state_t s, uint32_t now_ms) {
    ctx->state          = s;
    ctx->state_entry_ms = now_ms;
}

static uint32_t elapsed(const vcu_ctx_t *ctx, uint32_t now_ms) {
    return now_ms - ctx->state_entry_ms; /* uint32 sarması kasıtlı olarak doğru çalışır */
}

/** Her durumda geçerli olan, durumdan BAĞIMSIZ hata kontrolü.
 *  Sıra önemlidir: en ağır sebep kazanır, çünkü teşhis kaydına o yazılacak. */
static vcu_fault_t scan_faults(const vcu_inputs_t *in, vcu_state_t state) {
    if (in->estop) {
        return VCU_FAULT_ESTOP;
    }
    if (!in->bms_alive) {
        return VCU_FAULT_BMS_LOST;
    }
    if (!in->bms_ok) {
        return VCU_FAULT_BMS_ERROR;
    }
    if (!in->imd_ok) {
        return VCU_FAULT_IMD;
    }
    /* Şarj fişi hareket hâlindeyken takılıysa: şarj/sürüş kilitlemesi ihlali. [R-A10] */
    if (in->charge_plug && (in->speed_dkph > VCU_STANDSTILL_DKPH)) {
        return VCU_FAULT_PLUG_WHILE_MOVING;
    }
    /* Motor sürücüsü ve pedal makullüğü yalnızca tork üretilebilen durumlarda kritiktir. */
    if ((state == VCU_READY) || (state == VCU_DRIVE)) {
        if (!in->mcu_alive) {
            return VCU_FAULT_MCU_LOST;
        }
        if (!in->apps_plausible) {
            return VCU_FAULT_APPS_IMPLAUSIBLE;
        }
    }
    return VCU_FAULT_NONE;
}

static bool precharge_done(const vcu_inputs_t *in) {
    if (in->pack_voltage_dv == 0u) {
        return false;
    }
    const uint32_t threshold =
        ((uint32_t)in->pack_voltage_dv * (uint32_t)VCU_PRECHARGE_DONE_PCT) / 100u;
    return (uint32_t)in->bus_voltage_dv >= threshold;
}

void vcu_state_init(vcu_ctx_t *ctx, uint32_t now_ms) {
    ctx->fault      = VCU_FAULT_NONE;
    ctx->prev_estop = false;
    enter(ctx, VCU_INIT, now_ms);
}

void vcu_state_step(vcu_ctx_t *ctx, const vcu_inputs_t *in, vcu_outputs_t *out) {
    const vcu_fault_t fault = scan_faults(in, ctx->state);

    /* 1) Hata her şeyi yener ve KİLİTLENİR. Kilit yalnızca araç dururken ve
     *    sebep ortadan kalkmışken, açık bir reset talebiyle açılır.  [R-A5] */
    if ((fault != VCU_FAULT_NONE) && (ctx->state != VCU_FAULT)) {
        ctx->fault = fault;
        enter(ctx, VCU_FAULT, in->now_ms);
    }

    switch (ctx->state) {
    case VCU_INIT:
        /* Tüm düğümler kendini tanıtana kadar bekle; aceleyle kontaktör kapatma yok. */
        if (in->bms_alive && in->imd_ok && in->bms_ok) {
            enter(ctx, VCU_STANDBY, in->now_ms);
        }
        break;

    case VCU_STANDBY:
        if (in->charge_plug) {
            enter(ctx, VCU_CHARGE, in->now_ms);
        } else if (in->start_request && in->brake) {
            /* Sürüşe geçiş için fren basılı olmalı — tek butonla araç kalkmaz. */
            enter(ctx, VCU_PRECHARGE, in->now_ms);
        }
        break;

    case VCU_PRECHARGE:
        if (precharge_done(in)) {
            enter(ctx, VCU_READY, in->now_ms);
        } else if (elapsed(ctx, in->now_ms) > VCU_PRECHARGE_TIMEOUT_MS) {
            ctx->fault = VCU_FAULT_PRECHARGE_TIMEOUT;
            enter(ctx, VCU_FAULT, in->now_ms);
        }
        break;

    case VCU_READY:
        /* Fren bırakılınca sürüşe geçilir; tork yetkisi yalnızca burada doğar. */
        if (!in->brake) {
            enter(ctx, VCU_DRIVE, in->now_ms);
        }
        break;

    case VCU_DRIVE:
        if (in->start_request && in->brake && (in->speed_dkph <= VCU_STANDSTILL_DKPH)) {
            enter(ctx, VCU_STANDBY, in->now_ms); /* sürücü sistemi kapattı */
        }
        break;

    case VCU_CHARGE:
        if (!in->charge_plug) {
            enter(ctx, VCU_STANDBY, in->now_ms);
        }
        break;

    case VCU_FAULT:
    default:
        if ((scan_faults(in, VCU_FAULT) == VCU_FAULT_NONE) && in->reset_request &&
            (in->speed_dkph <= VCU_STANDSTILL_DKPH) && !in->estop) {
            ctx->fault = VCU_FAULT_NONE;
            enter(ctx, VCU_STANDBY, in->now_ms);
        }
        break;
    }

    /* 2) Çıktılar TEK yerde, durumdan türetilir. Hiçbir geçiş kendi çıktısını yazmaz;
     *    böylece "bir yolda kontaktörü kapatıp dönmeyi unutmak" sınıfı hata imkânsızlaşır. */
    out->state         = ctx->state;
    out->fault         = ctx->fault;
    out->s1_close      = false;
    out->s2_close      = false;
    out->precharge     = false;
    out->torque_enable = false;
    out->buzzer        = false;

    switch (ctx->state) {
    case VCU_PRECHARGE:
        out->s2_close  = true;
        out->precharge = true;
        break;
    case VCU_READY:
        out->s1_close = true;
        out->s2_close = true;
        break;
    case VCU_DRIVE:
        out->s1_close      = true;
        out->s2_close      = true;
        out->torque_enable = true;
        break;
    case VCU_CHARGE:
        /* Şarjda kontaktör talebinin sahibi BYS'dir (K21). AKS yalnızca izin verir,
         * tork yetkisi burada hiçbir koşulda doğmaz. */
        out->s1_close = true;
        out->s2_close = true;
        break;
    case VCU_FAULT:
        out->buzzer = true;
        break;
    case VCU_INIT:
    case VCU_STANDBY:
    default:
        break;
    }

    ctx->prev_estop = in->estop;
}

const char *vcu_state_name(vcu_state_t s) {
    switch (s) {
    case VCU_INIT:      return "INIT";
    case VCU_STANDBY:   return "STANDBY";
    case VCU_PRECHARGE: return "PRECHARGE";
    case VCU_READY:     return "READY";
    case VCU_DRIVE:     return "DRIVE";
    case VCU_CHARGE:    return "CHARGE";
    case VCU_FAULT:     return "FAULT";
    default:            return "?";
    }
}
