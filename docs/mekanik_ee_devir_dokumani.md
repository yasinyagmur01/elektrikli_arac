---
title: "Mekanik ve Elektrik-Elektronik Ekiplerine Devir Dokümanı"
subtitle: "Yazılım/simülasyon tarafından üretilen boyutlandırma çıktıları, dayanakları ve hangi kararları bağladıkları"
author: "Yazılım ve Simülasyon Ekibi"
date: "05.10.2026"
lang: tr
---

# 0. Bu doküman nedir, nasıl okunur

**Nedir:** Yazılım ekibinin kurduğu simülasyon zincirinin ürettiği sayıların, mekanik ve elektrik-elektronik ekiplerine devredilmesidir. Her sayının (a) nereden geldiği, (b) hangi kurala/dosyaya/senaryoya dayandığı, (c) sizin hangi kararınızı bağladığı yazılıdır.

**Ne değildir:** Sipariş listesi değildir. Hiçbir araç parametresi henüz ölçülmediği için buradaki sayılar **alt sınırlar ve aralıklar**dır. Amaç tartışmayı kapatmak değil, tartışmayı sayı üzerinden yapabilmektir.

**Neden şimdi:** Elimizde donanım yok, ölçüm yok, karar yok. Ama pistin eğim profili ve bütün kural sınırları **şartnamede zaten var**. Yazılım ekibi bu ikisinden yola çıkarak "motor kaç Nm, batarya kaç Wh, kablo kaç mm²" sorularına sayısal bir zemin üretti. Böylece ilk teknik toplantı "sence ne kadar olmalı" ile değil, "bu hesabın şu varsayımı yanlış" ile başlayabilir.

## 0.1 Güven etiketleri

Dokümandaki her sayı aşağıdaki dört etiketten birini taşır. Hangi sayıya ne kadar güvenebileceğinizi bu belirler.

| Etiket | Anlamı | Tartışmaya açık mı |
|---|---|---|
| **[KURAL]** | Şartnamede yazılı madde | **Hayır.** İhlali eleme/diskalifiye |
| **[ÖLÇÜM]** | Şartnamede yayımlanmış sayısal değer | Hayır |
| **[TÜRETİLMİŞ]** | Yayımlanmış grafikten sayısallaştırıldı, yayımlanmış istatistiklerle doğrulandı | Sapma payı belirtilmiştir |
| **[MODEL]** | Simülasyon çıktısı; girdileri kısmen varsayım | **Evet.** Girdi düzelince sonuç düzelir |
| **[VARSAYIM]** | Elimizde veri yok, tahmin | **Evet.** Kapatılması gereken açık |

## 0.2 Sayıların kaynak zinciri

Bu dokümandaki hiçbir sayı elle yazılmamıştır; hepsi aşağıdaki zincirin çıktısıdır ve tek komutla yeniden üretilebilir.

```
Şartname Bölüm 1, Şekil 4 (eğim grafiği, görsel)
      │  tools/extract_track_profile.py   ← grafiği piksel düzeyinde okur,
      │                                      yayımlanan istatistiklerle doğrular
      ▼
sim/track/gebze_elevation.csv  (275 nokta, 5 m aralıklı eğim profili)
      │
      ├── sim/track/gebze.yaml      ← pist: bilinenler + varsayımlar, etiketli
      ├── sim/model/params.yaml     ← araç parametreleri, hepsi ARALIK
      ▼
sim/model/longitudinal.py (fizik)  +  sim/lap.py (tur çözücüsü)
      │
      ├── sim/sizing.py       → docs/generated/boyutlandirma_raporu.md
      └── sim/sensitivity.py  → docs/generated/duyarlilik_tablosu.md
```

Yeniden üretmek için:

```
make track     # eğim profilini şartname PDF'inden yeniden çıkarır ve doğrular
make report    # boyutlandırma ve duyarlılık raporlarını üretir
make sim       # 25 fizik/kural/regresyon testi
```

Modelin doğruluğu üç şekilde bağlanmıştır: elle hesaplanabilir bir durumda elle hesabı tutturması, çözülen hız profilinin 5 kW sınırını hiçbir noktada aşmaması, ve tur süresi/enerjinin bilinen bantta kalması. Bu testler her kod değişikliğinde otomatik koşar.

---

# 1. Pist: ne biliyoruz, ne bilmiyoruz

Pist bilgisi, bütün enerji hesabının zeminidir. Şartnamenin metninde uzunluk yazmadığı için pist "belirsiz" sanılıyor; oysa **Bölüm 1 Şekil 4'ün başlığında gerçek ölçüm verisi yayımlanmış** durumda.

