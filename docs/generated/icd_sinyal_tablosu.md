<!-- OTOMATİK ÜRETİLDİ — common/signals.yaml'ı düzenleyin. -->
# Sinyal Tablosu (ICD eki)

Kaynak: `common/signals.yaml` v0.2 · **56 sinyal** (38 tanesi CAN üzerinde, 36 tanesi güvenlik kritiği)

| Sinyal | Birim | Ölçek | Aralık | Kaynak → Hedef | Alınış | Periyot | Z.aşımı | Güvenlik | CAN |
|---|---|---|---|---|---|---|---|---|---|
| `pack_voltage` | V | 0.1 | 0…200 | bms → vcu, telemetry, hmi | isospi | 100 ms | 300 ms | critical | `BMS_Pack` |
| `pack_current` | A | 0.1 | -400…400 | bms → vcu, telemetry, hmi | local_analog | 100 ms | 300 ms | critical | `BMS_Pack` |
| `soc` | % | 0.5 | 0…100 | bms → vcu, telemetry, hmi | internal | 100 ms | 300 ms | warn | `BMS_Pack` |
| `bms_state` | enum | 1.0 | 0…255 | bms → vcu, telemetry | internal | 100 ms | 300 ms | critical | `BMS_Pack` |
| `bms_dcl` | W | 1.0 | 0…6000 | bms → vcu | internal | 100 ms | 300 ms | critical | `BMS_Limits` |
| `bms_ccl` | W | 1.0 | 0…6000 | bms → vcu, obc | internal | 100 ms | 300 ms | critical | `BMS_Limits` |
| `min_cell_voltage` | V | 0.001 | 0…5 | bms → vcu, telemetry | isospi | 200 ms | 600 ms | critical | `BMS_CellExtremes` |
| `max_cell_voltage` | V | 0.001 | 0…5 | bms → vcu, telemetry | isospi | 200 ms | 600 ms | critical | `BMS_CellExtremes` |
| `min_cell_temp` | degC | 0.1 | -20…120 | bms → vcu, telemetry, hmi | local_analog | 200 ms | 600 ms | warn | `BMS_CellExtremes` |
| `max_cell_temp` | degC | 0.1 | -20…120 | bms → vcu, telemetry, hmi | local_analog | 200 ms | 600 ms | critical | `BMS_CellExtremes` |
| `bms_fault_flags` | bitfield | 1.0 | 0…65535 | bms → vcu, telemetry, hmi | internal | 500 ms | 1500 ms | critical | `BMS_Diag` |
| `contactor_feedback` | bitfield | 1.0 | 0…3 | bms → vcu, telemetry | local_digital | 500 ms | 1500 ms | critical | `BMS_Diag` |
| `balancing_active` | bool | 1.0 | 0…1 | bms → telemetry, hmi | internal | 500 ms | 1500 ms | none | `BMS_Diag` |
| `charge_permit` | bool | 1.0 | 0…1 | bms → obc, vcu | internal | 100 ms | 300 ms | critical | `BMS_ChargeCmd` |
| `charge_target_voltage` | V | 0.1 | 0…200 | bms → obc | internal | 100 ms | 300 ms | critical | `BMS_ChargeCmd` |
| `charge_target_current` | A | 0.1 | 0…100 | bms → obc | internal | 100 ms | 300 ms | critical | `BMS_ChargeCmd` |
| `apps_a` | % | 1.0 | 0…100 | vcu → vcu, telemetry | local_analog | 10 ms | 30 ms | critical | `VCU_Pedals` |
| `apps_b` | % | 1.0 | 0…100 | vcu → vcu, telemetry | local_analog | 10 ms | 30 ms | critical | `VCU_Pedals` |
| `brake_switch` | bool | 1.0 | 0…1 | vcu → vcu, telemetry, hmi | local_digital | 10 ms | 30 ms | critical | `VCU_Pedals` |
| `apps_valid` | bool | 1.0 | 0…1 | vcu → telemetry, hmi | internal | 10 ms | 30 ms | critical | `VCU_Pedals` |
| `estop` | bool | 1.0 | 0…1 | vcu → vcu | local_digital | 10 ms | 30 ms | critical | — (yerel) |
| `wheel_speed` | km/h | 0.1 | 0…60 | vcu → vcu, telemetry, hmi | local_digital | 100 ms | 300 ms | warn | `VCU_Motion` |
| `distance` | m | 1.0 | 0…60000 | vcu → telemetry, hmi | internal | 100 ms | 300 ms | none | `VCU_Motion` |
| `lap_count` | tur | 1.0 | 0…255 | vcu → telemetry, hmi | internal | 100 ms | 300 ms | warn | `VCU_Motion` |
| `energy_used` | Wh | 1.0 | 0…65000 | vcu → telemetry, hmi | internal | 200 ms | 600 ms | none | `VCU_Energy` |
| `energy_regen` | Wh | 1.0 | 0…65000 | vcu → telemetry, hmi | internal | 200 ms | 600 ms | none | `VCU_Energy` |
| `power_now` | W | 1.0 | -6000…6000 | vcu → telemetry, hmi | internal | 200 ms | 600 ms | warn | `VCU_Energy` |
| `vcu_state` | enum | 1.0 | 0…255 | vcu → telemetry, hmi, bms | internal | 50 ms | 150 ms | critical | `VCU_State` |
| `fault_class` | enum | 1.0 | 0…255 | vcu → telemetry, hmi | internal | 50 ms | 150 ms | critical | `VCU_State` |
| `charge_plug_a` | bool | 1.0 | 0…1 | vcu → vcu, bms | local_digital | 50 ms | 150 ms | critical | — (yerel) |
| `charge_plug_b` | bool | 1.0 | 0…1 | vcu → vcu, bms | local_digital | 50 ms | 150 ms | critical | — (yerel) |
| `reverse_switch` | bool | 1.0 | 0…1 | vcu → vcu | local_digital | 50 ms | 150 ms | warn | — (yerel) |
| `drive_mode_switch` | enum | 1.0 | 0…3 | vcu → vcu | local_digital | 50 ms | 150 ms | warn | — (yerel) |
| `calibration_lock` | bool | 1.0 | 0…1 | vcu → vcu | local_digital | 500 ms | 1500 ms | warn | — (yerel) |
| `motor_speed` | rad/s | 0.05 | -1000…1000 | mcu → vcu, telemetry | can | 50 ms | 150 ms | critical | `MCU_Status` |
| `motor_torque_actual` | Nm | 0.1 | -200…200 | mcu → vcu, telemetry | can | 50 ms | 150 ms | warn | `MCU_Status` |
| `motor_temp` | degC | 1.0 | -40…200 | mcu → vcu, telemetry, hmi | can | 50 ms | 150 ms | critical | `MCU_Status` |
| `mcu_fault` | bitfield | 1.0 | 0…255 | mcu → vcu, telemetry | can | 50 ms | 150 ms | critical | `MCU_Status` |
| `torque_cmd` | Nm | 0.1 | -200…200 | vcu → mcu, telemetry | internal | 50 ms | 150 ms | critical | `MCU_Cmd` |
| `iso_resistance` | kohm | 1.0 | 0…10000 | imd → vcu, telemetry, hmi | can | 1000 ms | 3000 ms | critical | `IMD_Status` |
| `imd_state` | enum | 1.0 | 0…255 | imd → vcu, telemetry | can | 1000 ms | 3000 ms | critical | `IMD_Status` |
| `obc_voltage` | V | 0.1 | 0…200 | obc → bms, telemetry | can | 500 ms | 1500 ms | critical | `OBC_Status` |
| `obc_current` | A | 0.1 | 0…100 | obc → bms, telemetry | can | 500 ms | 1500 ms | critical | `OBC_Status` |
| `obc_fault` | bitfield | 1.0 | 0…255 | obc → bms, telemetry | can | 500 ms | 1500 ms | critical | `OBC_Status` |
| `s1_cmd` | bool | 1.0 | 0…1 | bms → contactor | local_digital | 10 ms | 30 ms | critical | — (yerel) |
| `s2_cmd` | bool | 1.0 | 0…1 | bms → contactor | local_digital | 10 ms | 30 ms | critical | — (yerel) |
| `precharge_cmd` | bool | 1.0 | 0…1 | bms → contactor | local_digital | 10 ms | 30 ms | critical | — (yerel) |
| `buzzer_cmd` | bool | 1.0 | 0…1 | bms → buzzer | local_digital | 100 ms | 300 ms | critical | — (yerel) |
| `fan_pwm` | % | 1.0 | 0…100 | bms → fan | local_pwm | 500 ms | 1500 ms | warn | — (yerel) |
| `imd_relay_cmd` | bitfield | 1.0 | 0…3 | imd → imd | local_digital | 1000 ms | 3000 ms | critical | — (yerel) |
| `headlight_cmd` | bool | 1.0 | 0…1 | vcu → lighting | local_digital | 500 ms | 1500 ms | none | — (yerel) |
| `horn_cmd` | bool | 1.0 | 0…1 | vcu → horn | local_digital | 500 ms | 1500 ms | none | — (yerel) |
| `gps_speed` | km/h | 0.1 | 0…60 | telemetry → telemetry | uart | 1000 ms | 3000 ms | warn | — (yerel) |
| `gps_fix` | enum | 1.0 | 0…3 | telemetry → telemetry | uart | 1000 ms | 3000 ms | none | — (yerel) |
| `link_state` | enum | 1.0 | 0…3 | telemetry → telemetry, hmi | internal | 100 ms | 300 ms | warn | — (yerel) |
| `gap_log_active` | bool | 1.0 | 0…1 | telemetry → telemetry, hmi | internal | 100 ms | 300 ms | warn | — (yerel) |

