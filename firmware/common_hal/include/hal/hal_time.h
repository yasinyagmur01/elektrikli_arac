/** @file hal_time.h  Zaman kaynağı — portlama sınırı. Tek referans: ms.
 *  Uygulama katmanı bu başlığı DOĞRUDAN dâhil etmez; servis katmanı (time_service) sarar. */
#ifndef HAL_TIME_H
#define HAL_TIME_H

#include <stdint.h>

uint32_t hal_time_ms(void);

#endif /* HAL_TIME_H */
