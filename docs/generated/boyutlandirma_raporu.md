<!-- OTOMATİK ÜRETİLDİ — sim/sizing.py. Elle düzenlemeyin. -->
# Boyutlandırma Raporu — Ne Alınmalı

Kaynak: `sim/model/params.yaml` (araç parametre aralıkları) + `sim/track/gebze.yaml` (pist) + `sim/track/gebze_elevation.csv` (şartname Şekil 4'ten sayısallaştırılmış eğim profili).

> **Bu rapor ölçüm değildir.** Hiçbir araç parametresi henüz ölçülmedi; hepsi aralık olarak tarandı. Amaç kesin sayı vermek değil, **sipariş verilebilecek alt sınırları** göstermektir. Parametreler kesinleştikçe `params.yaml` daraltılır ve bu rapor yeniden üretilir.

## 1. Karar özeti — en kötü makul dünyaya göre

| Bileşen | Gereken | Nereden çıktı |
|---|---|---|
| **Motor tepe torku** | **≥ 40 Nm** (mil üzerinde) | nominal senaryo, agir araç; bu değerin üstünde her +1 Nm, 3 turda 0,15 s'den az kazandırıyor |
| **Motor tepe gücü** | **≥ 4507 W** (batarya tarafı) | kural sınırı 5000 W, yazılım hedefi 4500 W |
| **Motor devir aralığı** | **0 … 2040 rpm** | 50 km/h tavanında, 4:1 redüksiyonla |
| **Redüksiyon oranı** | **3:1 … 4:1** | senaryoya göre en iyi oran aralığı; tasarım değişkeni |
| **Batarya enerjisi** | **≥ 417 Wh** kullanılabilir | 3 tur 321 Wh + %30 marj |
| **Süreğen güç** | ~3041 W | 3 tur boyunca ortalama batarya gücü |

En yavaş senaryoda 3 tur **6.3 dakika** sürüyor; sınır 20 dakika. Zaman bütçesi RAHAT — yani kısıt süre değil, **güç sınırı ve enerji**.

## 2. Senaryo × araç ağırlığı taraması

| Senaryo | Araç | Kütle | En iyi oran | Gereken tork | Tur süresi | 3 tur | Enerji (3 tur) | Tepe güç | Ort. hız | Rejen |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| iyimser | hafif | 180 kg | 3:1 | 20 Nm | 100 s | 5.0 dk | 166 Wh | 4071 W | 49.4 km/h | 0 Wh |
| iyimser | nominal | 250 kg | 3:1 | 20 Nm | 100 s | 5.0 dk | 190 Wh | 4071 W | 49.3 km/h | 0 Wh |
| iyimser | agir | 320 kg | 3:1 | 25 Nm | 100 s | 5.0 dk | 215 Wh | 4500 W | 49.3 km/h | 0 Wh |
| nominal | hafif | 180 kg | 4:1 | 35 Nm | 114 s | 5.7 dk | 210 Wh | 4507 W | 43.2 km/h | 0 Wh |
| nominal | nominal | 250 kg | 4:1 | 35 Nm | 117 s | 5.8 dk | 248 Wh | 4502 W | 42.3 km/h | 0 Wh |
| nominal | agir | 320 kg | 4:1 | 40 Nm | 119 s | 6.0 dk | 288 Wh | 4504 W | 41.4 km/h | 0 Wh |
| kotumser | hafif | 180 kg | 4:1 | 35 Nm | 120 s | 6.0 dk | 231 Wh | 4507 W | 41.2 km/h | 0 Wh |
| kotumser | nominal | 250 kg | 4:1 | 35 Nm | 123 s | 6.2 dk | 277 Wh | 4502 W | 40.0 km/h | 0 Wh |
| kotumser | agir | 320 kg | 4:1 | 40 Nm | 127 s | 6.3 dk | 321 Wh | 4504 W | 38.9 km/h | 0 Wh |

## 3. Elektrik tarafı — akım, sigorta, kablo

Şartname B2 md. 4-g,k: taşınan RMS akım ≤ 5 × kesit(mm²), sigorta ≤ 7 × kesit(mm²). Ayrıca `V × I_sigorta ≤ 5 kW` olmalı (B2).

| Nominal paket gerilimi | Tepe akım | Süreğen akım | Azami sigorta (5 kW kuralı) | Gereken kablo kesiti |
|--:|--:|--:|--:|--:|
| 48 V | 93.9 A | 63.4 A | 104.2 A | ≥ 18.8 mm² |
| 72 V | 62.6 A | 42.2 A | 69.4 A | ≥ 12.5 mm² |
| 96 V | 46.9 A | 31.7 A | 52.1 A | ≥ 9.4 mm² |

> Yüksek gerilim seçmek akımı ve dolayısıyla kablo kesitini, sigortayı, kontaktör boyunu ve I²R ısısını düşürür. Ama 150 V alarm sınırı (B3 md. 9) ve izolasyon gereksinimleri yukarı doğru baskı yapar. Karar `[K-BATARYA]`.

## 4. Tork–tur süresi eğrisi (nominal senaryo, nominal araç)

Daha büyük motor her zaman biraz daha hızlıdır — ama 5 kW kuralı yüzünden kazanç hızla biter. **Diz noktasından sonrası boşa harcanan paradır.**

| Motor tepe torku | 3 tur süresi | Bir öncekine göre kazanç |
|--:|--:|--:|
| 5 Nm | 723.3 s | — |
| 10 Nm | 426.9 s | 296.4 s |
| 15 Nm | 376.7 s | 50.3 s |
| 20 Nm | 359.4 s | 17.2 s |
| 25 Nm | 353.5 s | 5.9 s |
| 30 Nm | 350.9 s | 2.6 s |
| 35 Nm  ← **diz** | 349.7 s | 1.3 s |
| 40 Nm | 349.1 s | 0.6 s |
| 45 Nm | 348.6 s | 0.4 s |
| 50 Nm | 348.6 s | 0.0 s |
| 55 Nm | 348.6 s | 0.0 s |
| 60 Nm | 348.6 s | 0.0 s |

## 5. Rejeneratif frenleme ne kazandırır?

Yukarıdaki tablo rejen YOK varsayımıyla (en kötü dünya) hesaplandı. Rejen açıldığında batarya ihtiyacı ne kadar düşüyor:  `[R-C4]`

| Senaryo | Rejen yok | Rejen var | Kazanç |
|---|--:|--:|--:|
| iyimser | 190 Wh | 186 Wh | 4 Wh (%2) |
| nominal | 248 Wh | 220 Wh | 29 Wh (%12) |
| kotumser | 277 Wh | 236 Wh | 41 Wh (%15) |

> Rejen, batarya kapasitesini küçültmenin en ucuz yoludur; ama motor sürücüsünün rejen desteği `[K-14]`'e ve BYS'nin şarj akımı limitine (CCL) bağlıdır. Sıfır kabul edip boyutlandırmak güvenli taraftır.

## 6. Bu raporun güvenilmediği yerler

| Belirsizlik | Etkisi | Nasıl kapanır |
|---|---|---|
| Viraj yarıçapları ve konumları varsayım | tur süresi ve tepe tork | **GPS koordinatlarını talep et** (B1 md. 4.1.1-e) `[A-S1]` |
| Kasis sayısı/konumu organizasyonca belirleniyor | tur süresi, rejen | yarış haftası öncesi teyit; senaryo taraması bunu zaten kapsıyor |
| Eğim profili grafikten sayısallaştırıldı | eğim enerjisi (±%3) | GPS yükseklik verisi gelince `extract_track_profile.py` emekliye ayrılır |
| Motor verim haritası yok, sabit verim varsayıldı | enerji ±%10 | motor seçildikten sonra gerçek harita girilir `[K-14]` |
| Lastik C_rr ve kabuk C_d·A ölçülmedi | enerji, tepe güç | lastik seçimi + CFD/rüzgâr tüneli ya da yuvarlanma testi |
| Rejen stratejisi basit modellendi | geri kazanım ±%50 | motor sürücüsü seçildikten sonra ölçülür `[R-C4]` |
