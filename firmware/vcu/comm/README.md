# AKS — haberleşme katmanı

Buraya elle CAN ayrıştırma kodu **yazılmaz**. İçerik:

- `can_rx_dispatch.c` — gelen çerçeveyi `generated/` içindeki decode fonksiyonuna verir,
  çıkan fiziksel değeri `sigpool_set()` ile havuza yazar.
- `can_tx_periodic.c` — periyodik yayın tablosu (ID, periyot, doldurucu fonksiyon).
- `telemetry_tx.c` — `common/protocol/telemetry_frame.h` ile çerçeveler. **Tek yönlü.**

Encode/decode fonksiyonlarının kaynağı `common/vehicle.dbc`'dir (mimari plan §6.4).
