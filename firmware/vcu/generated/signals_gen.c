/* OTOMATİK ÜRETİLDİ — common/signals.yaml'ı düzenleyin, bu dosyayı DEĞİL. */
#include "signals_gen.h"

static const uint32_t s_timeout_ms[SIG_COUNT] = {
    300u, /* pack_voltage */
    300u, /* pack_current */
    300u, /* soc */
    300u, /* bms_state */
    300u, /* bms_dcl */
    300u, /* bms_ccl */
    600u, /* min_cell_voltage */
    600u, /* max_cell_voltage */
    600u, /* min_cell_temp */
    600u, /* max_cell_temp */
    1500u, /* bms_fault_flags */
    1500u, /* contactor_feedback */
    1500u, /* balancing_active */
    300u, /* charge_permit */
    300u, /* charge_target_voltage */
    300u, /* charge_target_current */
    30u, /* apps_a */
    30u, /* apps_b */
    30u, /* brake_switch */
    30u, /* apps_valid */
    30u, /* estop */
    300u, /* wheel_speed */
    300u, /* distance */
    300u, /* lap_count */
    600u, /* energy_used */
    600u, /* energy_regen */
    600u, /* power_now */
    150u, /* vcu_state */
    150u, /* fault_class */
    150u, /* charge_plug_a */
    150u, /* charge_plug_b */
    150u, /* reverse_switch */
    150u, /* drive_mode_switch */
    1500u, /* calibration_lock */
    150u, /* motor_speed */
    150u, /* motor_torque_actual */
    150u, /* motor_temp */
    150u, /* mcu_fault */
    150u, /* torque_cmd */
    3000u, /* iso_resistance */
    3000u, /* imd_state */
    1500u, /* obc_voltage */
    1500u, /* obc_current */
    1500u, /* obc_fault */
    30u, /* s1_cmd */
    30u, /* s2_cmd */
    30u, /* precharge_cmd */
    300u, /* buzzer_cmd */
    1500u, /* fan_pwm */
    3000u, /* imd_relay_cmd */
    1500u, /* headlight_cmd */
    1500u, /* horn_cmd */
    3000u, /* gps_speed */
    3000u, /* gps_fix */
    300u, /* link_state */
    300u, /* gap_log_active */
};

static const char *const s_names[SIG_COUNT] = {
    "pack_voltage",
    "pack_current",
    "soc",
    "bms_state",
    "bms_dcl",
    "bms_ccl",
    "min_cell_voltage",
    "max_cell_voltage",
    "min_cell_temp",
    "max_cell_temp",
    "bms_fault_flags",
    "contactor_feedback",
    "balancing_active",
    "charge_permit",
    "charge_target_voltage",
    "charge_target_current",
    "apps_a",
    "apps_b",
    "brake_switch",
    "apps_valid",
    "estop",
    "wheel_speed",
    "distance",
    "lap_count",
    "energy_used",
    "energy_regen",
    "power_now",
    "vcu_state",
    "fault_class",
    "charge_plug_a",
    "charge_plug_b",
    "reverse_switch",
    "drive_mode_switch",
    "calibration_lock",
    "motor_speed",
    "motor_torque_actual",
    "motor_temp",
    "mcu_fault",
    "torque_cmd",
    "iso_resistance",
    "imd_state",
    "obc_voltage",
    "obc_current",
    "obc_fault",
    "s1_cmd",
    "s2_cmd",
    "precharge_cmd",
    "buzzer_cmd",
    "fan_pwm",
    "imd_relay_cmd",
    "headlight_cmd",
    "horn_cmd",
    "gps_speed",
    "gps_fix",
    "link_state",
    "gap_log_active",
};

static const uint8_t s_safety[SIG_COUNT] = {
    2u, /* pack_voltage */
    2u, /* pack_current */
    1u, /* soc */
    2u, /* bms_state */
    2u, /* bms_dcl */
    2u, /* bms_ccl */
    2u, /* min_cell_voltage */
    2u, /* max_cell_voltage */
    1u, /* min_cell_temp */
    2u, /* max_cell_temp */
    2u, /* bms_fault_flags */
    2u, /* contactor_feedback */
    0u, /* balancing_active */
    2u, /* charge_permit */
    2u, /* charge_target_voltage */
    2u, /* charge_target_current */
    2u, /* apps_a */
    2u, /* apps_b */
    2u, /* brake_switch */
    2u, /* apps_valid */
    2u, /* estop */
    1u, /* wheel_speed */
    0u, /* distance */
    1u, /* lap_count */
    0u, /* energy_used */
    0u, /* energy_regen */
    1u, /* power_now */
    2u, /* vcu_state */
    2u, /* fault_class */
    2u, /* charge_plug_a */
    2u, /* charge_plug_b */
    1u, /* reverse_switch */
    1u, /* drive_mode_switch */
    1u, /* calibration_lock */
    2u, /* motor_speed */
    1u, /* motor_torque_actual */
    2u, /* motor_temp */
    2u, /* mcu_fault */
    2u, /* torque_cmd */
    2u, /* iso_resistance */
    2u, /* imd_state */
    2u, /* obc_voltage */
    2u, /* obc_current */
    2u, /* obc_fault */
    2u, /* s1_cmd */
    2u, /* s2_cmd */
    2u, /* precharge_cmd */
    2u, /* buzzer_cmd */
    1u, /* fan_pwm */
    2u, /* imd_relay_cmd */
    0u, /* headlight_cmd */
    0u, /* horn_cmd */
    1u, /* gps_speed */
    0u, /* gps_fix */
    1u, /* link_state */
    1u, /* gap_log_active */
};

uint32_t sig_timeout_ms(sig_id_t id) {
    return (id < SIG_COUNT) ? s_timeout_ms[id] : 0u;
}

const char *sig_name(sig_id_t id) {
    return (id < SIG_COUNT) ? s_names[id] : "?";
}

uint8_t sig_safety(sig_id_t id) {
    return (id < SIG_COUNT) ? s_safety[id] : 0u;
}