| Bilgi | Değer | Etiket | Dayanak |
|---|---|---|---|
| Pist uzunluğu | 1370 m | **[ÖLÇÜM]** | B1 Şekil 4 başlığı: "Uzaklık: 1.37 km" |
| Tur sayısı | 3 (zorunlu) | **[KURAL]** | B1 md. 4.1.3-a |
| Viraj sayısı | 9 (3 sağ / 6 sol) | **[ÖLÇÜM]** | B1 md. 4.1.1-b |
| Yön | Saat yönünün tersi | **[KURAL]** | B1 md. 4.1.1-d |
| Hız tavanı | 50 km/h | **[KURAL]** | B1 md. 4.1.3-c |
| Yol genişliği | 5,5 m ve 6,8 m | **[ÖLÇÜM]** | B1 Şekil 3 ölçü notları |
| İrtifa (min/ort/maks) | 174 / 177 / 179 m | **[ÖLÇÜM]** | B1 Şekil 4 başlığı |
| Tur başına tırmanış | +11,8 m / −11,8 m | **[ÖLÇÜM]** | B1 Şekil 4 başlığı |
| Maksimum eğim | +%5,6 / −%7,1 | **[ÖLÇÜM]** | B1 Şekil 4 başlığı |
| Eğim profili (275 nokta) | `gebze_elevation.csv` | **[TÜRETİLMİŞ]** | Şekil 4 grafiği, ±%3 |
| Yolcu yükü | 75 kg, bir turda biner | **[KURAL]** | B1 md. 4.1.2-b |
| Viraj yarıçapları ve konumları | — | **[VARSAYIM]** | veri yok, senaryo taranıyor |
| Kasis sayısı ve konumu | — | **[VARSAYIM]** | B1 md. 4.1.1-c: organizasyon belirler, **değiştirilebilir** |

## 1.1 Eğim profili nasıl çıkarıldı ve neden güveniyoruz

Şekil 4, bir GPS yükseklik grafiğinin görselidir. 400 dpi'de render edilip eğri çizgisi ile altındaki dolgu ayrıştırıldı; her sütunda eğrinin merkez çizgisi bulundu; piksel→metre dönüşümü grafiğin **kendi başlığında yayımlanan** üç istatistiğe oturtuldu. Sonuç, yine aynı başlıkta yayımlanan dördüncü istatistikle (toplam tırmanış) **bağımsız olarak doğrulandı**:

| Ölçüt | Modelin çıkardığı | Şartnamede yazan | Durum |
|---|--:|--:|---|
| Minimum irtifa | 173,99 m | 174 m | Tutuyor |
| Ortalama irtifa | 177,08 m | 177 m | Tutuyor |
| Maksimum irtifa | 178,94 m | 179 m | Tutuyor |
| Tur başına tırmanış | +12,20 m | +11,8 m | %3,4 fark |
| Halka kapanışı | −0,28 m | 0 (kapalı pist) | Tutuyor |

Bu doğrulama her CI koşusunda tekrarlanır; tutmazsa profil reddedilir ve kullanılmaz. **Sessizce yanlış eğimle enerji hesabı yapmak, hiç eğim hesaplamamaktan daha tehlikelidir.**

## 1.2 Kapatılması gereken tek açık

`[A-S1]` **GPS koordinatları talep edilmelidir.**

> B1 md. 4.1.1-e: *"Pistin uydu görüntüsü Şekil 3'te yer almaktadır. GPS koordinat bilgileri, talep eden takımların kullanımına sunulacaktır."*

Viraj yarıçapları bu dokümandaki en büyük belirsizliktir ve şartname veriyi vermeyi taahhüt ediyor — sadece istemek gerekiyor. Geldiği gün `gebze.yaml` içindeki `varsayim` etiketli alanlar gerçek veriyle değişir, `make report` koşar, aşağıdaki bütün tablolar kesinleşir.

---

# 2. Üç senaryo: belirsizliği gizlememek

Viraj yarıçapları ve kasis sayısı bilinmediği için tek bir "doğru" sonuç üretilmedi. Üç dünya hesaplandı:

| Senaryo | Viraj yarıçapı çarpanı | Lastik tutunması (µ) | Kasis sayısı | Ne demek |
|---|--:|--:|--:|---|
| **iyimser** | 1,35 | 0,90 | 0 | Geniş virajlar, iyi tutunma, kasis yok |
| **nominal** | 1,00 | 0,80 | 2 | Uydu görüntüsüyle tutarlı orta tahmin |
| **kötümser** | 0,75 | 0,70 | 4 | Dar virajlar, zayıf tutunma, çok kasis |

**Boyutlandırma kararları kötümser sütuna bakılarak verilir.** Mantık şu: kötümser dünyada yeten bir motor/batarya, diğer ikisinde de yeter. Tersi doğru değildir.

Tanım: `sim/track/gebze.yaml` → `scenarios`.

---

# 3. Ortak çıktı: ne gerekiyor

Aşağıdaki tablo `docs/generated/boyutlandirma_raporu.md` §1'in özetidir. Tümü **en kötü makul dünya** içindir: ağır araç (320 kg), kötü lastik, kötü kabuk, düşük verim, dar virajlar, 4 kasis, **rejen yok**.

