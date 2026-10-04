#include "telemetry_frame.h"

#include "crc16.h"

size_t tlm_encode(const tlm_frame_t *frame, uint8_t *out, size_t out_cap) {
    if (frame->payload_len > TLM_MAX_PAYLOAD) {
        return 0u;
    }
    const size_t total = (size_t)TLM_HEADER_BYTES + frame->payload_len + TLM_CRC_BYTES;
    if (out_cap < total) {
        return 0u;
    }

    out[0] = (uint8_t)(TLM_MAGIC & 0xFFu);
    out[1] = (uint8_t)(TLM_MAGIC >> 8);
    out[2] = (uint8_t)TLM_VERSION;
    out[3] = frame->type;
    out[4] = (uint8_t)(frame->seq & 0xFFu);
    out[5] = (uint8_t)(frame->seq >> 8);
    out[6] = frame->payload_len;
    out[7] = frame->flags;

    for (uint8_t i = 0u; i < frame->payload_len; i++) {
        out[TLM_HEADER_BYTES + i] = frame->payload[i];
    }

    const uint16_t crc = crc16_update(CRC16_INIT, out, total - TLM_CRC_BYTES);
    out[total - 2u]    = (uint8_t)(crc & 0xFFu);
    out[total - 1u]    = (uint8_t)(crc >> 8);
    return total;
}

int tlm_decode(const uint8_t *in, size_t len, tlm_frame_t *out) {
    if (len < (size_t)TLM_HEADER_BYTES + TLM_CRC_BYTES) {
        return 0;
    }
    const uint16_t magic = (uint16_t)((uint16_t)in[0] | (uint16_t)((uint16_t)in[1] << 8));
    if ((magic != TLM_MAGIC) || (in[2] != (uint8_t)TLM_VERSION)) {
        return 0;
    }
    const uint8_t plen = in[6];
    if (plen > TLM_MAX_PAYLOAD) {
        return 0;
    }
    const size_t total = (size_t)TLM_HEADER_BYTES + plen + TLM_CRC_BYTES;
    if (len < total) {
        return 0;
    }

    const uint16_t want = crc16_update(CRC16_INIT, in, total - TLM_CRC_BYTES);
    const uint16_t got =
        (uint16_t)((uint16_t)in[total - 2u] | (uint16_t)((uint16_t)in[total - 1u] << 8));
    if (want != got) {
        return 0;
    }

    out->type        = in[3];
    out->seq         = (uint16_t)((uint16_t)in[4] | (uint16_t)((uint16_t)in[5] << 8));
    out->payload_len = plen;
    out->flags       = in[7];
    for (uint8_t i = 0u; i < plen; i++) {
        out->payload[i] = in[TLM_HEADER_BYTES + i];
    }
    return 1;
}
