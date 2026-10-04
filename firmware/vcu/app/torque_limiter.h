/** @file torque_limiter.h  Tork zinciri sınırlayıcıları — SAF uygulama katmanı.
 *
 *  Mimari planı §5.1.1. Üç katmanlı 5 kW savunmasının YAZILIM katmanı burasıdır;
 *  diğer ikisi motor sürücüsünün donanımsal akım limiti ve sigorta seçimidir.  [R-A7]
 *
 *  Sabit noktalı: tork mNm, güç W, hız 0,1 km/h, açısal hız mrad/s. Kayan nokta yok.
 */
#ifndef TORQUE_LIMITER_H
#define TORQUE_LIMITER_H

#include <stdbool.h>
#include <stdint.h>

/** Kural 5000 W; hedef 4500 W. Fark, ölçüm gecikmesi ve salınım payıdır. */
#define TQ_POWER_LIMIT_W 4500
/** APPS iki kanalı arasındaki kabul edilebilir fark (yüzde puan). */
#define TQ_APPS_DIFF_MAX_PCT 10
/** Makullük ihlali bu süreden uzun sürerse tork sıfırlanır (kural: 100 ms).  [R-C3] */
#define TQ_APPS_FAULT_MS 100u

typedef struct {
    uint32_t implausible_since_ms;
    bool     implausible_latched;
} tq_ctx_t;

typedef struct {
    uint32_t now_ms;
    uint8_t  apps_a_pct;     /**< 0..100 */
    uint8_t  apps_b_pct;     /**< 0..100 */
    bool     brake;          /**< fren basılı → gaz yok sayılır */
    bool     torque_enable;  /**< durum makinesinden gelir */
    int32_t  motor_speed_mrad_s;
    int32_t  max_torque_mnm; /**< motorun/sürücünün tepe torku */
    int32_t  bms_dcl_w;      /**< BYS'nin izin verdiği deşarj gücü (0 = bilinmiyor → sınırlama yok) */
} tq_inputs_t;

typedef struct {
    int32_t torque_cmd_mnm;
    bool    apps_implausible;
    bool    power_limited;
} tq_outputs_t;

void tq_init(tq_ctx_t *ctx);
void tq_step(tq_ctx_t *ctx, const tq_inputs_t *in, tq_outputs_t *out);

#endif /* TORQUE_LIMITER_H */