| Bileşen | Gereken | Etiket | Nereden |
|---|---|---|---|
| Motor tepe torku (mil) | **≥ 40 Nm** | [MODEL] | kötümser/ağır senaryo, diz noktası analizi |
| Motor tepe gücü (batarya tarafı) | **≥ 4507 W** | [MODEL] | 5 kW kuralı zaten bağlıyor |
| Motor devir aralığı | **0 … 2040 rpm** | [MODEL] | 50 km/h tavanında, 4:1 redüksiyonla |
| Redüksiyon oranı | **3:1 … 4:1** | [MODEL] | senaryoya göre en iyi oran |
| Batarya (kullanılabilir enerji) | **≥ 417 Wh** | [MODEL] | 3 tur 321 Wh + %30 marj |
| Süreğen güç | ~3041 W | [MODEL] | 3 tur ortalama batarya gücü |

## 3.1 Üç bulgu — sayılardan daha önemli

**(a) Kısıt süre değil.** En yavaş senaryoda 3 tur **6,3 dakika** sürüyor; sınır 20 dakika. "Yetişir miyiz" sorusu yok. Gerçek kısıt **5 kW güç sınırı ve enerji**. Bu, tasarımın her yerini değiştirir: amaç menzil değil, güç sınırı altında hızdır.

**(b) Motorda belirgin bir "diz noktası" var.** Nominal senaryoda tork–tur süresi eğrisi:

| Motor tepe torku | 3 tur süresi | Bir öncekine göre kazanç |
|--:|--:|--:|
| 5 Nm | 723,3 s | — |
| 10 Nm | 426,9 s | 296,4 s |
| 15 Nm | 376,7 s | 50,3 s |
| 20 Nm | 359,4 s | 17,2 s |
| 25 Nm | 353,5 s | 5,9 s |
| 30 Nm | 350,9 s | 2,6 s |
| **35 Nm** | **349,7 s** | 1,3 s  ← diz |
| 40 Nm | 349,1 s | 0,6 s |
| 50 Nm | 348,6 s | 0,0 s |
| 60 Nm | 348,6 s | 0,0 s |

35–40 Nm'den sonra 5 kW kuralı hızı zaten bağlıyor; **daha büyük motor para, ağırlık ve hacim israfıdır.** Bu, "ne kadar büyük olursa o kadar iyi" refleksine karşı sayısal cevaptır.

**(c) Sıralama süre bazlı.** `X = En İyi Süre + Ceza Süresi − Ödül Süresi` (B5 md. 3.1-c). Yani hedef "en az enerji harcamak" **değil**, "enerji yeterken en hızlı bitirmek". Bu, Shell Eco-marathon refleksinin tersidir ve tasarım hedefini doğrudan belirler.

---

# 4. Hangi karar neyi ne kadar değiştiriyor

Bu, dokümanın en önemli tablosudur. Kaynak: `docs/generated/duyarlilik_tablosu.md`.

Referans araç: nominal parametreler, nominal pist, 40 Nm motor → 3 tur **148 Wh**, **5,7 dakika**, ortalama 43,1 km/h.

Her satırda **sadece** o parametre uç değerlerine çekilmiştir; diğerleri nominalde kalır. Enerji etkisine göre sıralıdır — üstteki satırlar üzerinde çalışılmaya en çok değen kararlardır.

| # | Parametre | Kimin kararı | Aralık | 3 tur enerji | Enerji farkı | 3 tur süre |
|--:|---|---|---|---|--:|---|
| 1 | Rejen verimi | **EE** | 0 … 0,70 | 182 → 138 Wh | **34 Wh** | 5,7 → 5,7 dk |
| 2 | Kütle | **Mekanik** | 180 … 320 kg | 123 → 170 Wh | **25 Wh** | 5,6 → 5,8 dk |
| 3 | Cd·A (kabuk) | **Mekanik** | 0,25 … 0,55 | 131 → 169 Wh | **21 Wh** | 5,7 → 5,7 dk |
| 4 | Motor+sürücü verimi | **EE** | 0,80 … 0,93 | 164 → 138 Wh | **16 Wh** | 5,8 → 5,7 dk |
| 5 | Yuvarlanma katsayısı (lastik) | **Mekanik** | 0,008 … 0,018 | 132 → 163 Wh | **15 Wh** | 5,7 → 5,7 dk |
| 6 | Aktarma verimi | **Mekanik** | 0,88 … 0,96 | 159 → 141 Wh | **11 Wh** | 5,7 → 5,7 dk |
| 7 | Yardımcı tüketim | **EE** | 15 … 65 W | 147 → 151 Wh | **4 Wh** | 5,7 → 5,7 dk |
| 8 | Redüksiyon oranı | **Mekanik** | 3 … 9 | 147 → 148 Wh | **1 Wh** | 5,8 → 5,7 dk |
| 9 | Tekerlek yarıçapı | **Mekanik** | 0,22 … 0,30 m | 148 → 147 Wh | **0 Wh** | 5,7 → 5,7 dk |

## 4.1 Bu tablodan çıkan dört karar

**Rejen, tek başına en büyük kaldıraç (34 Wh).** Kütleden de kabuktan da fazla. Sonuç: motor sürücüsü seçilirken **rejen desteği pazarlık konusu değil**, zorunlu özelliktir. Rejen yoksa batarya ~%25 daha büyük olmak zorunda — ve daha büyük batarya daha ağır araç demek, yani 2. satır da kötüleşir.

