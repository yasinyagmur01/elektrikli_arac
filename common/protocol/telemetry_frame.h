/** @file telemetry_frame.h
 *  Telemetri çerçeve tanımı — araç tarafı (C) ile yer istasyonu (Python) ortak sözleşmesi.
 *
 *  Mimari planı §5.3: telemetri TEK YÖNLÜDÜR. Araçta komut ayrıştırıcı YOKTUR.
 *  Merkezden gelebilecek tek şey ACK'tir ve o da sadece link_state'i güncelleyebilir.
 *  Bu dosyada bilerek hiçbir "komut" mesaj tipi tanımlı değildir.  [R-A14]
 */
#ifndef COMMON_PROTOCOL_TELEMETRY_FRAME_H
#define COMMON_PROTOCOL_TELEMETRY_FRAME_H

#include <stddef.h>
#include <stdint.h>

#define TLM_MAGIC        0x5445u /* "TE" */
#define TLM_VERSION      1u
#define TLM_MAX_PAYLOAD  64u
#define TLM_HEADER_BYTES 8u
#define TLM_CRC_BYTES    2u

/** Çerçeve tipleri. Yalnızca araç->merkez yönünde veri; TLM_TYPE_ACK merkez->araç. */
typedef enum {
    TLM_TYPE_HEARTBEAT = 0x01,
    TLM_TYPE_STATE     = 0x02,
    TLM_TYPE_ENERGY    = 0x03,
    TLM_TYPE_BMS       = 0x04,
    TLM_TYPE_GAP_LOG   = 0x05, /**< kesinti penceresi kaydı özeti */
    TLM_TYPE_ACK       = 0x7F  /**< merkez->araç; link_state dışında HİÇBİR etkisi yok */
} tlm_type_t;

/** Tel üzerindeki düzen (little-endian):
 *  [0..1] magic | [2] version | [3] type | [4..5] seq | [6] payload_len | [7] flags
 *  [8..]  payload | son 2 bayt CRC-16/CCITT-FALSE (baştan payload sonuna kadar) */
typedef struct {
    uint8_t  type;
    uint16_t seq;
    uint8_t  flags;
    uint8_t  payload[TLM_MAX_PAYLOAD];
    uint8_t  payload_len;
} tlm_frame_t;

/** Çerçeveyi out'a serileştirir. Dönüş: yazılan bayt sayısı, 0 = hata (yer yok / uzunluk). */
size_t tlm_encode(const tlm_frame_t *frame, uint8_t *out, size_t out_cap);

/** Serileştirilmiş çerçeveyi ayrıştırır. Dönüş: 1 = geçerli, 0 = magic/sürüm/CRC hatası. */
int tlm_decode(const uint8_t *in, size_t len, tlm_frame_t *out);

#endif /* COMMON_PROTOCOL_TELEMETRY_FRAME_H */
