#include "ringbuf.h"

void ringbuf_init(ringbuf_t *rb, uint8_t *storage, size_t cap) {
    rb->buf            = storage;
    rb->cap            = cap;
    rb->head           = 0u;
    rb->tail           = 0u;
    rb->count          = 0u;
    rb->overflow_count = 0u;
}

bool ringbuf_push(ringbuf_t *rb, uint8_t byte) {
    if (rb->count >= rb->cap) {
        rb->overflow_count++;
        return false;
    }
    rb->buf[rb->head] = byte;
    rb->head          = (rb->head + 1u) % rb->cap;
    rb->count++;
    return true;
}

bool ringbuf_pop(ringbuf_t *rb, uint8_t *out) {
    if (rb->count == 0u) {
        return false;
    }
    *out     = rb->buf[rb->tail];
    rb->tail = (rb->tail + 1u) % rb->cap;
    rb->count--;
    return true;
}

size_t ringbuf_count(const ringbuf_t *rb) { return rb->count; }

void ringbuf_reset(ringbuf_t *rb) {
    rb->head  = 0u;
    rb->tail  = 0u;
    rb->count = 0u;
}