## Zaman aşımında güvenli varsayımlar

Bir sinyal zaman aşımına uğradığında SIFIR değil, aşağıdaki değer varsayılır. "Eski veri = yok veri" kuralının uygulanmış hâli.

| Sinyal | Güvenli varsayım |
|---|---|
| `pack_voltage` | geçersiz -> sürüş izni yok |
| `pack_current` | geçersiz -> SoC entegrasyonu durur, sürüş izni yok |
| `bms_state` | geçersiz -> BYS kayıp sayılır, kontaktör açılır |
| `bms_dcl` | 0 W — yani tork yok |
| `bms_ccl` | 0 W — şarj durur |
| `max_cell_temp` | geçersiz -> en kötü sıcaklık varsayılır, güç düşürülür |
| `charge_permit` | 0 — şarj yok |
| `apps_a` | 0 — gaz yok |
| `apps_b` | 0 — gaz yok |
| `brake_switch` | 1 — fren basılı varsayılır (güvenli taraf) |
| `estop` | 1 — basılı varsayılır |
| `charge_plug_a` | 1 — fiş takılı varsayılır, sürüş kilitlenir |
| `charge_plug_b` | 1 — fiş takılı varsayılır, sürüş kilitlenir |
| `reverse_switch` | 0 — ileri |
| `calibration_lock` | 0 — kalibrasyon menüsü KAPALI |
| `motor_speed` | 0 — güç sınırlayıcı en kötü durumu varsayar |
| `iso_resistance` | 0 — izolasyon hatası varsayılır |

