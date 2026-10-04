/** @file signal_pool.h  Sinyal havuzu — servis katmanı.
 *
 *  Mimari planı §4.3.2 kural 3: "Hiçbir sinyal çıplak tüketilmez. Her sinyalin bir
 *  valid bayrağı ve bir yaşı vardır. Eski veri = yok veri."
 *
 *  Uygulama katmanı CAN, ölçek, ofset bilmez; buradan yalnızca
 *  "değer + geçerli mi" ikilisini alır.
 */
#ifndef SIGNAL_POOL_H
#define SIGNAL_POOL_H

#include <stdbool.h>
#include <stdint.h>

#include "signals_gen.h" /* üretilmiş: sinyal kimlikleri ve zaman aşımı tablosu */

void sigpool_init(void);

/** Haberleşme katmanı yeni değer geldiğinde çağırır. */
void sigpool_set(sig_id_t id, int32_t value, uint32_t now_ms);

/** Uygulama katmanı okur. Zaman aşımına uğramışsa false döner ve *out'a dokunmaz. */
bool sigpool_get(sig_id_t id, uint32_t now_ms, int32_t *out);

/** Zaman aşımı hâlinde kullanılacak güvenli varsayımla okuma. */
int32_t sigpool_get_or(sig_id_t id, uint32_t now_ms, int32_t fallback);

/** Teşhis: kaç sinyal şu an zaman aşımında (telemetride ve ekranda görünür). */
uint16_t sigpool_stale_count(uint32_t now_ms);

#endif /* SIGNAL_POOL_H */
