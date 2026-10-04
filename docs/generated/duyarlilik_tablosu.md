<!-- OTOMATİK ÜRETİLDİ — sim/sensitivity.py. Elle düzenlemeyin. -->
# Duyarlılık Tablosu — Hangi Karar Neyi Ne Kadar Değiştiriyor

Referans araç: nominal parametreler, nominal pist senaryosu, 40 Nm motor. Bu araçta 3 tur **148 Wh** ve **5.7 dakika** sürüyor (ortalama 43.1 km/h).

Her satırda SADECE o parametre uç değerlerine çekilmiştir; diğerleri nominalde kalır. **Enerji etkisine göre sıralıdır** — yani üstteki satırlar, üzerinde çalışılmaya en çok değen kararlardır.

| # | Parametre | Kimin kararı | Aralık | 3 tur enerji | Enerji farkı | 3 tur süre |
|--:|---|---|---|---|--:|---|
| 1 | Rejen verimi | EE | 0.000 … 0.700 | 182 → 138 Wh | **34 Wh** | 5.7 → 5.7 dk |
| 2 | Kütle | Mekanik | 180 … 320 | 123 → 170 Wh | **25 Wh** | 5.6 → 5.8 dk |
| 3 | Cd·A (kabuk) | Mekanik (kabuk) | 0.250 … 0.550 | 131 → 169 Wh | **21 Wh** | 5.7 → 5.7 dk |
| 4 | Motor+sürücü verimi | EE | 0.800 … 0.930 | 164 → 138 Wh | **16 Wh** | 5.8 → 5.7 dk |
| 5 | Yuvarlanma katsayısı | Mekanik (lastik) | 0.008 … 0.018 | 132 → 163 Wh | **15 Wh** | 5.7 → 5.7 dk |
| 6 | Aktarma verimi | Mekanik | 0.880 … 0.960 | 159 → 141 Wh | **11 Wh** | 5.7 → 5.7 dk |
| 7 | Yardımcı tüketim | EE | 15 … 65 | 147 → 151 Wh | **4 Wh** | 5.7 → 5.7 dk |
| 8 | Redüksiyon oranı | Mekanik (aktarma) | 3 … 9 | 147 → 148 Wh | **1 Wh** | 5.8 → 5.7 dk |
| 9 | Tekerlek yarıçapı | Mekanik | 0.220 … 0.300 | 148 → 147 Wh | **0 Wh** | 5.7 → 5.7 dk |

## Nasıl okunur

- **Enerji farkı** sütunu, o parametrenin tek başına batarya boyutunu ne kadar değiştirebildiğidir. Batarya hücresi pahalı ve ağırdır; bu sütun doğrudan paraya ve kiloya çevrilir.
- **Süre** sütunu neredeyse hiç değişmiyorsa, o parametre yarış sırasını etkilemiyor demektir — çünkü 5 kW kuralı hızı zaten bağlıyor.
- Bir parametrenin aralığı dar görünüyorsa sebebi `params.yaml`'daki varsayımdır; ölçüm geldikçe aralık daralır ve bu tablo yeniden üretilir.