## Bilerek sinyal OLMAYANLAR

Bunlar yazılımın dokunmadığı unsurlardır; listede olmalarının sebebi ileride yanlışlıkla yazılıma bağlanmalarını engellemektir.

| Unsur | Neden yazılım yok |
|---|---|
| Fren lambası | B3 md. K31 — mekanik normalde kapalı kontaktan beslenir. Yazılım yok. |
| CAN_H / CAN_L | Fiziksel katman, sinyal değil. STP + 2×120 Ω terminasyon. |
| RF modülü SPI / SD kart SPI | Taşıyıcı arayüz, sinyal değil. Üzerinde taşınan veri ayrı tanımlıdır. |
| Acil durdurma güç kesme zinciri | Donanımsal zincir. Yazılım yalnızca GÖZLEMLER (estop sinyali), kesmez. |

## Notlar

- **`pack_voltage`** — 150 V alarm eşiği (B3 md. 9). Gerilim bölücü ile ölçüm yasak (K17).
- **`pack_current`** — Deşarj pozitif. Hall sensör, çift aralık önerilir.
- **`bms_dcl`** — Tork sınırlayıcının girdisi.  [R-A7]
- **`min_cell_voltage`** — Alt kesme eşiği hücre kimyasına bağlı.  [K-BATARYA]
- **`max_cell_temp`** — 55 °C uyarı, 70 °C kesme. Kesmenin DONANIMSAL yedeği zorunlu.  [R-A8]
- **`contactor_feedback`** — Yardımcı kontaktan okunur. Yapışma (weld) tespitinin tek kaynağı.
- **`charge_permit`** — YŞB'nin TEK komut kaynağı (K21). Zaman aşımı ≤1 s olmalı.
- **`apps_a`** — 0-5 V. B kanalıyla makullük: fark >%10, 100 ms -> tork 0.  [R-C3]
- **`apps_b`** — Ters eğimli olması tercih edilir: tek arıza iki kanalı aynı yöne kaydırmasın.
- **`brake_switch`** — Fren LAMBASI devresinden BAĞIMSIZ kontak. Lamba yazılımsız (K31).
- **`estop`** — Yazılım bunu yalnızca GÖZLEMLER. Güç kesme donanımsal zincirdedir.  [R-A18]
- **`wheel_speed`** — Hall, ≥24 darbe/tur. Motor devri + GPS ile çapraz doğrulanır, ≤%2.  [R-A19]
- **`lap_count`** — Tur takibi tamamen takımın sorumluluğunda (B1 md. 4.1.3-a).
- **`power_now`** — 5 kW kuralının telemetrideki kanıtı. Ekranda da görünür.  [R-A7]
- **`charge_plug_a`** — Çift kanal (K22). A ve B birlikte doğrulanmadan şarj durumuna geçilmez.
- **`reverse_switch`** — Fiziksel anahtar. Dinamik sürüş testinde geri gitme zorunlu.  [R-A15]
- **`drive_mode_switch`** — Laptopsuz mod geçişi. Sahada dizüstü açmak zorunda kalmamak için.  [R-A5]
- **`calibration_lock`** — Anahtarla açılır. Yarış sırasında kazara kalibrasyon değişmesini önler.
- **`motor_speed`** — Tekerlek hızıyla çapraz doğrulanır.  [R-A19]
- **`torque_cmd`** — Tork zincirinin çıktısı. Sürücü bunu 150 ms duymazsa kendi kesmeli.
- **`iso_resistance`** — Eşik altı -> sesli uyarı ≥80 dB @2 m ve sürüş kilidi.  [R-A12]
- **`obc_current`** — CAN kablosu çekilince ≤1 s'de akım sıfır olmalı.  [R-A11]
- **`s1_cmd`** — Fail-safe normalde açık. Donanımsal karşılıklı kilit zorunlu.  [R-A10]
- **`buzzer_cmd`** — Yazılım tetiklemesine EK OLARAK doğrudan elektriksel bağlantı var (K15).
- **`imd_relay_cmd`** — İzolasyon ölçüm rölelerinin sürülmesi.
- **`headlight_cmd`** — Kural gereği butonla sürülür.
- **`gps_speed`** — Hız kalibrasyonunun üçüncü kaynağı.  [R-A19]
- **`link_state`** — Merkezden gelen ACK'in DOKUNABİLDİĞİ TEK DEĞİŞKEN. Tork/kontaktör/parametreye asla.  [R-A14]
- **`gap_log_active`** — Araç yalnızca bağlantı KESİNTİSİNİ kaydedebilir (B3 md. 9.2-e).  [R-A2, A3]
