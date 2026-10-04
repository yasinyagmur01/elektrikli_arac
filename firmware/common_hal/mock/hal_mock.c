#include "hal_mock.h"

#include "hal/hal_time.h"

#define MOCK_CAN_QUEUE 32

static uint32_t        s_now_ms;
static uint16_t        s_adc[HAL_ADC_CHANNEL_COUNT];
static bool            s_in[HAL_GPIO_IN_COUNT];
static bool            s_out[HAL_GPIO_OUT_COUNT];
static hal_can_frame_t s_rx[MOCK_CAN_QUEUE];
static uint8_t         s_rx_count;
static hal_can_frame_t s_tx[MOCK_CAN_QUEUE];
static uint8_t         s_tx_count;

/* ---- mock kontrol yüzeyi ---- */

void hal_mock_reset(void) {
    s_now_ms   = 0u;
    s_rx_count = 0u;
    s_tx_count = 0u;
    for (int i = 0; i < HAL_ADC_CHANNEL_COUNT; i++) {
        s_adc[i] = 0u;
    }
    for (int i = 0; i < HAL_GPIO_IN_COUNT; i++) {
        s_in[i] = false;
    }
    for (int i = 0; i < HAL_GPIO_OUT_COUNT; i++) {
        s_out[i] = false;
    }
}

void hal_mock_set_time_ms(uint32_t ms) { s_now_ms = ms; }
void hal_mock_advance_ms(uint32_t ms) { s_now_ms += ms; }
void hal_mock_set_adc(hal_adc_channel_t ch, uint16_t raw) { s_adc[ch] = raw; }
void hal_mock_set_input(hal_gpio_in_t pin, bool level) { s_in[pin] = level; }
bool hal_mock_get_output(hal_gpio_out_t pin) { return s_out[pin]; }

void hal_mock_inject_can(const hal_can_frame_t *frame) {
    if (s_rx_count < MOCK_CAN_QUEUE) {
        s_rx[s_rx_count++] = *frame;
    }
}

bool hal_mock_pop_sent_can(hal_can_frame_t *frame) {
    if (s_tx_count == 0u) {
        return false;
    }
    *frame = s_tx[0];
    for (uint8_t i = 1u; i < s_tx_count; i++) {
        s_tx[i - 1u] = s_tx[i];
    }
    s_tx_count--;
    return true;
}

/* ---- HAL arayüzünün PC implementasyonu ---- */

uint32_t hal_time_ms(void) { return s_now_ms; }

bool hal_adc_init(void) { return true; }
uint16_t hal_adc_read_raw(hal_adc_channel_t ch) { return s_adc[ch]; }

bool hal_gpio_init(void) { return true; }
bool hal_gpio_read(hal_gpio_in_t pin) { return s_in[pin]; }
void hal_gpio_write(hal_gpio_out_t pin, bool level) { s_out[pin] = level; }

bool hal_can_init(uint32_t bitrate_bps) {
    (void)bitrate_bps;
    return true;
}

bool hal_can_send(const hal_can_frame_t *frame) {
    if (s_tx_count >= MOCK_CAN_QUEUE) {
        return false;
    }
    s_tx[s_tx_count++] = *frame;
    return true;
}

bool hal_can_recv(hal_can_frame_t *frame) {
    if (s_rx_count == 0u) {
        return false;
    }
    *frame = s_rx[0];
    for (uint8_t i = 1u; i < s_rx_count; i++) {
        s_rx[i - 1u] = s_rx[i];
    }
    s_rx_count--;
    return true;
}

void hal_can_error_counters(uint8_t *tec, uint8_t *rec, uint32_t *bus_off_count) {
    *tec           = 0u;
    *rec           = 0u;
    *bus_off_count = 0u;
}
