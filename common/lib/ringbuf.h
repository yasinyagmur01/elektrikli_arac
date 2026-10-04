/** @file ringbuf.h  Sabit boyutlu, dinamik tahsissiz dairesel tampon (bayt).
 *  Kayıt servisi ve CAN/UART kuyrukları için. Tek üretici + tek tüketici varsayımı. */
#ifndef COMMON_LIB_RINGBUF_H
#define COMMON_LIB_RINGBUF_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint8_t *buf;
    size_t   cap;
    size_t   head;
    size_t   tail;
    size_t   count;
    uint32_t overflow_count; /**< teşhiste ve telemetride görünür */
} ringbuf_t;

void   ringbuf_init(ringbuf_t *rb, uint8_t *storage, size_t cap);
bool   ringbuf_push(ringbuf_t *rb, uint8_t byte);
bool   ringbuf_pop(ringbuf_t *rb, uint8_t *out);
size_t ringbuf_count(const ringbuf_t *rb);
void   ringbuf_reset(ringbuf_t *rb);

#endif /* COMMON_LIB_RINGBUF_H */