**Hafiflik, kabuktan önce gelir (25 Wh > 21 Wh).** Ve kütlenin tek etkisi enerji değil: süreyi de etkileyen tek mekanik parametre odur (5,6 → 5,8 dk). Kabuk aerodinamiği 40–45 km/h'de ikinci sırada kalıyor, çünkü aerodinamik direnç bu hızda toplam direncin yarısından azı.

**Redüksiyon oranını enerji için seçmeyin (1 Wh).** Oran, enerjiyi neredeyse hiç etkilemiyor. Seçim ölçütü şu üçü olmalı: (i) motorun verimli devir bandına oturmak, (ii) kalkışta yeterli tekerlek kuvveti, (iii) 50 km/h'de motorun devir sınırını aşmamak.

**Tekerlek yarıçapı enerjiye etkisiz (0 Wh).** Fizik gereği: tekerlekteki iş, yarıçaptan bağımsızdır; yarıçap değişince dişli oranı telafi eder. Seçim ölçütü lastik bulunabilirliği, C_rr, kasis/yer temizliği ve fren disk yerleşimi olmalı — enerji değil.

## 4.2 Sizden gelecek verinin bize kazandırdığı

Yukarıdaki tablo "hangi karar sonucu değiştiriyor" sorusunu cevaplıyor. Bu bölüm tersini soruyor: **siz bir ölçüm getirdiğinizde bizim belirsizliğimiz ne kadar kapanır?**

Yöntem: 9 bilinmeyen parametre ve pist senaryosu kendi aralıklarında 2500 kez rastgele örneklendi, her biri için tur simüle edildi. Sonra tek bir bilinmeyen **ölçülmüş gibi** sabitlenip aynı örneklerle tekrar hesaplandı. Kaynak: `docs/generated/veri_degeri_tablosu.md`.

**Bugünkü durumumuz:** 3 turluk enerji **103 … 224 Wh** arasında olabilir (p5–p95). Bu belirsizlik yüzünden güvenli tarafta kalmak için fazladan batarya ve motor almak zorundayız. Her ölçüm bu fazladan payı geri kazandırır.

| Sıra | Gelecek veri | Kimden | Belirsizliği daraltması | Batarya hedefine etkisi |
|--:|---|---|--:|--:|
| 1 | Pist viraj yarıçapları | Organizasyon | **%30** | −15 Wh |
| 2 | **Rejen verimi** | **EE** | **%20** | **−33 Wh** |
| 3 | Araç kütlesi | Mekanik | %9 | −11 Wh |
| 4 | Kabuk C_d·A | Mekanik | %7 | −6 Wh |
| 5 | Motor+sürücü verimi | EE | %2 | −5 Wh |
| 6 | Lastik C_rr | Mekanik | %3 | −2 Wh |
| 7 | Aktarma verimi | Mekanik | %1 | −3 Wh |
| 8 | Yardımcı tüketim | EE | %0 | −2 Wh |
| 9–10 | Tekerlek yarıçapı, redüksiyon oranı | Mekanik | %0 | 0 Wh |

**Eksi işaret hedefin küçülmesi demektir** — daha hafif, daha ucuz, daha küçük batarya.

Bu tablonun söylediği üç şey:

**(a) İlk üç satır, geri kalan yedisinin toplamından fazla değer taşıyor.** Ölçüm sırası buna göre belirlenmelidir; hepsini aynı anda kovalamak gerekmiyor.

**(b) Rejen verimi tek başına 33 Wh.** Bu, listedeki diğer bütün EE ve mekanik ölçümlerinin toplamından büyük. Motor sürücüsü seçilirken rejen verimi sorulmalı ve mümkünse ölçülmelidir.

**(c) Tekerlek yarıçapı ve redüksiyon oranı bize hiçbir şey kazandırmıyor (%0).** Bu kötü haber değil, iyi haber: **bu iki kararı bizim yüzümüzden beklemenize gerek yok.** Kendi kriterlerinizle (lastik bulunabilirliği, yer temizliği, motor devir bandı, yerleşim) özgürce verebilirsiniz.

## 4.3 İki farklı batarya sayısı: 417 Wh ve 292 Wh

Dokümanda iki sayı geçiyor; çelişki değil, farklı iki sorunun cevabı:

| Yöntem | Sayı | Ne zaman kullanılır |
|---|--:|---|
| **En kötü köşe** — her parametre aynı anda kötü ucunda | **417 Wh** | **Sipariş kararı.** Batarya yarış ortasında biterse tur tamamlanamaz; tek bir kötü sürpriz yeter. |
| **Olasılıksal (p95)** — parametreler bağımsız rastgele | **292 Wh** | **İlerleme takibi.** Ölçümler geldikçe bu sayının düşüşü belirsizliğin kapandığını gösterir. |

Her parametrenin aynı anda kötü uçta olması düşük olasılıklıdır; ama parametreler bağımsız da değildir — ağır araç genelde büyük kabuk ve kötü aerodinamik demektir. Bu yüzden **sipariş en kötü köşeye göre verilir**, p95 ise ekibin ilerleme göstergesidir.

