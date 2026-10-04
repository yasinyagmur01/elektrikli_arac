# Simülasyon, pist ve boyutlandırma

Dayanak: `docs/yazilim_mimari_plani.md` §7 ve `docs/simulasyon_ortami_plani.md`.

```
sim/
├── model/
│   ├── longitudinal.py   # FİZİK ÇEKİRDEĞİ — kuvvetler + zaman adımlı model
│   └── params.yaml       # araç parametreleri, hepsi ARALIK (ölçüm yok)
├── track/
│   ├── track.py          # pist -> slope_rad_at(s) + v_limit_at(s)
│   ├── gebze.yaml         # pist tanımı; her alan "kaynak" etiketli
│   └── gebze_elevation.csv  # ÜRETİLMİŞ — şartname Şekil 4'ten sayısallaştırıldı
├── lap.py                # tur çözücüsü (3 geçişli yarı-statik)
└── sizing.py             # "ne alınmalı" raporunu üretir
```

## Komutlar

```bash
make sim      # fizik + kural + regresyon testleri (25 kontrol)
make report   # docs/generated/boyutlandirma_raporu.md üret
make track    # eğim profilini şartname PDF'inden yeniden üret + doğrula
```

## Altın kural (simülasyon tarafı)

`model/longitudinal.py` **saatten bağımsızdır**: `time.sleep()`, ekran, tuş
okuma, rastgelelik yoktur. Aynı kod üç hızda koşar — gerçek zamanlı (sürücü
döngüde), 1000× hızlı (parametre taraması), tek adım (CI regresyonu). Bu, firmware
tarafındaki "uygulama katmanında satıcı başlığı geçmez" kuralının karşılığıdır.

## Pistin ne kadarını biliyoruz?

| Bilgi | Durum | Kaynak |
|---|---|---|
| Uzunluk 1370 m | **biliniyor** | Şekil 4 başlığı |
| 3 tur zorunlu | **biliniyor** | B1 md. 4.1.3-a |
| 9 viraj (3 sağ / 6 sol) | **biliniyor** | B1 md. 4.1.1-b |
| Saat yönünün tersi | **biliniyor** | B1 md. 4.1.1-d |
| Hız tavanı 50 km/h | **biliniyor** | B1 md. 4.1.3-c |
| Yol genişliği 5,5 / 6,8 m | **biliniyor** | Şekil 3 ölçü notları |
| İrtifa 174/177/179 m, tur başına ±11,8 m | **biliniyor** | Şekil 4 başlığı |
| Eğim profili (275 nokta) | **sayısallaştırıldı** | Şekil 4 grafiği, ±%3 |
| Viraj yarıçapları ve konumları | **BİLİNMİYOR** | senaryo taranıyor |
| Kasis sayısı/konumu | **BİLİNEMEZ** | organizasyon belirliyor, değişebilir |

`[A-S1]` **Yapılacak:** GPS koordinatları talep edilmeli — B1 md. 4.1.1-e:
koordinatlar talep eden takımların kullanımına sunulacak. Geldiği anda viraj
varsayımları gerçek veriyle değişir ve rapor yeniden üretilir.
