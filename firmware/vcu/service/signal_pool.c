#include "signal_pool.h"

typedef struct {
    int32_t  value;
    uint32_t stamp_ms;
    bool     ever_set;
} sig_slot_t;

static sig_slot_t s_slots[SIG_COUNT];

void sigpool_init(void) {
    for (uint16_t i = 0u; i < (uint16_t)SIG_COUNT; i++) {
        s_slots[i].value    = 0;
        s_slots[i].stamp_ms = 0u;
        s_slots[i].ever_set = false;
    }
}

void sigpool_set(sig_id_t id, int32_t value, uint32_t now_ms) {
    if ((uint16_t)id >= (uint16_t)SIG_COUNT) {
        return;
    }
    s_slots[id].value    = value;
    s_slots[id].stamp_ms = now_ms;
    s_slots[id].ever_set = true;
}

static bool is_fresh(sig_id_t id, uint32_t now_ms) {
    if (!s_slots[id].ever_set) {
        return false;
    }
    const uint32_t timeout = sig_timeout_ms(id);
    if (timeout == 0u) {
        return true; /* zaman aşımı tanımsız: statik/konfigürasyon sinyali */
    }
    return (now_ms - s_slots[id].stamp_ms) <= timeout;
}

bool sigpool_get(sig_id_t id, uint32_t now_ms, int32_t *out) {
    if (((uint16_t)id >= (uint16_t)SIG_COUNT) || !is_fresh(id, now_ms)) {
        return false;
    }
    *out = s_slots[id].value;
    return true;
}

int32_t sigpool_get_or(sig_id_t id, uint32_t now_ms, int32_t fallback) {
    int32_t v = 0;
    return sigpool_get(id, now_ms, &v) ? v : fallback;
}

uint16_t sigpool_stale_count(uint32_t now_ms) {
    uint16_t n = 0u;
    for (uint16_t i = 0u; i < (uint16_t)SIG_COUNT; i++) {
        if (!is_fresh((sig_id_t)i, now_ms)) {
            n++;
        }
    }
    return n;
}