---

# 5. MEKANİK EKİBİNE

## 5.1 Sizden beklediğimiz veri

Aşağıdaki her satır, yukarıdaki tabloların bir varsayımını gerçek ölçümle değiştirir. Geldikçe `sim/model/params.yaml` daralır ve raporlar yeniden üretilir.

| Veri | Neden gerekli | Nasıl elde edilir | Şu anki varsayım |
|---|---|---|---|
| Araç kütlesi (sürücü + 75 kg yolcu dâhil) | Enerji ve tepe tork; 2. sıradaki kaldıraç | Tasarım kütle bütçesi, sonra tartım | 180–320 kg |
| Lastik C_rr | Enerji; 5. sıradaki kaldıraç | Lastik datasheet veya yuvarlanma (coast-down) testi | 0,008–0,018 |
| Kabuk C_d·A | Enerji; 3. sıradaki kaldıraç | CFD veya coast-down testi | 0,25–0,55 m² |
| Tekerlek yarıçapı (yüklü) | Tork↔kuvvet ve devir dönüşümü | Lastik seçimi sonrası ölçüm | 0,22–0,30 m |
| Aktarma verimi ve türü | Enerji; 6. sıradaki kaldıraç | Zincir/kayış/dişli seçimi | 0,88–0,96 |
| Fren yavaşlaması | Tur süresi; viraj girişi hesabı | Fren tasarımı + B2 fren testi (≈10° rampa) | 4,0 m/s² **[VARSAYIM]** |
| Ağırlık dağılımı ve ağırlık merkezi | Viraj hız tavanı doğruluğu | CAD | modellenmiyor |

## 5.2 Size verdiğimiz sayılar ve neyi bağlıyor

| Çıktı | Değer | Sizin hangi kararınızı bağlıyor |
|---|---|---|
| Motor tepe torku (mil) | ≥ 40 Nm (diz 35 Nm) | Motor seçimi, motor kütlesi ve hacmi, montaj yüzeyi |
| Redüksiyon oranı | 3:1 … 4:1 | Aktarma tipi (zincir/kayış/dişli), dişli çapları, yerleşim |
| Motor devir tavanı | ~2040 rpm @ 50 km/h (4:1) | Rulman, aktarma devir sınırı, gürültü/titreşim |
| Tekerlekteki tepe kuvvet | ~600 N mertebesi | Aks, göbek, zincir/kayış mukavemeti |
| Batarya kütlesi (dolaylı) | ≥ 417 Wh → paket kütlesi | Şasi yerleşimi, ağırlık merkezi, muhafaza hacmi |
| Tur profili | 1370 m, 9 viraj, ±11,8 m | Süspansiyon kursu, yer temizliği (kasis), soğutma süresi |

## 5.3 Mekaniğin yazılıma vermesi gereken fiziksel arayüzler

Bunlar "mekanik tasarım bitince bakarız" denemeyecek, **tasarımın içine girmesi gereken** unsurlardır. Tamamı `common/signals.yaml` içinde tanımlıdır.

| Unsur | Gereksinim | Dayanak |
|---|---|---|
| Gaz pedalı | **Çift kanallı**, baskı kalkınca otomatik geri dönen, fren pedalının **sağında** | **[KURAL]** B2 md. 7-a |
| Gaz pedalı tipi | Elle kontrol edilen potansiyometre tipi **yasak** | **[KURAL]** B2 md. 7-a |
| Fren anahtarı | Fren **lambası devresinden bağımsız** ikinci kontak | **[KURAL]** B3 md. K31 + yazılım ihtiyacı |
| Tekerlek hız sensörü | ≥ 24 darbe/tur, Hall; montaj yeri ve hedef çarkı tasarıma girmeli | yazılım ihtiyacı `[R-A19]` |
| Acil durdurma düğmesi | Sürücünün ve dışarıdan görevlinin erişebileceği konum | **[KURAL]** B2 §4 |
| Geri vites anahtarı | Fiziksel anahtar (dinamik sürüş testinde geri gitme zorunlu) | `[R-A15]` |
| Sürüş modu anahtarı | Panelde fiziksel anahtar — sahada dizüstü açmamak için | `[R-A5]` |
| Kalibrasyon kilidi | Anahtarlı; yarışta kazara kalibrasyon değişmesini önler | yazılım ihtiyacı |
| Sıcaklık sensörü yerleşimi | ≥2 paket içi + 1 harici; kablo güzergâhı tasarıma girmeli | **[KURAL]** B3 md. K14 |
| Koruma sınıfı | Tüm elektrik donanımı **≥ IP44** (IP55 tavsiye) — muhafaza tasarımı | **[KURAL]** B2 md. 4-d |

---

# 6. ELEKTRİK-ELEKTRONİK EKİBİNE

## 6.1 Değişmez kural sınırları

Bunlar tasarım tercihi değil, eleme sebebidir.

