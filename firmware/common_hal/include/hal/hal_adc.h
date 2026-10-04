/** @file hal_adc.h  ADC arayüzü — portlama sınırı. Ham sayım döner; ölçekleme comm/service işi. */
#ifndef HAL_ADC_H
#define HAL_ADC_H

#include <stdbool.h>
#include <stdint.h>

typedef enum {
    HAL_ADC_APPS_A = 0,
    HAL_ADC_APPS_B,
    HAL_ADC_BRAKE_PRESSURE,
    HAL_ADC_CHANNEL_COUNT
} hal_adc_channel_t;

bool     hal_adc_init(void);
uint16_t hal_adc_read_raw(hal_adc_channel_t ch);

#endif /* HAL_ADC_H */
