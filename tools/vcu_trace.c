/** @file vcu_trace.c
 *  AKS DURUM MAKİNESİ İZLEYİCİSİ — gerçek firmware kodunu çalıştırır.
 *
 *  Menüdeki "Araç başlangıcı" ekranı buradan beslenir. Önemli olan şu: burada
 *  durum makinesinin bir benzeri taklit EDİLMEZ; `firmware/vcu/app/vcu_state.c`
 *  dosyasının TA KENDİSİ derlenip koşturulur. Böylece ekranda gördüğümüz davranış,
 *  karta yüklenecek davranışın aynısıdır.
 *
 *  Senaryolar teknik kontrolün aynasıdır (mimari plan §6.6 kabul testleri).
 */
#include <stdio.h>
#include <string.h>

#include "vcu_state.h"

typedef struct {
    const char *ad;
    const char *aciklama;
} senaryo_t;

static const senaryo_t SENARYOLAR[] = {
    {"normal", "Normal açılış: INIT -> STANDBY -> PRECHARGE -> READY -> DRIVE"},
    {"estop", "Sürüş sırasında acil durdurma  [R-A18]"},
    {"precharge", "Preşarj tamamlanmıyor: kontaktör yapışması şüphesi"},
    {"sarj", "Şarj fişi takılı: sürüş kilitli  [R-A10]"},
    {"apps", "Pedal makullük hatası  [R-C3]"},
    {"hareketli-fis", "Araç hareket hâlindeyken şarj fişi algılanıyor"},
};

static void satir(uint32_t t, const vcu_outputs_t *o, const char *olay) {
    printf("  %6u ms  %-10s  S1:%s S2:%s PRE:%s TORK:%s BUZ:%s  %s\n", t, vcu_state_name(o->state),
           o->s1_close ? "1" : "0", o->s2_close ? "1" : "0", o->precharge ? "1" : "0",
           o->torque_enable ? "1" : "0", o->buzzer ? "1" : "0", olay);
}

static vcu_inputs_t taban(uint32_t t) {
    vcu_inputs_t in;
    memset(&in, 0, sizeof(in));
    in.now_ms = t;
    in.bms_alive = true;
    in.bms_ok = true;
    in.imd_ok = true;
    in.mcu_alive = true;
    in.apps_plausible = true;
    in.pack_voltage_dv = 1000u;
    return in;
}

/** Durum veya çıkış değişirse satır bas; değişmiyorsa sessiz kal. */
static void kosu(const char *senaryo) {
    vcu_ctx_t ctx;
    vcu_outputs_t out, onceki;
    vcu_inputs_t in = taban(0u);
    vcu_state_init(&ctx, 0u);
    memset(&onceki, 0xFF, sizeof(onceki));

    for (uint32_t t = 0u; t <= 6000u; t += 10u) {
        in.now_ms = t;
        const char *olay = "";

        /* --- senaryo betikleri (zamana bağlı girdi değişiklikleri) --- */
        if (t == 200u) {
            if (strcmp(senaryo, "sarj") == 0) {
                in.charge_plug = true;
                olay = "<- şarj fişi takıldı";
            } else {
                in.start_request = true;
                in.brake = true;
                olay = "<- start butonu + fren";
            }
        }
        if (t == 700u && strcmp(senaryo, "precharge") != 0) {
            in.bus_voltage_dv = 960u;
            olay = "<- bara %96'ya ulaştı";
        }
        if (t == 1200u && strcmp(senaryo, "sarj") != 0) {
            in.brake = false;
            olay = "<- fren bırakıldı";
        }
        if (t == 2500u) {
            if (strcmp(senaryo, "estop") == 0) {
                in.estop = true;
                in.speed_dkph = 300u;
                olay = "<- ACİL DURDURMA (30 km/h)";
            } else if (strcmp(senaryo, "apps") == 0) {
                in.apps_plausible = false;
                olay = "<- pedal kanalları tutarsız";
            } else if (strcmp(senaryo, "hareketli-fis") == 0) {
                in.speed_dkph = 200u;
                in.charge_plug = true;
                olay = "<- 20 km/h'de şarj fişi algılandı";
            }
        }
        if (t == 4000u) {
            in.estop = false;
            in.charge_plug = false;
            in.speed_dkph = 0u;
            in.apps_plausible = true;
            olay = "<- sebep giderildi, araç durdu";
        }
        if (t == 4500u) {
            in.reset_request = true;
            olay = "<- reset talebi";
        }

        vcu_state_step(&ctx, &in, &out);

        if (memcmp(&out, &onceki, sizeof(out)) != 0 || olay[0] != '\0') {
            satir(t, &out, olay);
            onceki = out;
        }
    }
}

int main(int argc, char **argv) {
    const char *istenen = (argc > 1) ? argv[1] : NULL;

    for (size_t i = 0; i < sizeof(SENARYOLAR) / sizeof(SENARYOLAR[0]); i++) {
        if (istenen && strcmp(istenen, SENARYOLAR[i].ad) != 0) {
            continue;
        }
        printf("\n\033[1m%s\033[0m  — %s\n", SENARYOLAR[i].ad, SENARYOLAR[i].aciklama);
        printf("  %6s     %-10s  %s\n", "zaman", "durum", "çıkışlar");
        kosu(SENARYOLAR[i].ad);
    }
    if (istenen == NULL) {
        printf("\n  Tek senaryo için: vcu_trace <ad>\n  Senaryolar:");
        for (size_t i = 0; i < sizeof(SENARYOLAR) / sizeof(SENARYOLAR[0]); i++) {
            printf(" %s", SENARYOLAR[i].ad);
        }
        printf("\n");
    }
    return 0;
}
