<!-- OTOMATİK ÜRETİLDİ — docs/kural_izlenebilirlik.yaml'ı düzenleyin. -->
# Kural İzlenebilirlik Matrisi

17 madde · 14 uygulandı · 2 kısmi · 1 planlandı

Her satır üç soruya cevap verir: **nerede uyguladık**, **nasıl kanıtlıyoruz**, **durum ne**. Teknik kontrolde "bu kuralı nasıl sağlıyorsunuz" sorusuna hafızadan değil buradan cevap verilir.

| Madde | Kural | Uygulama | Kanıt | Durum |
|---|---|---|---|---|
| `B3 9.2-a` | Haberleşme tek yönlü; merkezden araca yalnızca bağlantı teyidi | `common/protocol/telemetry_frame.h — protokolde komut tipi YOK` | `tests/test_telemetry.py::test_tek_yonluluk` | uygulandı |
| `B3 9.2-c` | Hız, en yüksek batarya sıcaklığı, paket gerilimi + anlık zaman | `common/protocol/csv_format.py::Sample, telemetry_frame.pack_state` | `tests/test_telemetry.py::test_zorunlu_alanlar` | uygulandı |
| `B3 9.2-d` | Bağlantı kesintisi en fazla 60 saniye | `ground_station/record.py::Recorder.link_lost/link_restored` | `tests/test_telemetry.py::test_60s_kesinti_ihlali` | uygulandı |
| `B3 9.2-e` | Kesinti penceresi araçta en fazla 60 s tutulur, sonra geri doldurulur | `tools/can_simulator.py (dairesel tampon) + record.py geri doldurma` | `tests/test_telemetry.py::test_geri_doldurma_sirali` | **kısmi** |
| `B3 9.2-f` | CSV: noktalı virgül, birimli başlık, sabit sütun sırası | `common/protocol/csv_format.py — biçim TEK yerde tanımlı` | `tests/test_telemetry.py::test_csv_bicimi, tools/csv_validator.py` | uygulandı |
| `B3 9.2-g` | Kayıtlarını gösteremeyen takım sıralamaya katılamaz | `Writer her satırda fsync; tools/csv_validator.py her sürüşten sonra` | `tests/test_telemetry.py::test_bos_kayit_yakalanir` | uygulandı |
| `B3 9.2-h` | ms zaman, kayıtlar arası en fazla 5 s, her açılışta eşsiz dosya adı | `csv_format.log_filename + validate_text zaman denetimi` | `tests/test_telemetry.py::test_5s_kurali, test_dosya_adi_essiz` | uygulandı |
| `B3 9.2-i` | Araçta kişisel bilgisayar, dizüstü, telefon, switch, modem yok | `Mimari: araç içi tüm yazılım mikrodenetleyicide (plan §1 md.1)` | `tools/check_layers.py — uygulama katmanı işletim sistemi bile bilmez` | uygulandı |
| `B3 9.2-k` | Menzil en az 1000 m önerilir; binalar ve ormanlık alan hesaba katılmalı | `tools/link_budget.py — engel kayıplarıyla link bütçesi` | `docs/generated/telemetri_karar_raporu.md §2` | uygulandı |
| `B3 3-a` | Motorun anlık elektriksel gücü hiçbir koşulda 5 kW'ı aşamaz | `firmware/vcu/app/torque_limiter.c — yardımcı tüketim dâhil bütçe` | `tests/test_torque_limiter.c::test_power_cap, test_sim.py` | uygulandı |
| `B2 9.2-k` | Batarya açık devre gerilimi 150 V'u aşamaz | `common/signals.yaml::pack_voltage max=200, 150 V alarm eşiği` | `sim/sizing.py §3 gerilim seçenekleri 48/72/96 V` | **kısmi** |
| `B2 4-g / 4-k` | RMS akım <= 5 x kesit, sigorta <= 7 x kesit, min 4 mm2 | `sim/sizing.py — kablo kesiti iki kuralın büyüğünden` | `docs/generated/boyutlandirma_raporu.md §3` | uygulandı |
| `B2 7-a` | Gaz pedalı çift kanallı, otomatik geri dönen, frenin sağında | `firmware/vcu/app/torque_limiter.c — APPS makullük, 100 ms kesme` | `tests/test_torque_limiter.c::test_apps_plausibility_timing` | uygulandı |
| `B2 4-d` | Elektrik donanımı en az IP44 (IP55 tavsiye) | `Mekanik/EE tarafı — devir dokümanı §5.3 ve §6.1` | `—` | *planlandı* |
| `B1 4.1.3-a` | 3 tur tamamlanmak zorunda | `sim/track/gebze.yaml::laps_required` | `tests/test_sim.py::test_track_matches_published_stats` | uygulandı |
| `B1 4.1.3-c` | Pistte azami hız 50 km/h | `sim/track/track.py — hız tavanı profili` | `tests/test_sim.py::test_speed_limit_respected` | uygulandı |
| `B5 3.1-c` | Sıralama: X = En İyi Süre + Ceza - Ödül (süre bazlı) | `sim/lap.py — 'enerji yeterken en hızlı' optimizasyonu` | `docs/generated/boyutlandirma_raporu.md §1` | uygulandı |

## Notlar

- **`B3 9.2-e`** — Araç tarafı gerçek firmware'i [K-17] sonrası yazılacak; mantık doğrulandı
- **`B2 9.2-k`** — Gerçek alarm eşiği BYS firmware'ine girecek

## Risk eşlemesi

| Madde | Risk kodu |
|---|---|
| `B3 9.2-a` | `[R-A14]` |
| `B3 9.2-f` | `[R-A2]` |
| `B3 9.2-g` | `[R-A4]` |
| `B3 9.2-i` | `[R-A13]` |
| `B3 3-a` | `[R-A7]` |
| `B2 7-a` | `[R-C3]` |
