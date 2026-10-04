/** Telemetri çerçevesi ve CRC testleri. Bozulma tespiti burada kanıtlanır.  [R-A4] */
#include "crc16.h"
#include "ringbuf.h"
#include "telemetry_frame.h"
#include "test_util.h"

static void test_crc_known_vector(void) {
    /* CRC-16/CCITT-FALSE("123456789") = 0x29B1 — standart doğrulama vektörü */
    const uint8_t v[] = {'1', '2', '3', '4', '5', '6', '7', '8', '9'};
    CHECK_EQ(crc16_update(CRC16_INIT, v, sizeof(v)), 0x29B1u);
}

static void test_roundtrip(void) {
    tlm_frame_t in = {0};
    in.type        = TLM_TYPE_STATE;
    in.seq         = 1234u;
    in.flags       = 0x01u;
    in.payload_len = 4u;
    for (uint8_t i = 0u; i < 4u; i++) {
        in.payload[i] = (uint8_t)(i + 1u);
    }

    uint8_t      buf[128];
    const size_t n = tlm_encode(&in, buf, sizeof(buf));
    CHECK_EQ(n, (size_t)TLM_HEADER_BYTES + 4u + TLM_CRC_BYTES);

    tlm_frame_t out = {0};
    CHECK_EQ(tlm_decode(buf, n, &out), 1);
    CHECK_EQ(out.type, in.type);
    CHECK_EQ(out.seq, in.seq);
    CHECK_EQ(out.payload_len, in.payload_len);
    CHECK_EQ(out.payload[3], 4);
}

static void test_single_bit_corruption_detected(void) {
    tlm_frame_t in = {0};
    in.type        = TLM_TYPE_ENERGY;
    in.seq         = 7u;
    in.payload_len = 8u;

    uint8_t      buf[128];
    const size_t n = tlm_encode(&in, buf, sizeof(buf));

    /* Her bayttaki her biti tek tek bozup hepsinin yakalandığını kanıtla. */
    int missed = 0;
    for (size_t i = 0u; i < n; i++) {
        for (uint8_t b = 0u; b < 8u; b++) {
            buf[i] ^= (uint8_t)(1u << b);
            tlm_frame_t out = {0};
            if (tlm_decode(buf, n, &out) == 1) {
                missed++;
            }
            buf[i] ^= (uint8_t)(1u << b);
        }
    }
    CHECK_EQ(missed, 0);
}

static void test_truncated_frame_rejected(void) {
    tlm_frame_t in = {0};
    in.type        = TLM_TYPE_HEARTBEAT;
    in.payload_len = 6u;
    uint8_t      buf[128];
    const size_t n  = tlm_encode(&in, buf, sizeof(buf));
    tlm_frame_t  out = {0};
    for (size_t len = 0u; len < n; len++) {
        CHECK_EQ(tlm_decode(buf, len, &out), 0);
    }
}

static void test_ringbuf(void) {
    uint8_t   storage[4];
    ringbuf_t rb;
    ringbuf_init(&rb, storage, sizeof(storage));

    for (uint8_t i = 0u; i < 4u; i++) {
        CHECK(ringbuf_push(&rb, i));
    }
    CHECK(!ringbuf_push(&rb, 9u)); /* dolu */
    CHECK_EQ(rb.overflow_count, 1);

    uint8_t v = 0u;
    CHECK(ringbuf_pop(&rb, &v));
    CHECK_EQ(v, 0);
    CHECK_EQ(ringbuf_count(&rb), 3);
    CHECK(ringbuf_push(&rb, 9u)); /* yer açıldı, sarma çalışıyor */
}

int main(void) {
    test_crc_known_vector();
    test_roundtrip();
    test_single_bit_corruption_detected();
    test_truncated_frame_rejected();
    test_ringbuf();
    TEST_REPORT("protocol");
}