| Kural | Değer | Dayanak | İhlal sonucu |
|---|---|---|---|
| Motor anlık elektriksel gücü | **≤ 5 kW** | **[KURAL]** B3 md. 3-a | **Diskalifiye** |
| Batarya açık devre gerilimi (%100 SoC) | **≤ 150 V** | **[KURAL]** B2 md. 9.2-k | **Diskalifiye** |
| Sigorta akımı | **Voltaj × Sigorta Akımı ≤ 5 kW** | **[KURAL]** B2 md. 9.2-m | Teknik kontrolden geçememe |
| Kablo taşıma akımı | **RMS ≤ 5 × kesit(mm²)** | **[KURAL]** B2 md. 4-k | Teknik kontrolden geçememe |
| Aşırı akım kesici | **≤ 7 × kesit(mm²)** | **[KURAL]** B2 md. 4-g | Teknik kontrolden geçememe |
| Minimum kablo kesiti (akü–kesici–motor) | **≥ 4 mm²** | **[KURAL]** B2 md. 4-g | Teknik kontrolden geçememe |
| Tahrik sistemi pasif enerji depolama | **≤ 1000 Joule** (kondansatör etiket değeri) | **[KURAL]** B2 md. 7-d | Teknik kontrolden geçememe |
| Koruma sınıfı | **≥ IP44** (IP55 tavsiye) | **[KURAL]** B2 md. 4-d | Teknik kontrolden geçememe |
| Yerleşik şarj birimi | **≥ 500 W**, şebeke–batarya arası **galvanik izolasyon zorunlu** | **[KURAL]** B3 §8 | Teknik kontrolden geçememe |
| İzolasyon izleme cihazı | Zorunlu; eşik altında **≥ 80 dB @ 2 m** sesli uyarı | **[KURAL]** B3 §İzolasyon | **Diskalifiye** |
| Telemetri | Zorunlu | **[KURAL]** B2 teknik kontrol tablosu | **Diskalifiye** |
| Hız sabitleme (varsa) | Frene basınca devre dışı; yalnız >30 km/h'de etkin | **[KURAL]** B2 md. 7-b | — |

## 6.2 Paket gerilimi kararı — akım, sigorta, kablo

Kaynak: `docs/generated/boyutlandirma_raporu.md` §3. Tepe güç 4507 W, süreğen güç 3041 W üzerinden.

| Nominal paket gerilimi | Tepe akım | Süreğen akım | Azami sigorta (B2 9.2-m) | Gereken kablo kesiti |
|--:|--:|--:|--:|--:|
| 48 V | 93,9 A | 63,4 A | 104,2 A | ≥ 18,8 mm² |
| 72 V | 62,6 A | 42,2 A | 69,4 A | ≥ 12,5 mm² |
| 96 V | 46,9 A | 31,7 A | 52,1 A | ≥ 9,4 mm² |

Kesit hesabı iki kuralın **büyüğü** alınarak yapılmıştır: `I_tepe / 5` ve `I_sigorta / 7` (B2 md. 4-g ve 4-k).

**Bu tablodan çıkan karar zinciri:** Gerilimi yükseltmek akımı, kablo kesitini, sigorta boyunu, kontaktör akım sınıfını ve I²R ısısını düşürür. 48 V'tan 96 V'a çıkmak kablo kesitini **yarıya** indiriyor — bu, kablo ağırlığı, bükülebilirlik ve yerleşim demektir. Karşı baskı: 150 V tavanı **[KURAL]**, izolasyon gereksinimlerinin ağırlaşması, ve yüksek gerilimde çalışma güvenliği. Tavsiyemiz 72–96 V bandının değerlendirilmesi; nihai karar `[K-BATARYA]`.

## 6.3 Sizden beklediğimiz veri

| Veri | Neden gerekli | Şu anki varsayım |
|---|---|---|
| Motor + sürücü birleşik verim haritası | Enerji; 4. sıradaki kaldıraç. Şu an sabit verim varsayılıyor (±%10 hata) | 0,80–0,93 |
| Rejen desteği ve verimi | **1. sıradaki kaldıraç (34 Wh)** | 0–0,70 |
| Hücre iç direnci ve kimyası | I²R ısı üretimi, soğutma, gerilim çökmesi, SoC doğruluğu | modellenmiyor |
| Nominal paket gerilimi ve hücre dizilimi | Akım/sigorta/kablo tablosunun tamamı | 48/72/96 V taranıyor |
| Gerçek yardımcı tüketim | 5 kW bütçesinden düşülüyor (aşağıya bakınız) | 15–65 W |
| Motor sürücüsü CAN arayüzü | Tork komutu, durum, hata kodları — yazılımın temel arayüzü | taslak |
| Kontaktör bobin akımı ve geri besleme kontağı | Sürücü devresi, yapışma tespiti | — |
| BYS akım sensörü aralığı | Yukarıdaki tepe akıma göre seçilecek | — |

## 6.4 Yazılımın EE'ye bağımlı olduğu kritik nokta: 5 kW bütçesi

Simülasyonu kurarken ortaya çıkan ve kolayca gözden kaçacak bir ayrıntı:

> **5 kW kuralı toplam elektriksel güce bakar, yalnızca tahrike değil.**

