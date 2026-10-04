/** @file vcu_state.h  AKS araç durum makinesi — SAF uygulama katmanı.
 *
 *  Bu dosya ve .c karşılığı donanım, RTOS, CAN, zaman kesmesi BİLMEZ. Tek giriş
 *  noktası vcu_state_step(): girdi yapısını alır, çıktı yapısını yazar. Bu sayede
 *  PC'de milisaniye hassasiyetinde ve 1000x hızlı test edilebilir.  [R-D3]
 *
 *  Güvenlik notu: buradaki mantık, mimari planı §4.4'teki iki katmanın YAZILIM
 *  katmanıdır. Donanım zinciri (acil stop kontağı, sıcaklık kesmesi, sigorta)
 *  bundan bağımsız olarak her koşulda görevini yapar.  [R-A8, A10, A11, A18]
 */
#ifndef VCU_STATE_H
#define VCU_STATE_H

#include <stdbool.h>
#include <stdint.h>

typedef enum {
    VCU_INIT = 0,
    VCU_STANDBY,
    VCU_PRECHARGE,
    VCU_READY,
    VCU_DRIVE,
    VCU_CHARGE,
    VCU_FAULT,
    VCU_STATE_COUNT
} vcu_state_t;

typedef enum {
    VCU_FAULT_NONE = 0,
    VCU_FAULT_ESTOP,
    VCU_FAULT_BMS_LOST,
    VCU_FAULT_BMS_ERROR,
    VCU_FAULT_IMD,
    VCU_FAULT_MCU_LOST,
    VCU_FAULT_APPS_IMPLAUSIBLE,
    VCU_FAULT_PRECHARGE_TIMEOUT,
    VCU_FAULT_PLUG_WHILE_MOVING,
    VCU_FAULT_CONTACTOR_WELD
} vcu_fault_t;

/** Tüm girdiler fiziksel birimdedir ve HER BİRİ zaten geçerlilik süzgecinden geçmiştir
 *  (bkz. service/signal_pool.h). "Eski veri = yok veri" kuralı burada değil orada uygulanır. */
typedef struct {
    uint32_t now_ms;

    bool bms_alive;  /**< kalp atışı 3 periyot içinde duyuldu mu */
    bool bms_ok;     /**< BYS hata bayrağı yok */
    bool imd_ok;     /**< izolasyon direnci eşiğin üstünde */
    bool mcu_alive;  /**< motor sürücüsü kalp atışı */

    bool estop;          /**< acil durdurma basılı */
    bool brake;          /**< fren anahtarı (yazılım kontağı) */
    bool start_request;  /**< sürüşe hazır butonu */
    bool reset_request;  /**< hata kilidini açma talebi */
    bool charge_plug;    /**< A ve B kanalları birlikte doğrulanmış  [K-22] */
    bool apps_plausible; /**< iki pedal kanalı tutarlı  [R-C3] */

    bool contactor_fb_closed; /**< yardımcı kontaktan geri besleme (yapışma tespiti) */

    uint16_t pack_voltage_dv; /**< 0,1 V */
    uint16_t bus_voltage_dv;  /**< 0,1 V — preşarj tamamlanma ölçütü */
    uint16_t speed_dkph;      /**< 0,1 km/h */
} vcu_inputs_t;

typedef struct {
    vcu_state_t state;
    vcu_fault_t fault;
    bool        s1_close;      /**< ana kontaktör talebi (fail-safe NO) */
    bool        s2_close;      /**< ikinci kontaktör talebi */
    bool        precharge;     /**< preşarj rölesi */
    bool        torque_enable; /**< YALNIZCA VCU_DRIVE'da true olabilir */
    bool        buzzer;
} vcu_outputs_t;

typedef struct {
    vcu_state_t state;
    vcu_fault_t fault;
    uint32_t    state_entry_ms;
    bool        prev_estop;
} vcu_ctx_t;

/** Preşarj için izin verilen süre; aşılırsa kontaktör yapışması/kısa devre şüphesi. */
#define VCU_PRECHARGE_TIMEOUT_MS 2000u
/** Preşarjın "tamamlandı" sayılması için bara geriliminin paket geriliminin yüzdesi. */
#define VCU_PRECHARGE_DONE_PCT 95u
/** Bu hızın altı "araç durdu" sayılır (0,1 km/h birimiyle = 0,5 km/h). */
#define VCU_STANDSTILL_DKPH 5u

void vcu_state_init(vcu_ctx_t *ctx, uint32_t now_ms);

/** Tek adım. Çağrı periyodu 10 ms (task_safety) varsayılır ama mantık periyoda bağlı değildir. */
void vcu_state_step(vcu_ctx_t *ctx, const vcu_inputs_t *in, vcu_outputs_t *out);

const char *vcu_state_name(vcu_state_t s);

#endif /* VCU_STATE_H */
