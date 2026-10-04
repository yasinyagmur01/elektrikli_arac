# Elektromobil — Yazılım Deposu

TEKNOFEST Uluslararası Elektrikli Araç Yarışları / Elektromobil kategorisi.
Mimari dayanak: [docs/yazilim_mimari_plani.md](docs/yazilim_mimari_plani.md)

> **Durum:** donanım seçimleri henüz açık (`[K-14]` motor sürücüsü, `[K-15]` RTOS,
> `[K-17]` MCU, `[K-18]` kart stratejisi). Bu depo o kararları **beklemeyecek**
> şekilde kurulmuştur: uygulama katmanı PC'de derlenir ve test edilir.

## Hızlı başlangıç

```bash
make test        # PC'de birim testler (95 kontrol)
make sim         # simülasyon fizik + regresyon testleri (25 kontrol)
make check       # katman sınırı + üretilmiş dosya tazeliği + DBC denetimi
make generate    # signals.yaml -> C başlığı + ICD tablosu
make report      # boyutlandırma raporu: "ne alınmalı"
make track       # pist eğim profilini şartname PDF'inden yeniden üret
make all         # check + test + sim
```

## Üretilen çıktılar

| Dosya | Ne işe yarar |
|---|---|
| [docs/generated/boyutlandirma_raporu.md](docs/generated/boyutlandirma_raporu.md) | motor/batarya/sigorta/kablo alt sınırları — mekanik ve EE ekibine götürülecek |
| [docs/generated/icd_sinyal_tablosu.md](docs/generated/icd_sinyal_tablosu.md) | 56 sinyalin ICD tablosu — EE ekibiyle ortak sözleşme |
| [sim/track/gebze_elevation.csv](sim/track/gebze_elevation.csv) | şartname Şekil 4'ten sayısallaştırılmış eğim profili |

## Altın kural

`firmware/*/app/` altında **hiçbir** satıcı/HAL/RTOS başlığı geçmez
(`stm32*.h`, `FreeRTOS.h`, `Arduino.h`, …). Bu kuralı `tools/check_layers.py`
zorlar ve CI'da ihlal = kırmızı build.

## Dizinler

| Dizin | İçerik | Katman |
|---|---|---|
| `common/lib/` | donanımsız yardımcılar (crc, ring buffer, filtre) | `lib` |
| `common/protocol/` | telemetri çerçeve tanımı (C + Python ortak) | `lib` |
| `common/signals.yaml` | **sinyal sözlüğü — tek doğru kaynak** | — |
| `common/vehicle.dbc` | **CAN tanımı — tek doğru kaynak** | — |
| `firmware/<node>/app/` | durum makinesi, kontrol, enerji hesabı | `app` |
| `firmware/<node>/service/` | sinyal havuzu, zaman, parametre, kayıt | `service` |
| `firmware/<node>/comm/` | CAN encode/decode, telemetri çerçeveleme | `comm` |
| `firmware/<node>/main/` | başlatma/glue — tek "kirli" yer | `port` |
| `firmware/<node>/generated/` | üretilmiş kod — **elle düzenlenmez** | `generated` |
| `firmware/common_hal/include/` | HAL *arayüzü* (sadece bildirim) | `hal_api` |
| `firmware/common_hal/mock/` | HAL'in PC karşılığı | `hal_impl` |
| `firmware/common_hal/port/` | gerçek MCU portu (`[K-17]` sonrası) | `hal_impl` |
| `sim/model/` | boyuna dinamik modeli (fizik çekirdeği) | python |
| `sim/track/` | pist profili + hız tavanı | python |
| `sim/lap.py`, `sim/sizing.py` | tur çözücüsü, boyutlandırma raporu | python |
| `tools/` | doğrulayıcılar, üreteçler, HIL senaryoları | python |
| `ground_station/` | izleme merkezi (PySide6) | python |
