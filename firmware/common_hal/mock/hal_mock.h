/** @file hal_mock.h  PC'de testlerin HAL'i sürmek için kullandığı kontrol yüzeyi.
 *  Yalnızca tests/ ve tools/hil/ bu başlığı kullanır; firmware kodu ASLA kullanmaz. */
#ifndef HAL_MOCK_H
#define HAL_MOCK_H

#include <stdbool.h>
#include <stdint.h>

#include "hal/hal_adc.h"
#include "hal/hal_can.h"
#include "hal/hal_gpio.h"

void hal_mock_reset(void);
void hal_mock_set_time_ms(uint32_t ms);
void hal_mock_advance_ms(uint32_t ms);
void hal_mock_set_adc(hal_adc_channel_t ch, uint16_t raw);
void hal_mock_set_input(hal_gpio_in_t pin, bool level);
bool hal_mock_get_output(hal_gpio_out_t pin);
void hal_mock_inject_can(const hal_can_frame_t *frame);
bool hal_mock_pop_sent_can(hal_can_frame_t *frame);

#endif /* HAL_MOCK_H */
