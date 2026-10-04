/** @file crc16.h  CRC-16/CCITT-FALSE. Telemetri çerçevesi ve flash parametre bloğu kullanır. */
#ifndef COMMON_LIB_CRC16_H
#define COMMON_LIB_CRC16_H

#include <stddef.h>
#include <stdint.h>

#define CRC16_INIT 0xFFFFu

/** Artımlı CRC. Tek seferlik kullanım: crc16_update(CRC16_INIT, buf, len). */
uint16_t crc16_update(uint16_t crc, const uint8_t *data, size_t len);

#endif /* COMMON_LIB_CRC16_H */
