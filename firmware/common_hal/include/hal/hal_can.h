/** @file hal_can.h  CAN sürücü arayüzü — portlama sınırı.
 *  Burada yalnızca BİLDİRİM vardır; satıcı başlığı yoktur. Gerçek port
 *  firmware/common_hal/port/<mcu>/ altına, PC karşılığı mock/ altına yazılır. */
#ifndef HAL_CAN_H
#define HAL_CAN_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint32_t id;
    uint8_t  dlc;
    uint8_t  data[8];
    uint32_t timestamp_ms;
} hal_can_frame_t;

bool hal_can_init(uint32_t bitrate_bps);
bool hal_can_send(const hal_can_frame_t *frame);
bool hal_can_recv(hal_can_frame_t *frame);

/** Teşhis: TEC/REC ve bus-off sayacı telemetride görünür.  [R-C1] */
void hal_can_error_counters(uint8_t *tec, uint8_t *rec, uint32_t *bus_off_count);

#endif /* HAL_CAN_H */
