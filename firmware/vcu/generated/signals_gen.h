/* OTOMATİK ÜRETİLDİ — common/signals.yaml'ı düzenleyin, bu dosyayı DEĞİL. */
#ifndef SIGNALS_GEN_H
#define SIGNALS_GEN_H

#include <stdint.h>

typedef enum {
    SIG_PACK_VOLTAGE, /**< V (ölçek 0.1), bms -> vcu,telemetry,hmi, critical */
    SIG_PACK_CURRENT, /**< A (ölçek 0.1), bms -> vcu,telemetry,hmi, critical */
    SIG_SOC, /**< % (ölçek 0.5), bms -> vcu,telemetry,hmi, warn */
    SIG_BMS_STATE, /**< enum (ölçek 1.0), bms -> vcu,telemetry, critical */
    SIG_BMS_DCL, /**< W (ölçek 1.0), bms -> vcu, critical */
    SIG_BMS_CCL, /**< W (ölçek 1.0), bms -> vcu,obc, critical */
    SIG_MIN_CELL_VOLTAGE, /**< V (ölçek 0.001), bms -> vcu,telemetry, critical */
    SIG_MAX_CELL_VOLTAGE, /**< V (ölçek 0.001), bms -> vcu,telemetry, critical */
    SIG_MIN_CELL_TEMP, /**< degC (ölçek 0.1), bms -> vcu,telemetry,hmi, warn */
    SIG_MAX_CELL_TEMP, /**< degC (ölçek 0.1), bms -> vcu,telemetry,hmi, critical */
    SIG_BMS_FAULT_FLAGS, /**< bitfield (ölçek 1.0), bms -> vcu,telemetry,hmi, critical */
    SIG_CONTACTOR_FEEDBACK, /**< bitfield (ölçek 1.0), bms -> vcu,telemetry, critical */
    SIG_BALANCING_ACTIVE, /**< bool (ölçek 1.0), bms -> telemetry,hmi, none */
    SIG_CHARGE_PERMIT, /**< bool (ölçek 1.0), bms -> obc,vcu, critical */
    SIG_CHARGE_TARGET_VOLTAGE, /**< V (ölçek 0.1), bms -> obc, critical */
    SIG_CHARGE_TARGET_CURRENT, /**< A (ölçek 0.1), bms -> obc, critical */
    SIG_APPS_A, /**< % (ölçek 1.0), vcu -> vcu,telemetry, critical */
    SIG_APPS_B, /**< % (ölçek 1.0), vcu -> vcu,telemetry, critical */
    SIG_BRAKE_SWITCH, /**< bool (ölçek 1.0), vcu -> vcu,telemetry,hmi, critical */
    SIG_APPS_VALID, /**< bool (ölçek 1.0), vcu -> telemetry,hmi, critical */
    SIG_ESTOP, /**< bool (ölçek 1.0), vcu -> vcu, critical */
    SIG_WHEEL_SPEED, /**< km/h (ölçek 0.1), vcu -> vcu,telemetry,hmi, warn */
    SIG_DISTANCE, /**< m (ölçek 1.0), vcu -> telemetry,hmi, none */
    SIG_LAP_COUNT, /**< tur (ölçek 1.0), vcu -> telemetry,hmi, warn */
    SIG_ENERGY_USED, /**< Wh (ölçek 1.0), vcu -> telemetry,hmi, none */
    SIG_ENERGY_REGEN, /**< Wh (ölçek 1.0), vcu -> telemetry,hmi, none */
    SIG_POWER_NOW, /**< W (ölçek 1.0), vcu -> telemetry,hmi, warn */
    SIG_VCU_STATE, /**< enum (ölçek 1.0), vcu -> telemetry,hmi,bms, critical */
    SIG_FAULT_CLASS, /**< enum (ölçek 1.0), vcu -> telemetry,hmi, critical */
    SIG_CHARGE_PLUG_A, /**< bool (ölçek 1.0), vcu -> vcu,bms, critical */
    SIG_CHARGE_PLUG_B, /**< bool (ölçek 1.0), vcu -> vcu,bms, critical */
    SIG_REVERSE_SWITCH, /**< bool (ölçek 1.0), vcu -> vcu, warn */
    SIG_DRIVE_MODE_SWITCH, /**< enum (ölçek 1.0), vcu -> vcu, warn */
    SIG_CALIBRATION_LOCK, /**< bool (ölçek 1.0), vcu -> vcu, warn */
    SIG_MOTOR_SPEED, /**< rad/s (ölçek 0.05), mcu -> vcu,telemetry, critical */
    SIG_MOTOR_TORQUE_ACTUAL, /**< Nm (ölçek 0.1), mcu -> vcu,telemetry, warn */
    SIG_MOTOR_TEMP, /**< degC (ölçek 1.0), mcu -> vcu,telemetry,hmi, critical */
    SIG_MCU_FAULT, /**< bitfield (ölçek 1.0), mcu -> vcu,telemetry, critical */
    SIG_TORQUE_CMD, /**< Nm (ölçek 0.1), vcu -> mcu,telemetry, critical */
    SIG_ISO_RESISTANCE, /**< kohm (ölçek 1.0), imd -> vcu,telemetry,hmi, critical */
    SIG_IMD_STATE, /**< enum (ölçek 1.0), imd -> vcu,telemetry, critical */
    SIG_OBC_VOLTAGE, /**< V (ölçek 0.1), obc -> bms,telemetry, critical */
    SIG_OBC_CURRENT, /**< A (ölçek 0.1), obc -> bms,telemetry, critical */
    SIG_OBC_FAULT, /**< bitfield (ölçek 1.0), obc -> bms,telemetry, critical */
    SIG_S1_CMD, /**< bool (ölçek 1.0), bms -> contactor, critical */
    SIG_S2_CMD, /**< bool (ölçek 1.0), bms -> contactor, critical */
    SIG_PRECHARGE_CMD, /**< bool (ölçek 1.0), bms -> contactor, critical */
    SIG_BUZZER_CMD, /**< bool (ölçek 1.0), bms -> buzzer, critical */
    SIG_FAN_PWM, /**< % (ölçek 1.0), bms -> fan, warn */
    SIG_IMD_RELAY_CMD, /**< bitfield (ölçek 1.0), imd -> imd, critical */
    SIG_HEADLIGHT_CMD, /**< bool (ölçek 1.0), vcu -> lighting, none */
    SIG_HORN_CMD, /**< bool (ölçek 1.0), vcu -> horn, none */
    SIG_GPS_SPEED, /**< km/h (ölçek 0.1), telemetry -> telemetry, warn */
    SIG_GPS_FIX, /**< enum (ölçek 1.0), telemetry -> telemetry, none */
    SIG_LINK_STATE, /**< enum (ölçek 1.0), telemetry -> telemetry,hmi, warn */
    SIG_GAP_LOG_ACTIVE, /**< bool (ölçek 1.0), telemetry -> telemetry,hmi, warn */
    SIG_COUNT
} sig_id_t;

/** Sinyalin geçerlilik süresi (ms). 0 = zaman aşımı uygulanmaz. */
uint32_t sig_timeout_ms(sig_id_t id);

/** Sinyal adı — teşhis ve kayıt başlıkları için. */
const char *sig_name(sig_id_t id);

/** Güvenlik sınıfı: 0=none 1=warn 2=critical. */
uint8_t sig_safety(sig_id_t id);

#endif /* SIGNALS_GEN_H */
