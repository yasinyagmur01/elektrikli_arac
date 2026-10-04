#include "torque_limiter.h"

static int32_t abs_diff(int32_t a, int32_t b) { return (a > b) ? (a - b) : (b - a); }

/** Verilen güç sınırı altında izin verilen en büyük torku bulur.
 *  P[W] = T[mNm] * w[mrad/s] * 1e-6  ->  T_max = P * 1e6 / w  */
static int32_t torque_for_power(int32_t power_w, int32_t speed_mrad_s) {
    if (speed_mrad_s <= 0) {
        return INT32_MAX; /* duruşta güç sıfırdır; sınırlayan şey akım limitidir (donanımda) */
    }
    const int64_t t = ((int64_t)power_w * 1000000LL) / (int64_t)speed_mrad_s;
    return (t > (int64_t)INT32_MAX) ? INT32_MAX : (int32_t)t;
}

void tq_init(tq_ctx_t *ctx) {
    ctx->implausible_since_ms = 0u;
    ctx->implausible_latched  = false;
}

void tq_step(tq_ctx_t *ctx, const tq_inputs_t *in, tq_outputs_t *out) {
    /* 1) APPS makullük — zaman penceresiyle, tek örnekle değil. */
    const bool diff_bad =
        abs_diff((int32_t)in->apps_a_pct, (int32_t)in->apps_b_pct) > TQ_APPS_DIFF_MAX_PCT;

    if (diff_bad) {
        if (ctx->implausible_since_ms == 0u) {
            ctx->implausible_since_ms = in->now_ms;
            if (ctx->implausible_since_ms == 0u) {
                ctx->implausible_since_ms = 1u; /* 0 "ihlal yok" anlamını taşıyor */
            }
        } else if ((in->now_ms - ctx->implausible_since_ms) >= TQ_APPS_FAULT_MS) {
            ctx->implausible_latched = true;
        }
    } else {
        ctx->implausible_since_ms = 0u;
        /* Kilit kendi kendine açılmaz: pedal tam bırakılmadan tork geri gelmez. */
        if (in->apps_a_pct == 0u && in->apps_b_pct == 0u) {
            ctx->implausible_latched = false;
        }
    }

    out->apps_implausible = ctx->implausible_latched;
    out->power_limited    = false;

    /* 2) Yetki kapıları. Herhangi biri kapalıysa tork sıfırdır — tartışma yok. */
    if (!in->torque_enable || ctx->implausible_latched || in->brake) {
        out->torque_cmd_mnm = 0;
        return;
    }

    /* 3) Pedal isteği: iki kanalın KÜÇÜĞÜ alınır (güvenli taraf). */
    const uint8_t pedal_pct = (in->apps_a_pct < in->apps_b_pct) ? in->apps_a_pct : in->apps_b_pct;
    int32_t requested = (int32_t)(((int64_t)in->max_torque_mnm * (int64_t)pedal_pct) / 100LL);

    /* 4) Güç sınırları: kural limiti ve BYS'nin anlık deşarj limiti. */
    int32_t power_cap_w = TQ_POWER_LIMIT_W;
    if ((in->bms_dcl_w > 0) && (in->bms_dcl_w < power_cap_w)) {
        power_cap_w = in->bms_dcl_w;
    }
    const int32_t torque_cap = torque_for_power(power_cap_w, in->motor_speed_mrad_s);
    if (requested > torque_cap) {
        requested          = torque_cap;
        out->power_limited = true;
    }

    out->torque_cmd_mnm = requested;
}