Far, fan, ekran ve telemetri açıkken bu tüketim de 5 kW bütçesinin içindedir. Yazılımdaki güç sınırlayıcı bunu hesaba katmazsa tam gazda kural ~%1,5 aşılır — ve bu, telemetri kaydında görünür. Model ve yazılım artık şu şekilde çalışıyor:

```
tahrike ayrılan bütçe = 4500 W − yardımcı tüketim
```

4500 W, 5000 W kuralının altında bilerek bırakılan paydır (ölçüm gecikmesi ve kontrol salınımı). **EE ekibinden beklenen:** yardımcı tüketimin gerçek değeri ve tepe anları (korna, fan kalkışı). Yardımcı tüketim beklenenden büyükse tahrik bütçesi daralır, bu da tur süresini doğrudan etkiler.

Ayrıca 5 kW savunması tek katmana bırakılmaz; üç katman vardır ve **ikisi sizde**: (a) yazılımsal güç sınırlayıcı, (b) **motor sürücüsünün donanımsal akım limiti**, (c) **`V × I_sigorta ≤ 5 kW` kuralına uygun sigorta seçimi**.

## 6.5 EE'nin yazılıma vereceği sinyaller

Tam liste: `docs/generated/icd_sinyal_tablosu.md` (56 sinyal; 38'i CAN üzerinde, 36'sı güvenlik kritiği). Aşağıdakiler, olmadığı takdirde yazılımın **güvenli tarafa düşüp tork kestiği** sinyallerdir.

