/** @file hal_gpio.h  Dijital giriş/çıkış arayüzü — portlama sınırı. */
#ifndef HAL_GPIO_H
#define HAL_GPIO_H

#include <stdbool.h>

typedef enum {
    HAL_GPIO_IN_BRAKE_SWITCH = 0,
    HAL_GPIO_IN_ESTOP,
    HAL_GPIO_IN_REVERSE_SWITCH,
    HAL_GPIO_IN_CHARGE_PLUG_A,
    HAL_GPIO_IN_CHARGE_PLUG_B,
    HAL_GPIO_IN_COUNT
} hal_gpio_in_t;

typedef enum {
    HAL_GPIO_OUT_S1 = 0,
    HAL_GPIO_OUT_S2,
    HAL_GPIO_OUT_PRECHARGE,
    HAL_GPIO_OUT_BUZZER,
    HAL_GPIO_OUT_COUNT
} hal_gpio_out_t;

bool hal_gpio_init(void);
bool hal_gpio_read(hal_gpio_in_t pin);
void hal_gpio_write(hal_gpio_out_t pin, bool level);

#endif /* HAL_GPIO_H */
