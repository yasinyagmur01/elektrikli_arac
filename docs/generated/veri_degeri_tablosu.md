<!-- OTOMATİK ÜRETİLDİ — sim/veri_degeri.py. Elle düzenlemeyin. -->
# Bilgi Değeri — Hangi Ölçüm Bize Ne Kazandırır

Yöntem: bilinmeyen 9 parametre ve pist senaryosu kendi aralıklarında 2500 kez rastgele örneklendi, her örnek için tur simüle edildi. Sonra tek bir bilinmeyen **ölçülmüş gibi** nominale sabitlenip AYNI örneklerle tekrar hesaplandı. Aradaki daralma, o ölçümün değeridir.

## Bugünkü durumumuz

- 3 turluk enerji: **103 … 224 Wh** (p5–p95, genişlik 121 Wh)
- Bu yüzden sipariş edilmesi gereken batarya: **292 Wh** (p95 + %30 marj)
- Gereken motor tepe torku: **56 Nm** (p95)

Belirsizlik ne kadar büyükse, güvenli tarafta kalmak için o kadar büyük batarya ve motor almak zorundayız. **Her ölçüm, bu fazladan alınan payı geri kazandırır.**

## Hangi veri ne kazandırıyor

| Sıra | Gelecek veri | Kimden | Enerji belirsizliği | Daralma | Yeni batarya hedefi | Değişim |
|--:|---|---|--:|--:|--:|--:|
| 1 | Pist (viraj yarıçapları) | Organizasyon | ±43 Wh | **%30** | 276 Wh | -15 Wh |
| 2 | Rejen verimi | EE | ±48 Wh | **%20** | 259 Wh | -33 Wh |
| 3 | Araç kütlesi | Mekanik | ±55 Wh | **%9** | 281 Wh | -11 Wh |
| 4 | Kabuk C_d·A | Mekanik | ±57 Wh | **%7** | 286 Wh | -6 Wh |
| 5 | Lastik C_rr | Mekanik | ±59 Wh | **%3** | 290 Wh | -2 Wh |
| 6 | Motor+sürücü verimi | EE | ±59 Wh | **%2** | 286 Wh | -5 Wh |
| 7 | Aktarma verimi | Mekanik | ±60 Wh | **%1** | 289 Wh | -3 Wh |
| 8 | Yardımcı tüketim | EE | ±61 Wh | **%0** | 290 Wh | -2 Wh |
| 9 | Tekerlek yarıçapı | Mekanik | ±61 Wh | **%0** | 292 Wh | +0 Wh |
| 10 | Redüksiyon oranı | Mekanik | ±61 Wh | **%0** | 292 Wh | +0 Wh |

**Nasıl okunur**

- *Daralma*: o tek ölçümün belirsizliğimizi yüzde kaç azalttığı. Planlama netliği budur.
- *Değişim*: ölçüm geldiğinde batarya hedefinin ne kadar değişeceği. **Eksi = hedef küçülüyor**, yani daha hafif ve ucuz batarya; doğrudan paraya, kiloya ve hacme çevrilir. Artı çıkarsa nominal varsayımımız iyimsermiş demektir — bunu erken öğrenmek de kazançtır.
- İki sütun farklı sıralanabilir: *daralma* dağılımın genişliğini, *değişim* ise üst ucunun (p95) nereye kaydığını ölçer. Bir ölçüm belirsizliği az daraltıp hedefi çok düşürebilir.

## 292 Wh mi, 417 Wh mı? — iki sayının farkı

`boyutlandirma_raporu.md` batarya hedefini **417 Wh** veriyor, bu analiz **292 Wh**. İkisi de doğru, farklı soruların cevabı:

| | Yöntem | Sayı | Ne zaman kullanılır |
|---|---|--:|---|
| **En kötü köşe** | Her parametre aynı anda kötü ucunda | 417 Wh | **Sipariş kararı.** Tek bir kötü sürpriz yarışı bitirir; batarya bittiğinde tur tamamlanamaz. |
| **Olasılıksal (p95)** | Parametreler bağımsız rastgele | 292 Wh | **İlerleme takibi.** Ölçümler geldikçe bu sayının düşüşü, belirsizliğin kapandığını gösterir. |

Her parametrenin aynı anda kötü uçta olması düşük olasılıklıdır; ama parametreler bağımsız da değildir (ağır araç genelde büyük kabuk ve kötü aerodinamik demektir). O yüzden **sipariş en kötü köşeye göre verilir**, p95 ise ekibin ilerlemesini izlemek için kullanılır.

## Nasıl elde edilir

| Veri | Yöntem |
|---|---|
| Pist (viraj yarıçapları) | GPS koordinatlarını talep et (B1 md. 4.1.1-e) |
| Rejen verimi | Motor sürücüsü datasheet + ölçüm |
| Araç kütlesi | Kütle bütçesi, sonra tartım |
| Kabuk C_d·A | CFD veya coast-down testi |
| Lastik C_rr | Lastik datasheet veya coast-down testi |
| Motor+sürücü verimi | Motor verim haritası |
| Aktarma verimi | Aktarma tipi + ölçüm |
| Yardımcı tüketim | Güç bütçesi ölçümü |
| Tekerlek yarıçapı | Lastik seçimi |
| Redüksiyon oranı | Aktarma tasarımı |