| Sinyal | Kaynak | Periyot / zaman aşımı | Gelmezse ne olur |
|---|---|--:|---|
| `bms_dcl` (azami deşarj gücü) | BYS | 100 / 300 ms | 0 W varsayılır → **tork yok** |
| `pack_voltage`, `pack_current` | BYS | 100 / 300 ms | Sürüş izni verilmez |
| `max_cell_temp` | BYS | 200 / 600 ms | En kötü sıcaklık varsayılır, güç düşürülür |
| `contactor_feedback` | BYS | 500 / 1500 ms | Yapışma tespiti yapılamaz |
| `iso_resistance` | İzolasyon | 1000 / 3000 ms | İzolasyon hatası varsayılır → sürüş kilidi |
| `motor_speed`, `motor_temp`, `mcu_fault` | Motor sürücüsü | 50 / 150 ms | Güç sınırlayıcı en kötü durumu varsayar |
| `charge_permit` | BYS | 100 / 300 ms | Şarj durur (YŞB'nin **tek** komut kaynağı) |

**Tasarım kuralı:** Hiçbir sinyal "çıplak" tüketilmez. Her sinyalin bir geçerlilik damgası ve yaşı vardır; **eski veri = yok veri**. Zaman aşımında sıfır değil, yukarıdaki tabloda yazan **güvenli varsayım** uygulanır.

## 6.6 Donanımsal yedek zorunluluğu

Yazılım ekibinin açık taahhüdü: **hiçbir can/yangın güvenliği fonksiyonu yalnızca yazılıma bırakılmayacaktır.** Aşağıdakilerin her birinin donanımsal karşılığı sizde tasarlanmalıdır.

| Fonksiyon | Yazılım katmanı | **Donanım katmanı (sizde)** |
|---|---|---|
| Aşırı sıcaklık kesmesi | BYS yazılımı 70 °C'de keser | Bağımsız termal kesme devresi |
| Acil durdurma | AKS durum makinesi hataya geçer | Doğrudan güç kesme zinciri |
| Şarj/sürüş kilitlemesi | Durum makinesi karşılıklı kilit | Kontaktörlerde donanımsal karşılıklı kilit |
| İzolasyon uyarısı | IMD yazılımı buzzer sürer | Doğrudan elektriksel bağlantı (B3 md. K15) |
| 5 kW sınırı | Güç sınırlayıcı 4500 W hedefler | Sürücü akım limiti + sigorta |

---

# 7. Karar kapıları ve sıra

Hangi kararın hangi veriyi beklediği, hangisinin başkasını kilitlediği:

| Kod | Karar | Kim | Girdi bekliyor | Kilitlediği |
|---|---|---|---|---|
| `[A-S1]` | GPS koordinatlarının talep edilmesi | Takım kaptanı | — (hemen yapılabilir) | Viraj varsayımları, tüm tur süreleri |
| `[K-BATARYA]` | Nominal paket gerilimi ve hücre dizilimi | EE | Enerji ihtiyacı (≥417 Wh) — **hazır** | Kablo, sigorta, kontaktör, izolasyon, BYS |
| `[K-14]` | Motor ve motor sürücüsü | EE + Mekanik | Tork ≥40 Nm, devir ~2040 rpm — **hazır**; rejen desteği şart | Aktarma, verim haritası, CAN arayüzü |
| `[K-AKTARMA]` | Redüksiyon oranı ve aktarma tipi | Mekanik | Motor devir bandı (`[K-14]` sonrası) | Yerleşim, aks, göbek |
| `[K-LASTİK]` | Lastik seçimi | Mekanik | — (hemen başlanabilir) | C_rr, tekerlek yarıçapı, fren |
| `[K-KABUK]` | Kabuk tasarımı | Mekanik | Yerleşim, kütle bütçesi | C_d·A, soğutma giriş/çıkışları |
| `[K-17]` | MCU seçimi | Yazılım + EE | Sinyal sayısı/tipi — **hazır** (56 sinyal) | Kart tasarımı, firmware portu |
| `[K-2]` | CAN ID şeması ve DBC sahipliği | Hepsi | Sinyal listesi — **hazır** | Tüm düğümlerin haberleşmesi |

**Kritik gözlem:** `[K-BATARYA]`, `[K-14]` ve `[K-17]` için gereken girdiler **şu anda hazır**. Bu üç karar, bu dokümanla birlikte toplantıya getirilebilir durumdadır.

---

# 8. Bu dokümanın güvenilmediği yerler

Dürüstlük gereği: aşağıdakiler bilinen zayıf noktalardır.

| Belirsizlik | Etkisi | Nasıl kapanır |
|---|---|---|
| Viraj yarıçapları ve konumları varsayım | Tur süresi, tepe tork | **GPS koordinatlarını talep et** (B1 md. 4.1.1-e) |
| Kasis sayısı/konumu organizasyonca belirleniyor ve değişebilir | Tur süresi, rejen | Yarış haftası teyidi; senaryo taraması bunu kapsıyor |
| Eğim profili grafikten sayısallaştırıldı | Eğim enerjisi ±%3 | GPS yükseklik verisi gelince araç emekliye ayrılır |
| Motor verim haritası yok, sabit verim varsayıldı | Enerji ±%10 | Motor seçimi sonrası gerçek harita girilir |
| Lastik C_rr ve kabuk C_d·A ölçülmedi | Enerji, tepe güç | Coast-down testi veya CFD |
| Rejen stratejisi basit modellendi | Geri kazanım ±%50 | Motor sürücüsü seçimi sonrası ölçüm |
| Hücre iç direnci modellenmiyor | Gerilim çökmesi, I²R ısı, soğutma | EE'den hücre verisi |
| Fren yavaşlaması 4,0 m/s² varsayımı | Tur süresi (viraj girişi) | Fren tasarımı + B2 fren testi ölçümü |
| Enine dinamik (savrulma) modellenmiyor | Viraj hız tavanı yaklaşık | Yarıçaplar gelince ve ağırlık merkezi belli olunca |

---

# 9. Ekler

## 9.1 Dosya dizini

| Dosya | İçerik |
|---|---|
| `docs/generated/boyutlandirma_raporu.md` | Tam boyutlandırma raporu — 9 senaryo kombinasyonu |
| `docs/generated/duyarlilik_tablosu.md` | Duyarlılık tablosu (§4'ün kaynağı) |
| `docs/generated/veri_degeri_tablosu.md` | Bilgi değeri analizi (§4.2'nin kaynağı) |
| `docs/generated/icd_sinyal_tablosu.md` | 56 sinyalin tam ICD tablosu |
| `common/signals.yaml` | Sinyal sözlüğü — tek doğru kaynak |
| `common/vehicle.dbc` | CAN tanımı — tek doğru kaynak |
| `sim/model/params.yaml` | Araç parametre aralıkları — **ölçüm geldikçe burası daraltılır** |
| `sim/track/gebze.yaml` | Pist tanımı; her alan `kaynak` etiketli |
| `sim/track/gebze_elevation.csv` | Eğim profili (275 nokta) |
| `docs/yazilim_mimari_plani.md` | Ana mimari plan |

## 9.2 Yeniden üretme komutları

```
make track     # eğim profilini şartname PDF'inden çıkar ve doğrula
make report    # boyutlandırma + duyarlılık raporları
make sim       # 25 fizik/kural/regresyon testi
make all       # katman sınırı + birim testler + simülasyon
```

## 9.3 Şartname dayanak listesi

| Kitapçık | Bu dokümanda kullanılan maddeler |
|---|---|
| Bölüm 1 — İdari ve Mali Kurallar | 4.1.1-b, 4.1.1-c, 4.1.1-d, 4.1.1-e, 4.1.2-b, 4.1.3-a, 4.1.3-c, Şekil 3, Şekil 4 |
| Bölüm 2 — Teknik Kurallar | 4-d, 4-g, 4-k, 7-a, 7-b, 7-d, 9.2-k, 9.2-m, fren testi, teknik kontrol tablosu |
| Bölüm 3 — Teknik Tasarım Kuralları | 3-a (5 kW), §8 (YŞB), izolasyon izleme, K14, K15, K17, K31 |
| Bölüm 5 — Teknik Kontrol ve Final | 3.1-c (sıralama formülü) |

> **Sürüm uyarısı:** Bu doküman 2026 çevrimi kitapçıklarına dayanmaktadır. 2027 şartnamesi yayımlandığında `tools/sartname_diff.py` ile fark analizi yapılacak ve bu doküman güncellenecektir. Özellikle 5 kW sınırı, 150 V tavanı ve pist tanımı yeniden doğrulanmalıdır.
