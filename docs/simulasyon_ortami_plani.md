---
title: "Simülasyon Ortamı ve Sürücü-Döngüde Platform Planı"
subtitle: "TEKNOFEST Elektromobil — `yazilim_mimari_plani.md` §7 ve §8.1'in genişletilmiş hâli"
date: "26.09.2026"
lang: tr
---

# 0. Bu Doküman Nedir, Ne Değildir

**Nedir:** Ana mimari planın **§7 (Modelleme, Simülasyon ve Strateji)** ve **§8.1 (HIL tezgâhı)** bölümlerinin, "aracın direksiyonunu/gazını/frenini bağlayıp önüne ekran koyalım, sahadaymış gibi sürelim" hedefini de kapsayacak şekilde genişletilmiş hâlidir. Ana planın yerine geçmez; ona takılır.

**Ne değildir:** Bir simülatör ürün tasarımı değildir. Hangi oyun motorunun kullanılacağı burada **kapatılmaz**; kapatılmaması için gereken **arayüz sözleşmesi** tanımlanır. Esneklik, "motoru sonra seçeriz" demekten değil, **motor değişince hiçbir şeyin çöpe gitmemesini garantileyen sözleşmeden** gelir.

**İşaretler** (ana plandaki şema, `S` ön ekiyle — çakışma yok):

| İşaret | Anlamı |
|---|---|
| `[K-Sn]` | Bu dokümana özel **karar kapısı** |
| `[V-Sn]` | **Varsayım** |
| `[A-Sn]` | **Açık soru** |
| `[R-Sn]` | Bu dokümana özel **risk** |
| `[K-n]`, `[R-xx]` | Ana plandaki/risk analizindeki kodlar |

**Dayanak:** `yazilim_mimari_plani.md` v0.1 (24.09.2026) — özellikle §5.1.1 (tork zinciri), §5.7 (HMI), §6.1 (katmanlı yapı), §6.7 (CI), §7 (simülasyon), §8.1 (HIL), §9.2 (sinyal listesi).

---

# 1. Yönetici Özeti — 10 Maddede Duruş

1. **"Simülatör" tek bir şey değil; dört ayrı iş var:** (a) donanım boyutlandırma, (b) yarış stratejisi, (c) yazılım doğrulama, (d) sürücü eğitimi. Bunları tek bir üründe birleştirmeye çalışmak klasik hatadır. Çözüm: **ortak bir fizik çekirdeği + değiştirilebilir kabuklar.**

2. **Fizik çekirdeği bizim, görsel dünya hazır.** Enerji/tork/termal doğruluğu kimseye emanet edilmez — 400+300+200 puanlık rapor başlıkları ve tüm donanım boyutlandırması buna dayanıyor. Ama piksel üretmek için tekerlek yeniden icat edilmez.

3. **Altın kural: fizik çekirdeği saatten bağımsızdır.** Tek giriş noktası `plant_step(dt)`. Aynı kod üç hızda koşar: gerçek zamanlı (sürücü döngüde), 1000× hızlı (optimizasyon/RL), tek adım (CI regresyonu). Bu kural, ana plandaki *"uygulama katmanında `#include "stm32f4xx_hal.h"` geçmez"* kuralının simülasyon tarafındaki karşılığıdır.

4. **Sürücü-döngüde kurulum ayrı bir proje değil, §8.1'deki HIL tezgâhının büyümüş hâlidir.** Tezgâhta zaten gerçek gaz pedalı, fren anahtarı, acil stop var. Eklenecekler: bir direksiyon açı sensörü, bir ekran, bir de tekerlek hız darbesi geri beslemesi.

5. **Gerçek VCU firmware'i sanal aracı sürer (VCU-in-the-loop).** Tek başına bu özellik `[R-A7]`, `[R-A15]`, `[R-A19]`, `[R-B4]`, `[R-B5]`, `[R-C3]`, `[R-C4]` risklerini **araç olmadan** test edilebilir yapar.

6. **Direksiyon araçta mekaniktir ve öyle kalacaktır.** Steer-by-wire yok. Simülasyon için gereken tek şey kolona takılan bir **mutlak açı sensörü**dür. Bu, araç fiziğine dokunmayan, geri alınabilir bir eklentidir.

7. **Otonom "yarışacak arkadaş" yarışta direksiyon tutmaz.** `[V-S1]` Elektromobil sürücülü bir kategoridir (K30 ayak pedalı zorunluluğu, K34 sürücü göstergesi, koltuk/emniyet kemeri maddeleri bunu açıkça gösteriyor). Ajanın ürünü **direksiyon girdisi değil, ideal hız profili ve viraj çizgisidir**; onu insan sürücü HMI üzerinden takip eder. Bu, ana planın §7.3'te zaten istediği şeydir — biz sadece onu üretecek makineyi kuruyoruz.

8. **Önce optimal kontrol, sonra pekiştirmeli öğrenme.** Minimum tur süresi problemi çözülmüş bir problemdir; CasADi/IPOPT ile deterministik, tekrarlanabilir ve **raporda savunulabilir** sonuç verir. RL heyecan verici ama jüriye "neden bu çizgi?" sorusunun cevabını veremez. RL, Faz S3'te ayrı bir araştırma koludur.

9. **Pist bir günde yeniden üretilebilir olmalı.** 2027 pisti değişebilir `[A-S4]`. Bu yüzden pist **tek bir CSV'den** (merkez çizgi + genişlik + eğim) türetilir; oyun motorunda elle modelleme yasaktır.

10. **Yatırım kademelidir ve her kademe tek başına işe yarar.** Faz S0 sıfır donanım (ve zaten Faz 0'ın çıktısını üretir), Faz S1 bir oyun direksiyonu maliyeti, Faz S2 gerçek kokpit. Herhangi bir kademede durulsa bile o ana kadar yapılan iş çöpe gitmez.

---

# 2. Ne İşe Yarıyor — Dört Kullanım Ekseni

Bu tablo, "neden uğraşıyoruz" sorusunun tek cevabıdır. Bir özellik bu tablodaki bir satıra hizmet etmiyorsa yapılmaz.

| # | Eksen | Kimin işi | Ne zaman gerekli | Somut çıktı | Ana plan ref. |
|---|---|---|---|---|---|
| **E1** | **Boyutlandırma** | Yazılım → Mekanik/EE | **Hafta 1–4 (en kritik)** | Tepe tork, süreğen güç, dişli oranı, batarya kapasitesi, soğutma yükü, tepe akım profili | §7.1, §14.2 |
| **E2** | **Strateji** | Yazılım → Sürücü | Hafta 10+ | Hedef hız profili, viraj çizgisi, rejen haritası, tur enerji bütçesi | §7.3, §7.4 |
| **E3** | **Yazılım doğrulama** | Yazılım → Yazılım | Hafta 4+ | Senaryo koşucu, gecelik regresyon, hata enjeksiyonu, "sanal tur süresi" CI metriği | §6.6, §8.1 |
| **E4** | **Sürücü eğitimi + ergonomi** | Yazılım → Sürücü/Mekanik | Hafta 10+ | Pist ezberi, hız profili alışkanlığı, ekran okunabilirliği, pedal/direksiyon yerleşimi | §5.7.2, `[R-A15]` |

> **Sıralamaya dikkat:** E1 projenin **kritik yolunda**dır (tedarik süresi en uzun kalem — §13.2). E4 en görünür olan ama en geç gerekendir. "Ekran koyup sürelim" hevesiyle E1'i geciktirmek, bu planın en büyük riskidir → `[R-S1]`.

---

# 3. Mimari — Katmanlar ve Değiştirilebilirlik

```
╔══════════════════════════════════════════════════════════════════════════╗
║ KOKPİT KATMANI                        (Faz S1: oyun direksiyonu          ║
║  direksiyon · gaz pedalı · fren · mod anahtarları · acil stop · HMI       ║
║                                        Faz S2: aracın gerçek aksamı)     ║
╚═══════════════════════════╤══════════════════════════════════════════════╝
                            │  DriverInput  (≥100 Hz)
╔═══════════════════════════▼══════════════════════════════════════════════╗
║ GERÇEK ELEKTRONİK KATMANI                          [DIL modunda atlanır] ║
║  ┌──────────────┐   CAN    ┌──────────────────────────────────────────┐  ║
║  │ GERÇEK AKS   │◄────────►│ SİM KÖPRÜ MCU                            │  ║
║  │ (VCU kartı)  │          │ · fizik destekli sahte BYS/sürücü/IMD/YŞB│  ║
║  │              │  hall    │ · tekerlek hız DARBESİ üretimi  ◄── kritik│ ║
║  │              │◄─────────┤ · pedal/anahtar enjeksiyonu              │  ║
║  └──────┬───────┘          └────────────────────┬─────────────────────┘  ║
║         │ SPI/UART                              │ USB/UDP                ║
║  ┌──────▼───────┐                               │                        ║
║  │ GERÇEK EKRAN │                               │                        ║
║  └──────────────┘                               │                        ║
╚═════════════════════════════════════════════════╪════════════════════════╝
                            PlantCommand (50 Hz)  │  PlantState (≥100 Hz)
╔═════════════════════════════════════════════════▼════════════════════════╗
║ ★ FİZİK ÇEKİRDEĞİ (plant) — BİZİM, OTORİTE, SAATTEN BAĞIMSIZ ★           ║
║  ┌──────────────┬──────────────┬──────────────┬──────────────┐           ║
║  │ Boyuna/yanal │ Güç aktarma  │ Batarya      │ Termal       │           ║
║  │ dinamik (L0…L3)│ motor+sürücü│ OCV-R, SoC  │ RC modelleri │           ║
║  └──────────────┴──────────────┴──────────────┴──────────────┘           ║
║  ┌────────────────────────────────────────────────────────────┐          ║
║  │ PİST MODELİ: s-koordinatı · eğrilik · genişlik · eğim ·    │          ║
║  │ kasis · yüzey — TEK CSV kaynağından üretilir               │          ║
║  └────────────────────────────────────────────────────────────┘          ║
╚═══════╤══════════════════════════╤═══════════════════════╤═══════════════╝
        │ SIM-ICD                  │ SIM-ICD               │ telemetri paketi
        ▼                          ▼                       ▼  (§5.3.3 formatı!)
┌───────────────────┐   ┌────────────────────┐   ┌────────────────────────┐
│ DÜNYA KATMANI     │   │ AJAN KATMANI       │   │ YER İSTASYONU          │
│ W0 2D kuşbakışı   │   │ · offline optimum  │   │ (gerçek uygulama,      │
│ W1 basit 3D       │   │ · takipçi (ghost)  │   │  değiştirilmeden       │
│ W2 CARLA/Unity    │   │ · RL (Faz S3)      │   │  simülatörden beslenir)│
│ W3 fotogerçekçi   │   └────────────────────┘   └────────────────────────┘
└───────────────────┘
```

**Mimarinin tek savı şu:** Ok işaretlerinin üzerindeki **mesaj sözleşmeleri** (SIM-ICD) sabit kaldığı sürece, kutuların içi istendiği zaman değiştirilebilir. Dünya katmanını W0'dan W2'ye taşımak, fizik çekirdeğinde **tek satır** değişiklik gerektirmez. Ana plandaki `[K-1]` ECU topolojisi tartışmasının mantığı birebir aynıdır: *"CAN arayüzü sabit kaldığı sürece geçiş maliyetsizdir."*

## 3.1 Kritik tasarım kararı: fiziği kim sahiplenir?

| Seçenek | Açıklama | Artı | Eksi |
|---|---|---|---|
| **A — Biz otorite** | Oyun motoru yalnızca poz alır ve çizer | Enerji/güç sayıları bizim, doğrulanabilir; deterministik; CI'da koşar; rapor savunması net | Yanal dinamik + lastik modelini biz yazacağız; direksiyon hissi bize kalmış |
| **B — Motor otorite** | Assetto Corsa/BeamNG fiziği koşar, biz telemetri okuruz | En iyi sürüş hissi, bedava lastik modeli | 5 kW'lık bir quadricycle'ı motorun araç şablonuna **yaklaştırmak** zorundayız; enerji sayıları türetilmiş olur; kapalı kaynak; CI imkânsız |
| **C — Eş-simülasyon** | Motor yanal+lastik+çarpışma, biz güç aktarma+batarya+termal | Profesyonel DIL'in yaptığı (CarMaker+Simulink, rFpro+harici model) | İki fizik motorunu her adımda senkronlamak; kararlılık ve gecikme sorunları; en yüksek karmaşıklık |

**`[K-S1]` Öneri: Seçenek A.** Gerekçe: E1 ve E2 eksenleri (boyutlandırma + strateji) projenin kritik yolunda ve **sayısal doğruluk** istiyor; E4 (sürüş hissi) ise "yeterince iyi" ile idare edebilir. Seçenek B bunu tersine çeviriyor. Seçenek C'yi ilk yıl kaldıramayız.

> **Kaçamak yol:** Sürüş hissi eğitimi için Assetto Corsa gibi bir ürünü **mühendislik döngüsünün tamamen dışında**, tek başına bir "sürücü antrenman aracı" olarak kullanmak serbesttir ve ucuzdur (§6, W-tablosu). Yeter ki oradan çıkan hiçbir sayı rapora veya boyutlandırmaya girmesin.

---

# 4. Fizik Çekirdeği — Kademeli Sadakat

Simülasyon projelerini öldüren şey, ilk günden L3 hedeflemektir. Kademeler **ayrı ayrı teslim edilebilir** ve her biri bir kullanım eksenini açar.

| Kad. | Model | Ek girdi ihtiyacı | Neyi açar | Ne zaman |
|---|---|---|---|---|
| **L0** | Boyuna nokta-kütle (§7.1'deki denklemler) | m, C_rr, C_d·A, i, r, η | **E1 boyutlandırma** | **Hafta 1–2** |
| **L1** | + s-koordinatında pist, viraj hız tavanı, ileri-geri geçişli hız profili (QSS tur süresi) | Pist merkez çizgi + eğrilik + a_y_max | **E2 strateji**, tur süresi–enerji Pareto | Hafta 3–4 |
| **L2** | + tek izli (bisiklet) model, yaw dinamiği, lineer/basitleştirilmiş lastik | I_z, ön/arka aks mesafeleri, viraj sertlikleri C_α, μ | **E4 sürülebilirlik** — direksiyon anlam kazanır | Hafta 6–10 |
| **L3** | + yük transferi, 4 tekerlek, basit süspansiyon, banking/kasis, Pacejka-lite | CoG yüksekliği, iz genişliği, yay/damper, fren dağılımı | Kasis/fren davranışı, ön-arka rejen dağılımı | Hafta 18+ (opsiyonel) |
| **L4** | Tam çoklu-cisim, esnek gövde, detaylı lastik | — | — | **Yapılmayacak.** Gerekirse hazır motor. |

**Dikey eksen — güç/enerji modeli (her L kademesiyle dik açıda çalışır, hepsinde aynı):**

```
P-modeli (bizim asıl değerimiz — hiçbir oyun motorunda karşılığı yok):
  · Motor verim haritası  η(T, ω)          ← EE/tedarikçi veri sayfası
  · Sürücü verimi          η_inv(I)
  · Batarya:  V_bara = V_ocv(SoC) − I·R_iç(SoC,T)
  · Kulon sayımı + Wh entegratörü          ← §5.2.3 ile AYNI kod olmalı
  · Termal: batarya/motor/sürücü RC ağı → derate eşikleri (45/55/70 °C)
  · 5 kW sınırı ve sınırlayıcı zinciri     ← §5.1.1 ile AYNI kod olmalı
```

> **`[V-S2]` Kod paylaşımı varsayımı:** SoC hesabı, Wh entegratörü ve sınırlayıcı zinciri simülasyonda **yeniden yazılmaz**; firmware'in uygulama katmanındaki C kodu derlenip çağrılır (§6.1 zaten bunu mümkün kılıyor). Aksi hâlde iki ayrı hata kaynağı olur — ana planın *"gösterge ve telemetri aynı sinyalden beslenir"* ilkesinin buradaki karşılığı.

**`[K-S2]` Çekirdeğin dili.**

| Seçenek | Değerlendirme |
|---|---|
| Saf Python + NumPy | En hızlı geliştirme, ekip biliyor, L2'de ~1 kHz gerçek zaman rahat karşılanır |
| C çekirdek + Python sarmalayıcı | RL/gecelik tarama için 10–100× hızlı; firmware ile kod paylaşımı doğal |
| **Karma (önerilen)** | **Plant Python/NumPy; VCU uygulama katmanı C olarak derlenip `cffi` ile çağrılır.** SIL özelliği korunur, öğrenme maliyeti düşük. Faz S3'te RL darboğaz olursa plant da C'ye taşınır — **arayüz aynı olduğu için maliyetsiz.** |

---

# 5. SIM-ICD — Arayüz Sözleşmesi

Bu bölüm, dokümanın en önemli parçasıdır. Mimarinin esnekliği tamamen buradan gelir. `common/protocol/` altında, telemetri protokolüyle **aynı** altyapıyı kullanır (C struct + Python parser, tek kaynak).

```
DriverInput        kokpit → çekirdek        ≥100 Hz
  t_ms u32 | seq u16
  steer          i16   1e-4 rad     (sağa pozitif)
  throttle_A/B   u16 ×2  ham ADC    ← gerçek pedalın iki kanalı, ham!
  brake          u16   0–1000 ‰     (veya bar ×10)
  mode u8 (ECO/NORMAL/GERI/SURUNME) | buttons u16

PlantCommand       VCU → çekirdek           50 Hz
  torque_cmd  i16  0.1 Nm | dir u8 | enable u8 | regen_limit i16 0.1 A
  ↑ Gerçek CAN 0x201 `MCU_Cmd` mesajının birebir aynası (§4.3.2)

PlantState         çekirdek → herkes        ≥100 Hz
  t_ms u32 | seq u16 | ver u8
  poz      : x,y,z i32 mm            | yaw,pitch,roll i16 1e-4 rad
  hareket  : v_x,v_y i16 0.01 m/s    | yaw_hizi, a_x, a_y
  teker    : omega[4] i16 0.1 rad/s  | kayma[4] i8 %
  güç      : T_motor_gercek, n_motor, I_pak, V_pak, P_elek, SoC, Wh_kalan
  termal   : T_hucre_max, T_motor, T_surucu
  pist     : s_m, yanal_sapma_m, tur, sektor, tur_suresi_ms, pist_disi u8
  ★ tanı   : aktif_sinirlayici u8   ← §5.1.1'deki 7 sınırlayıcıdan HANGİSİ kesiyor
  bayrak   : arac_durumu, hata_sinifi, link_durumu
```

**Üç tasarım kuralı:**

1. **Taşıma:** UDP loopback (aynı makinede) / UDP LAN (ayrı makinelerde). Prototipte `msgpack`, nihai sürümde sabit boyutlu binary struct. `ver` baytı ilk günden konur — telemetri paketinde olduğu gibi.
2. **`aktif_sinirlayici` alanı ihmal edilmesin.** §5.1.1'de yedi sınırlayıcı var ve "en kısıtlayıcı kazanır". Sahada "araç neden hızlanmıyor?" sorusunun cevabını veren tek şey bu bayttır. Simülasyonda bedava, araçta da telemetriye eklenmeli.
3. **★ PlantState → telemetri paketi köprüsü:** Çekirdek, `PlantState`'i §5.3.3'teki **gerçek telemetri paketi formatına** çevirip UDP'den yayınlayabilmelidir. Sonuç: **yer istasyonu uygulaması, tek satır değiştirilmeden simülatörden beslenir.** Bu sayede yer istasyonu, CSV yazıcı, doğrulayıcı, 60 s geri sayımı ve arayüz — hepsi radyo donanımı gelmeden, gerçekçi veriyle test edilir. `[R-A1]`, `[R-A2]`, `[R-B1]` için en ucuz sigortadır.

---

# 6. Hazır Çözüm Taraması

Araştırmanın özeti. **Rol ayrımına dikkat:** hiçbir aday "her şeyi" yapmıyor; her biri bir rolde iyi.

| Aday | Rol | Lisans | Artı | Eksi | Karar |
|---|---|---|---|---|---|
| **CARLA** (`ue4-dev` 4.26 / `ue5-dev` 5.5) | Dünya + sensörler | MIT, ücretsiz | **OpenDRIVE (`.xodr`) doğrudan içe aktarma** → GPS'ten pist bir günde; olgun Python API; kamera/lidar/GNSS (ileride Robotaxi yolu); ROS köprüsü; büyük harita desteği | GPU aç (≥6 GB VRAM pratikte); kurulum ağır; kendi araç fiziği vasat (zaten devralıyoruz); FFB desteği zayıf | **W2 için birincil aday** |
| **Godot 4** | Dünya | MIT | Çok hafif, Linux'ta sorunsuz, dış UDP'den poz sürmek trivial, tam açık kaynak, düşük GPU | Otomotiv araçları yok; pist içe aktarma elle boru hattı ister; görsel kalite emek | **W1 için birincil aday / düşük GPU çıkış yolu** |
| **Unity (URP)** | Dünya | Personal ücretsiz | Kaynak bol, C#, varlık mağazası, OpenDRIVE ve FFB eklentileri mevcut | Kapalı kaynak, lisans politikası geçmişte oynadı, sanat bir zaman kuyusu | Alternatif |
| **Assetto Corsa** | **Sürüş hissi / sürücü antrenmanı** | ~€10–20 | Sınıfının en iyi direksiyon hissi ve FFB; devasa mod ekosistemi; fotogrametriden pist üretme topluluğu olgun; paylaşımlı bellek + UDP telemetri çıkışı | Windows; **fizik bizde değil** → plant yapılamaz; 5 kW quadricycle ancak yaklaşık modellenir; kapalı | **Mühendislik döngüsünün DIŞINDA, ayrı antrenman aracı olarak evet** |
| **BeamNG.tech** | Dünya + fizik | Akademik lisans (başvuru ile, ücretsiz) | Yumuşak gövde fiziği, BeamNGpy ile senaryo otomasyonu, araç dinamiği ciddi, akademik yayın altyapısı | Başvuru akademik personel e-postası istiyor `[A-S5]`; Windows ağırlıklı; `jbeam` araç yazımı gerçek bir öğrenme eğrisi | Danışman hocayla başvurmaya değer; **kritik yola konmaz** |
| **Simulink + Vehicle Dynamics Blockset (+ Unreal görselleştirme)** | Fizik + dünya | Kampüs lisansı varsa ücretsiz | Formula Student takımlarının kanıtlı yolu (Coventry PR87E, DynamiΣ PRC); hazır araç modelleri ve DIL örnekleri; kod üretimiyle HIL'e taşınabilir | Kampüs lisansına bağımlı `[A-S1]`; git/CI/açık kaynak akışına zor oturur; ekip MATLAB bilmiyorsa yavaş | **Lisans teyit edilirse güçlü alternatif** `[K-S8]` |
| **rFactor 2 / AMS2 / iRacing** | Sürüş hissi | Ücretli, kapalı | Profesyonel hissiyat | Araç modlamak çok zor, kapalı | Elendi |
| **MetaDrive / TORCS / Gymnasium** | RL ortamı | Açık | Çok hızlı, headless | Görsel yok denecek kadar basit; bizim araç değil | **Gereksiz** — kendi headless çekirdeğimiz bu işi yapacak |
| **3D Gaussian Splatting** (HUGSIM, GaussianRPG, Street Gaussians) | Fotogerçekçi görsel | Açık kaynak, araştırma seviyesi | Pistin drone videosundan **gerçekten fotogerçekçi** görüntü; kapalı çevrim demoları mevcut | Araştırma olgunluğu; çarpışma/fizik ayrı çözülmeli; GPU çok aç; boru hattı ağır | **Faz S3 "vitrin" kolu** — tanıtım/video değeri yüksek, mühendislik değeri düşük |
| **Webots / Gazebo** | — | Açık | Robotik standardı | Yüksek hızlı araç dinamiği ve görsel zayıf | Elendi |

## 6.1 Dünya katmanı da kademelidir (W0→W3)

Fizik çekirdeğindeki L kademelerinin görsel taraftaki karşılığı. **Esnekliğin somut hâli budur:** W0'dan W3'e geçişler birer *takas*, birer *yeniden yazım* değil.

| Kad. | Ne | Teknoloji | Emek | Neyi açar |
|---|---|---|---|---|
| **W0** | 2D kuşbakışı pist + araç + hedef hız şeridi | **`pyqtgraph`** — yer istasyonunda yeni bir sekme (§5.4.2'de zaten seçili) | ~1 gün | E1, E2, E3 tamamen. Strateji görselleştirme. |
| **W1** | Basit 3D birinci şahıs; düz renkli geometri, OpenDRIVE'dan üretilmiş yol | Godot 4 (veya CARLA) | ~2 hafta | **E4 — "sürülebilir" eşiği burada geçilir** |
| **W2** | Gerçek geometri + ortofoto doku + çevre (bina, ağaç) | CARLA / Unity | ~4 hafta | Pist ezberi, gerçekçi görüş açısı, anten gölgeleme sezgisi |
| **W3** | Fotogerçekçi (fotogrametri veya 3DGS) | Meshroom/RealityCapture veya 3DGS | Belirsiz | Tanıtım, video, sponsor. **Kritik yolda değil.** |

**`[K-S3]` Dünya katmanı seçimi — Hafta 8.** Karar kriterleri: (1) takımın GPU envanteri `[A-S6]`, (2) Linux mi Windows mu, (3) ileride Robotaxi/otonom hedefi var mı (varsa CARLA çok öne geçer), (4) ekipte C# / GDScript / Python dağılımı. **W0 her koşulda yapılır ve her zaman çalışır durumda tutulur** — dünya katmanı çökse bile E1–E3 devam eder.

---

# 7. Pist Üretim Hattı

> **Tek kural: pist elle modellenmez.** 2027 pisti değişirse `[A-S4]`, her şeyin bir günde yeniden üretilmesi gerekir.

```
KAYNAK (tek dosya)
  sim/track/gebze_2026.csv
     x_m ; y_m ; z_m ; w_sol_m ; w_sag_m ; banking_rad ; yuzey_kodu
     ↑ TUMFTM/racetrack-database formatıyla uyumlu tutulur
       → global_racetrajectory_optimization kodu DOĞRUDAN çalışır
                    │
        `make track` │  (sim/track/build_track.py)
                    ▼
  ┌──────────┬──────────────┬────────────────┬─────────────────┐
  │ .xodr    │ .obj / .fbx  │ s-tablosu      │ kasis/yüzey     │
  │ OpenDRIVE│ mesh         │ (eğrilik, eğim)│ katmanı         │
  │ → CARLA  │ → Godot/Unity│ → L1 strateji  │ → L3            │
  └──────────┴──────────────┴────────────────┴─────────────────┘
```

**Merkez çizgi nereden gelir? (öncelik sırasıyla)**

1. **TÜBİTAK'tan resmî GPS koordinatları** — B1 md. 4.1.1-e talep üzerine veriyor (ana planda §5.1.4'te zaten not düşülmüş). **Bu talep bu hafta yazılmalı** `[A-S2]`.
2. **Kendi RTK/GNSS ölçümümüz** — piste erişim varsa bir tur yürüyerek/bisikletle `[A-S3]`.
3. **Uydu görüntüsünden elle dijitalleştirme** — 1–2 saatlik iş, ±2–3 m hata. **Yer tutucu olarak bugün yapılabilir**, 1 ve 2 gelince değiştirilir. Boru hattı kurulduğu için değişim maliyetsizdir.
4. **Kendi telemetri GPS logumuz** — ilk test sürüşünden sonra otomatik iyileştirme.

**Eğim profili** şartnamede verilmiş (B1 Şekil 4) → `z_m` sütunu. **Kasis konumları** ve zemin farklılıkları `yuzey_kodu` ile işaretlenir; L3'te yük transferine, L1'de hız tavanına girer.

---

# 8. Kokpit Donanımı

## 8.1 Aşama 1 — "Masa" (Faz S1)

| Kalem | Not |
|---|---|
| FFB direksiyon seti (Logitech G29/G923, Moza R3/R5 sınıfı) | Linux'ta `evdev`/SDL, Windows'ta DirectInput ile okunur. **Amaç sürüş hissi ve pist ezberi.** |
| Monitör (1 veya 3) | Görüş açısı ne kadar genişse pist ezberi o kadar iyi transfer olur |
| PC | `[A-S6]` GPU envanterine göre W1/W2 kararı |
| **Gerçek gaz pedalı (2 kanal)** | §8.1 HIL tezgâhında **zaten var** — oyun direksiyonunun pedalı yerine bu kullanılır, VCU'ya bağlanır |

## 8.2 Aşama 2 — "Kokpit" (Faz S2, aracın gerçek aksamı)

| Kalem | Çözüm | Not |
|---|---|---|
| **Direksiyon açı sensörü** | Manyetik **mutlak** enkoder (AS5047P / AS5600 sınıfı) kolona kuplajla; ±0,1° yeter | Mutlak olmalı — açılışta sıfır arama yok. Araç fiziğine dokunmayan, geri alınabilir eklenti. |
| Direksiyon kuvvet geri beslemesi | **Yapılmıyor** | Gerçek araçta da FFB yok, mekanik rack var. Hissiyat eğitimi Aşama-1'de yapılır. Kokpitin amacı **ergonomi + VIL**. |
| **Fren analog sensörü** | Hidrolik hatta basınç sensörü (0–100 bar) **veya** pedal yolu potansiyometresi | `[K-S5]` Bu araç donanımına mı girecek yoksa tezgâha mı özel kalacak? **Kural notu:** Fren lambası her hâlükârda mekanik NK anahtarla sürülür (K31); bu sensör yalnızca okuma amaçlıdır, lamba devresine **dokunmaz.** |
| Gerçek koltuk + simit + kolon | Mekanik ekiple ortak | Ergonomi ve görüş alanı doğrulaması (K34 ekran konumu) |
| Gerçek HMI ekranı | §5.7 kartı | Simülasyonda gerçek ekran görüntüsü → video/rapor malzemesi |
| Gerçek acil stop, mod anahtarları, geri vites anahtarı | §8.1'de zaten var | — |
| **★ Tekerlek hız darbesi geri beslemesi** | Sim köprü MCU'da timer/PWM çıkışı → VCU'nun hall girişi | **En çok atlanan detay.** Bu olmadan VCU hızı sıfır görür; hız sınırlayıcı, sürünme modu, tur sayacı, kalibrasyon — hiçbiri test edilemez. |

## 8.3 Gecikme bütçesi

```
Direksiyon/pedal okuma (USB HID 1 kHz / ADC)      ≤  2 ms
Fizik çekirdeği adımı (500–1000 Hz)                1–2 ms
CAN tork döngüsü                                    20 ms  ← gerçek araçtaki ile AYNI (50 Hz)
UDP loopback                                       <  1 ms
Render + ekran (60 Hz + 1 kare gecikme)           ≤ 25 ms
──────────────────────────────────────────────────────────
Hareket → ışık toplam                    hedef ≤  50 ms
```

> 20 ms'lik CAN döngüsü burada bir **kusur değil, özellik**tir: gerçek araçtaki tork komutu da 50 Hz'dir (§4.3.2, `0x201`). Sürücünün simülatörde hissettiği gecikme, sahada hissedeceğinin aynısıdır. **80 ms üzerinde** sürücü "araç kayıyor" der — o noktada önce render yolu incelenir.

---

# 9. Döngü Kapatma — Dört Mod

Aynı fizik çekirdeği, dört farklı kuşatma. **Hepsi aynı senaryo dosyalarını (`sim/scenarios/*.yaml`) kullanır.**

| Mod | Sürücü | VCU | Plant | Dünya | Ne için | Ne zaman |
|---|---|---|---|---|---|---|
| **SIL** | Betik/ajan | PC'de derlenmiş uygulama katmanı | Çekirdek | Yok | CI regresyonu, strateji, RL eğitimi | **Faz S0** |
| **HIL** | Betik | **Gerçek kart** | Çekirdek + köprü MCU | Opsiyonel | Firmware doğrulama, gecelik senaryolar, hata enjeksiyonu | **Faz S2** |
| **DIL** | **İnsan** | PC'de derlenmiş | Çekirdek | 3D | Sürücü eğitimi, strateji provası, ergonomi | **Faz S1** |
| **VIL** | **İnsan** | **Gerçek kart + gerçek pedal/direksiyon** | Çekirdek | 3D | Tam entegrasyon; teknik kontrol provası; **video malzemesi** | **Faz S2** |

**VIL modunun getirdikleri — araç olmadan test edilebilen riskler:**

| Risk | VIL'de nasıl test edilir |
|---|---|
| `[R-A7]` 5 kW aşımı | Kalkışta ve kasis sonrasında gerçek VCU'nun sınırlayıcı zinciri gerçek pedal girdisiyle koşar; `P_elek` ve `aktif_sinirlayici` izlenir |
| `[R-A15]` Dinamik testte durma | Sürünme modu ve hill-hold, sanal rampa/kasis üzerinde 10× denenir — araç yokken |
| `[R-A19]` Hız kalibrasyonu | Tekerlek darbesi geri beslemesi bilinen bir lastik çevresiyle üretilir; VCU'nun gösterdiği hız ile plant'in gerçek hızı karşılaştırılır. **%2 kuralı burada kanıtlanır.** |
| `[R-B4]` Tur takibi | GPS geofence + mesafe + buton, üç kaynak sanal turda çapraz doğrulanır |
| `[R-B5]` Enerji yönetimi | 3 tur sanal olarak koşulur; kalan Wh, gerçek BYS koduyla hesaplanır |
| `[R-C3]` APPS makullüğü | Köprü MCU bir kanala hata enjekte eder; 100 ms içinde tork sıfırlanıyor mu ölçülür |
| `[R-C4]` Rejen ↔ CCL | Sanal batarya SoC %95'e geldiğinde CCL düşer; VCU rejeni kısıyor mu görülür |

> Bu tablo, planın **maliyet gerekçesidir**. Bir oyun direksiyonu + bir enkoder + bir ekranın karşılığı: yedi diskalifiye/eleme riskinin araç gelmeden test edilebilmesi.

**Faz S3 opsiyonu — "Araç-döngüde":** Gerçek araç makaralı tezgâh (dyno/rollers) üzerinde, ekran önünde, simülasyonu sürer. Görsel etkisi çok yüksek, mühendislik getirisi VIL'in üzerine sınırlı. Güvenlik prosedürü ayrıca yazılmalı (HV, dönen tekerlek, acil stop erişilebilirliği). **Kritik yola konmaz.**

---

# 10. "Yarışacak Arkadaş" — Otonom Ajan

## 10.1 Kural çerçevesi — önce bu

`[V-S1]` Elektromobil **sürücülü** bir kategoridir: gaz pedalı ayak kontrollü olmak zorunda (K30), hız göstergesi sürücünün görüş alanında olmalı (K34), araç içi kamera sürücüyü kaydeder (K35). Araçta ayrıca kart bilgisayar da yasak (K1) — bir otonom yığını çalıştıracak donanım zaten konulamaz.

**Sonuç: ajan yarışta direksiyon tutmaz. Ajanın ürünü bir kontrol sinyali değil, bir referans profilidir.** Bu bir kısıtlama değil, planın zaten istediği şeydir — §7.3'ün son cümlesi: *"Çıktı = sürücüye gösterilen hedef hız profili... Bu **araçta** hesaplanır (önceden yüklenmiş tablo + GPS konumu), merkezden komut gelmez."*

Ajanın gerçek değerleri: (1) o tabloyu **optimal** olarak üretmek, (2) simülatörde tekrarlanabilir bir **hayalet tur** (ghost) sağlamak, (3) sürücünün ne kadar zaman kaybettiğini sektör sektör göstermek, (4) takım için güçlü bir öğrenme ve tanıtım kolu — ve ileride ayrı bir Robotaxi/otonom kategorisine açılan kapı.

## 10.2 Üç katman

**Katman 1 — Offline global optimum (ANA YOL)**

```
Girdi : pist (merkez çizgi + genişlik + eğim) + araç (L2/L3 parametreleri)
Amaç  : min(tur süresi)
Kısıt : P_elek ≤ 4500 W          (K11, [R-A7] — hedef değer, kural 5000)
        Σ E ≤ E_kullanılabilir   (batarya)
        v(s) ≤ v_max(s)          (viraj/kasis/50 km/h)
        T_bat ≤ 55 °C            (derate başlamasın)
        Σ t ≤ 20 dk              (K36)
Yöntem: (a) minimum eğrilik çizgisi  — hızlı, iyi yaklaşım, ilk sürüm
        (b) min tur süresi optimal kontrol — s-koordinatında Gauss-Legendre
            kolokasyon → NLP → IPOPT (CasADi ile algoritmik türev)
Çıktı : racing_line.csv  [ s, x, y, v_hedef, T_hedef, rejen_hedef ]
```

Hazır temel: **`TUMFTM/global_racetrajectory_optimization`** (MIT lisanslı; minimum eğrilik + minimum tur süresi, güç aktarma modeli opsiyonel) ve **`TUMFTM/laptime-simulation`** (QSS tur süresi — bizim L1'in birebir karşılığı). Pist CSV formatımızı bunlarla uyumlu tutmamızın sebebi budur (§7).

> Bu katman, ana plandaki **`[K-16]` strateji optimizasyon yöntemi** kararının somutlaşmış hâlidir. `[K-16]` tablosundaki dört seçenekten "optimal kontrol (doğrudan kolokasyon)" satırı, hazır ve MIT lisanslı bir temelle artık en pahalı değil **en ucuz** seçenek.

**Katman 2 — Takipçi (sanal sürücü)**

- Yanal: saf takip (pure pursuit) veya Stanley → olgunlaşınca doğrusal MPC
- Boyuna: hız profili takibi (ileri besleme + PI), gerçek VCU'nun pedal girdisine dönüştürülür
- Bu, "yarışacak arkadaş"ın ta kendisidir: hayalet tur, rakip, tekrarlanabilir referans
- **Yan fayda:** CI'da otomatik tur koşucusu → her commit'te **"sanal tur süresi" regresyon metriği** (§6.7'deki `sim:` işi böyle tanımlanır). Bir sınırlayıcı yanlışlıkla sertleşirse tur süresi kayar ve CI kırmızı yanar.

**Katman 3 — Pekiştirmeli öğrenme (Faz S3, araştırma kolu)**

```
Ortam : Gymnasium arayüzü, headless çekirdek (10³–10⁴× gerçek zaman gerekir)
Gözlem: [s, yanal_sapma, yön_hatası, v, SoC, T_bat, ileri eğrilik penceresi]
Eylem : [δ, tork]
Ödül  : ilerleme − enerji cezası − pist dışı cezası − güç aşımı cezası
Yöntem: PPO / SAC
```

**Uyarı:** RL çıktısı rapora "strateji" olarak konulacaksa açıklanabilir olmalı; teknik kontrolde "bu çizgiyi neden seçtiniz?" sorusu kesin gelir. Optimal kontrol bu soruya kısıtlar ve amaç fonksiyonuyla cevap verir; RL veremez. **Bu yüzden ana yol Katman 1'dir.** RL'in yeri: optimal kontrolün varsaymadığı şeyleri keşfetmek (kasis stratejisi, rejen zamanlaması, sürücü hatasına dayanıklılık) ve takımın öğrenme/tanıtım kolu.

**`[K-S7]` Ajan yöntemi — Hafta 16.** Öneri: **Katman 1 + 2 ana yol, Katman 3 opsiyonel.** Bu karar `[K-16]`'yı kapsar ve onun yerine geçer.

---

# 11. Doğrulama — Simülatör Ne Zaman "Doğru"dur?

> Bu bölüm, mühendislik aracı ile video oyunu arasındaki farktır. Doğrulanmamış bir simülatörün çıktısı **rapora girmez.**

Ana planın §7.5'teki dijital ikiz döngüsü burada sayısallaşır. İlk saha sürüşünden sonra her test günü sonunda `sim/validation/saha_vs_model.py` koşar ve şu tabloyu üretir:

| Metrik | Kabul eşiği | Kaynak | Neden bu eşik |
|---|---|---|---|
| Tur süresi | sapma ≤ **%5** | Merkez CSV + tur sayacı | Strateji bu hassasiyette anlamlı |
| Tur enerjisi (Wh) | ≤ **%8** | Wh entegratörü (telemetri) | Batarya boyutlandırmasında %30 marj var |
| Hız profili RMSE | ≤ **1,5 km/h** | s-hizalı karşılaştırma | K37 50 km/h sınırı ve %2 kalibrasyon kuralı |
| Tepe elektriksel güç | ≤ **%5** | Telemetri `P_elek` | **5 kW savunması buna dayanıyor** `[R-A7]` |
| Batarya sıcaklık artışı | ≤ **3 °C** | BYS `T_hucre_max` | 55 °C derate eşiğine marj |
| Yanal ivme / yaw hızı (L2+) | ≤ **%10** | **IMU gerekir** → `[K-S6]` | Direksiyon davranışının anlamlı olması için |

**Kalibrasyon parametreleri** (döngüde güncellenenler): `C_rr`, `C_d·A`, motor verim haritası ölçek faktörü, `R_iç(SoC,T)`, aktarma verimi, lastik `C_α` ve `μ`.

**İki disiplin kuralı:**

1. **"Kalibre edilmemiş" etiketi.** Doğrulama tablosu geçmeden üretilen her sayı, raporda ve sunumda bu etiketle geçer. Faz S0 çıktısı olan boyutlandırma raporu kaçınılmaz olarak kalibre edilmemiştir — **bu yüzden %30 marj vardır** (§7.1). Etiketi kaldırmak saha verisi gerektirir.
2. **Altın tur (golden lap) regresyonu.** CI'da sabit girdilerle sabit bir tur koşulur; tur süresi ve enerji **ε'dan fazla kayarsa** derleme kırılır. Model parametrelerinin fark edilmeden değişmesini yakalayan tek mekanizma budur (§6.7 `sim:` işi).

**`[K-S6]` Araca IMU eklenecek mi? — Hafta 6.** 6/9 eksen IMU (BMI088, ICM-42688 sınıfı) telemetri düğümüne eklenir. Maliyet ve güç bütçesi ihmal edilebilir; getirisi: yanal dinamik modelinin doğrulanabilmesi, hız/tur kestiriminin iyileşmesi, kasis profilinin ölçülmesi. Kural açısından sıradan bir sensördür, bir sorun yaratmaz. **Öneri: eklensin** — L2'den sonrası onsuz doğrulanamaz.

---

# 12. Depo Yapısı

Ana plandaki §6.5 ağacının `sim/` dalının açılımı:

```
sim/
├── plant/                       # ★ fizik çekirdeği — saatten bağımsız
│   ├── core.py                  #   plant_step(dt) — L0/L1/L2
│   ├── powertrain.py            #   motor verim haritası, sürücü, rejen
│   ├── battery.py               #   OCV-R, kulon sayımı, termal RC
│   ├── tire.py                  #   L2 lastik
│   ├── vcu_bridge.py            #   firmware uygulama katmanı (.so) → cffi
│   └── params/arac_v1.yaml      #   ★ mekanik/EE'den gelen TEK parametre kaynağı
├── track/
│   ├── gebze_2026.csv           # ★ TEK pist kaynağı (TUMFTM formatı uyumlu)
│   ├── build_track.py           #   → .xodr / .obj / s-tablosu
│   └── out/
├── icd/sim_icd.{h,py}           # SIM-ICD — common/protocol/ altyapısını kullanır
├── cockpit/
│   ├── wheel_input.py           # HID direksiyon + pedal okuma
│   └── bridge_hil.py            # UDP ↔ köprü MCU (CAN + tekerlek darbesi)
├── world/
│   ├── w0_topdown/              # pyqtgraph kuşbakışı (yer istasyonu sekmesi)
│   └── w1_godot/                # (veya w2_carla/)
├── agent/
│   ├── optimize_line.py         # Katman 1 — CasADi/IPOPT veya TUMFTM sarmalayıcı
│   ├── follower.py              # Katman 2 — pure pursuit + hız PI
│   └── rl/                      # Katman 3 — Gymnasium ortamı (Faz S3)
├── scenarios/*.yaml             # ★ SIL/HIL/DIL/VIL ile ORTAK senaryo dosyaları
└── validation/saha_vs_model.py  # §11 tablosunu üretir
```

---

# 13. Faz Planı

Ana plandaki faz numaralandırmasıyla paralel yürür; `S` ön eki çakışmayı önler.

```
FAZ S0 — ÇEKİRDEK (Hafta 1–4)            ► DONANIM GEREKMEZ · Faz 0 ile aynı anda
├─ sim/plant/ L0 + L1 · arac_v1.yaml parametre şablonu
├─ Pist boru hattı: uydudan kaba merkez çizgi (yer tutucu) + build_track.py
├─ SIM-ICD v0.1 (C + Python ortak)
├─ W0 kuşbakışı (yer istasyonu sekmesi)
├─ ★ PlantState → telemetri paketi köprüsü (yer istasyonu simülatörden beslenir)
└─ ÇIKTI: Boyutlandırma raporu (= Faz 0 çıktısı) + tur süresi/enerji Pareto

FAZ S1 — SÜRÜLEBİLİR (Hafta 4–10)        ► Oyun direksiyonu + PC
├─ L2 (bisiklet modeli + basit lastik)
├─ W1 3D birinci şahıs  [K-S3 kapanır]
├─ DIL modu: insan sürüyor, tur atıyor, süre tutuluyor
├─ Ajan Katman 1: offline optimum çizgi + hız profili
├─ Ajan Katman 2: takipçi → hayalet tur
└─ ÇIKTI: Sürücü adayı seçimi başlayabilir · HMI hedef-hız göstergesi prototipi

FAZ S2 — DÖNGÜ KAPANIR (Hafta 10–18)     ► §8.1 HIL tezgâhıyla BİRLEŞİR
├─ Direksiyon enkoderi + gerçek kokpit · fren analog sensörü  [K-S5]
├─ Köprü MCU: tekerlek darbesi üretimi + fizik destekli sahte BYS/sürücü/IMD/YŞB
├─ VIL modu çalışıyor → §9 risk tablosundaki 7 test koşuluyor
├─ Senaryo koşucu simülatör üzerinden (gecelik CI)
├─ CI'da "sanal tur süresi" + altın tur regresyonu
└─ ÇIKTI: Teknik kontrol provaları · Alt Sistem Kontrol Videosu malzemesi

FAZ S3 — İNCELTME (Hafta 18+)            ► OPSİYONEL KOLLAR, kritik yolda değil
├─ L3 + saha verisiyle kalibrasyon → §11 doğrulama tablosu yeşile döner
├─ W2/W3: gerçek doku, fotogrametri/3DGS
├─ Ajan Katman 3: RL
└─ Araç-döngüde (gerçek araç makaralı tezgâhta)
```

**Kritik yol üzerindeki tek kalem Faz S0'dır** ve o da zaten ana planın Faz 0 çıktısıdır. S1–S3 paralel kollardır.

---

# 14. Karar Kapıları

| Kod | Karar | Ne zaman | Kim | Öneri |
|:---|:---|:---|:---|:---|
| `[K-S1]` | Fiziği kim sahiplenir (biz / motor / eş-sim) | **Hafta 2** | Yazılım | **Biz otorite** (Seçenek A) |
| `[K-S2]` | Çekirdek dili ve yapısı | Hafta 3 | Yazılım | **Plant Python/NumPy + VCU uygulama katmanı C (cffi)** |
| `[K-S3]` | Dünya katmanı (CARLA / Godot / Unity / BeamNG) | Hafta 8 | Yazılım | GPU envanteri + Robotaxi hedefi belirleyecek; **W0 her koşulda** |
| `[K-S4]` | Direksiyon girdisi (oyun seti / gerçek kolon+enkoder / ikisi) | Hafta 8 | Yazılım + Mekanik | **İkisi, sırayla** — S1'de oyun seti, S2'de gerçek kolon |
| `[K-S5]` | Fren analog sensörü araç donanımına girecek mi | Hafta 10 | EE + Mekanik + Yazılım | Girsin (rejen stratejisi ve fren dağılımı için değerli) |
| `[K-S6]` | Araca IMU eklenecek mi | Hafta 6 | EE + Yazılım | **Eklensin** — L2 doğrulaması onsuz olmaz |
| `[K-S7]` | Ajan yöntemi (optimal kontrol / RL / ikisi) | Hafta 16 | Yazılım | **Optimal kontrol ana yol**; `[K-16]`'nın yerine geçer |
| `[K-S8]` | MATLAB/Simulink kampüs lisansı kullanılacak mı | Hafta 2 | Yazılım + Danışman | Önce `[A-S1]` teyidi; lisans varsa **ikinci fikir olarak** değerli, ana yol yine Python |

---

# 15. Açık Sorular

| Kod | Soru | Nasıl çözülür | Aciliyet |
|---|---|---|---|
| `[A-S1]` | Üniversitenin MATLAB kampüs lisansı Vehicle Dynamics Blockset / Simscape içeriyor mu? | Danışman hoca / BİDB | Hafta 1 |
| `[A-S2]` | **Gebze pisti GPS koordinatları** — B1 4.1.1-e ile talep edilebiliyor; ne kadar detay veriyorlar (merkez çizgi mi, sınırlar mı, eğim mi)? | **T3KYS / resmî talep — bu hafta yazılmalı** | **Hafta 1** |
| `[A-S3]` | Piste fiziksel erişim (fotogrametri / RTK ölçüm) mümkün mü, ne zaman? | Organizasyona soru | Hafta 4 |
| `[A-S4]` | 2027 pisti 2026 ile aynı mı olacak? | Yeni şartname + Google Groups | Şartname çıkınca |
| `[A-S5]` | BeamNG.tech akademik lisansı danışman hoca üzerinden alınabilir mi? | `register.beamng.tech`, akademik e-posta | Hafta 4 |
| `[A-S6]` | **Takımın GPU envanteri nedir?** | İç envanter — `[K-S3]`'ü bu belirleyecek | Hafta 2 |
| `[A-S7]` | Motor verim haritası tedarikçiden alınabilecek mi, yoksa ölçülecek mi? | Motor seçimiyle (`[K-14]`) | Hafta 6 |

---

# 16. Riskler

| Kod | Risk | Mimarideki karşılığı |
|:---|:---|:---|
| **S1** | **Simülatör kendi başına bir projeye dönüşüp asıl işi yer** (en büyük risk) | Kademeli sadakat (L0→L3, W0→W3); her fazın tek başına çıktısı var; **yalnızca Faz S0 kritik yolda**; sim sorumlusu 1 kişi, gerisi gönüllü katkı |
| **S2** | Oyun motoruna bağımlılık (lisans, sürüm, platform, GPU) | Fizik çekirdeği motorun dışında; dünya katmanı SIM-ICD arkasında; **W0 her zaman çalışır durumda** |
| **S3** | Kalibre edilmemiş model yanlış boyutlandırmaya yol açar → yanlış motor/batarya siparişi | §11 doğrulama tablosu; "kalibre edilmemiş" etiketi; §7.1'deki **%30 marj**; ilk saha gününde zorunlu karşılaştırma |
| **S4** | 2027 pisti değişir, pist çalışması çöpe gider | Pist tek CSV'den üretilir; `make track`; elle modelleme yasak |
| **S5** | Sürücü simülatörde öğrendiğini gerçek araca taşıyamaz (negatif transfer) | Sim çıktısı "his" değil **"hız profili"**; hissiyat eğitimi ayrı ve disposable araçta; ilk saha gününde sim-saha sektör karşılaştırması |
| **S6** | **Yarış donanımı tezgâhta yıpranır** (pedal, konnektör, enkoder, kablo) | Tezgâhta **ikinci takım** pedal/anahtar; yarış harness'ine sim tezgâhında dokunulmaz; seri no ve tak-çıkar sayısı takibi |
| **S7** | Ekip GPU/PC yetersizliği nedeniyle W1'e bile çıkamaz | W0 zaten `pyqtgraph`; Godot düşük GPU çıkış yolu; **E1–E3 eksenleri görselden bağımsız** |
| **S8** | RL kolu kaynak yer, çıktısı rapora giremez | Katman 3 açıkça **opsiyonel araştırma kolu**; ana yol Katman 1; RL sonucu rapora ancak optimal kontrolle doğrulanırsa girer |

---

# 17. Ana Plana Yansıyacak Değişiklikler

Bu doküman kabul edilirse `yazilim_mimari_plani.md`'de şu güncellemeler yapılır:

| Ana plan bölümü | Değişiklik |
|---|---|
| §7.1 Boyuna dinamik | Değişmiyor; **L0** olarak adlandırılıyor ve `sim/plant/` altına taşınıyor |
| §7.2 Pist modeli | **Pist üretim hattı** (§7, bu doküman) ile değiştiriliyor — tek CSV kaynağı kuralı ekleniyor |
| §7.3 Strateji optimizasyonu | **Ajan Katman 1** olarak somutlaşıyor; `[K-16]` → `[K-S7]` ile kapanıyor; TUMFTM temeli ekleniyor |
| §7.5 Dijital ikiz | §11 **doğrulama tablosu** ve altın tur regresyonu ile sayısallaşıyor |
| §8.1 HIL tezgâhı | Faz S2'de **VIL**'e büyüyor; "sahte BYS/motor sürücüsü" artık **fizik destekli**; tekerlek darbesi geri beslemesi ekleniyor |
| §5.7.2 HMI sayfaları | **Hedef hız / sektör farkı** sayfası ekleniyor (ajan Katman 1 çıktısı) |
| §6.5 Depo yapısı | `sim/` dalı §12'deki ağaçla değiştiriliyor |
| §6.7 CI | `sim:` işi **"altın tur + sanal tur süresi regresyonu"** olarak tanımlanıyor |
| §9.2 Sinyal listesi | **#28** direksiyon açı sensörü (enkoder, kolon) · **#29** fren basınç/yol sensörü `[K-S5]` · **#30** IMU `[K-S6]` |
| §13.3 Karar kapıları | `[K-S1..S8]` ekleniyor; `[K-16]` kaldırılıp `[K-S7]`'ye yönlendiriliyor |
| §14.1 Roller | "Simülasyon/strateji" rolünün kapsamı bu dokümanla genişliyor (1 kişi + gönüllü) |

---

# 18. Bu Hafta Başlanabilecekler

Hepsi donanım beklemeden, ana plandaki §15.3 listesine ek olarak:

- [ ] **`[A-S2]` TÜBİTAK'a pist GPS koordinat talebi yazılsın** (B1 4.1.1-e) — en uzun teslim süreli kalem
- [ ] `sim/plant/` iskeleti + `arac_v1.yaml` parametre şablonu (mekanikten gelecek alanlar varsayımlı doldurulur, kaynağı işaretlenir)
- [ ] `gebze_2026.csv` — uydu görüntüsünden kaba merkez çizgi (yer tutucu, 1–2 saat)
- [ ] L0 boyuna model + ilk boyutlandırma koşusu → **mekanik/EE ekibine ilk sayılar**
- [ ] SIM-ICD v0.1 taslağı (`common/protocol/` altyapısıyla)
- [ ] W0 kuşbakışı — yer istasyonu uygulamasında yeni sekme
- [ ] PlantState → telemetri paketi köprüsü (yer istasyonu simülatörden beslensin)
- [ ] `[A-S6]` Takım GPU/PC envanteri çıkarılsın
- [ ] `[A-S1]` Danışman hocaya MATLAB kampüs lisansı sorusu · `[A-S5]` BeamNG akademik lisans başvurusu

---

# 19. Kaynaklar

## 19.1 Simülatörler

- [CARLA Simulator](https://carla.org/) · [Dokümantasyon](https://carla.readthedocs.io/) · [ASAM OpenDRIVE desteği](https://carla.readthedocs.io/en/latest/adv_opendrive/) · [Yeni harita ekleme](https://carla.readthedocs.io/en/latest/tuto_M_custom_map_overview/) · [GitHub / sürümler](https://github.com/carla-simulator/carla/releases) — `ue4-dev` (UE 4.26) ve `ue5-dev` (UE 5.5) dalları paralel yürüyor
- [BeamNG.tech](https://beamng.tech/) · [Akademi için](https://beamng.tech/blog/beamng-tech-for-academia/) · [BeamNGpy (Python API)](https://github.com/BeamNG/BeamNGpy) · [Dokümantasyon](https://documentation.beamng.com/beamng_tech/)
- [Assetto Corsa Mods — topluluk ve araçlar](https://assettocorsamods.net/forums/apps.8/) · [Fotogrametriden pist modlama](https://www.youtube.com/watch?v=f4zxp2IdXQo) · [Fotogrametri deneyi (Steam tartışması)](https://steamcommunity.com/app/244210/discussions/0/3087760096585538034/) · [Gerçek pist verisi toplama](https://assettocorsamods.net/threads/gathering-real-track-data.1119/)
- [AssettoGPS — ikinci ekran GPS/telemetri](https://github.com/SaharZo321/AssettoGPS)

## 19.2 Sürücü-döngüde (Formula Student örnekleri)

- [Coventry Phoenix Racing PR87E — DIL simülasyonu ile aktif dinamik sistemlerin performans/enerji dengesi](https://wrap.warwick.ac.uk/id/eprint/186380/7/WRAP-development-driver-in-the-loop-simulation-evaluate-performance-energy-trade-off-active-dynamics-systems-electric-race-car-2024.pdf) — VCU'nun döngüde olduğu mimari
- [DynamiΣ PRC — Simulink + Unreal Engine ile FS sürücü-döngüde simülatörü (MathWorks)](https://www.mathworks.com/videos/formula-student-driver-in-the-loop-simulator-using-simulink-and-unreal-engine-1736319381271.html)
- [MathWorks — Gerçek zamanlı DIL simülatörü kurma](https://www.mathworks.com/videos/building-real-time-driver-in-the-loop-simulators-1542313377351.html) · [Virtual Vehicle Composer ile masaüstü sürüş simülatörü](https://www.mathworks.com/help/vdynblks/ug/configure-a-driving-simulator-with-virtual-vehicle-composer.html)

## 19.3 Tur süresi ve yörünge optimizasyonu

- [TUMFTM/global_racetrajectory_optimization](https://github.com/TUMFTM/global_racetrajectory_optimization) (MIT) — minimum eğrilik + minimum tur süresi; CasADi + IPOPT, s-koordinatında Gauss-Legendre kolokasyon, çift izli model + doğrusal olmayan lastik
- [TUMFTM/laptime-simulation](https://github.com/TUMFTM/laptime-simulation) — Python QSS tur süresi simülasyonu; araç parametrelerinin tur süresi ve enerjiye etkisi (**L1'in birebir karşılığı**)
- [TUMFTM/racetrack-database](https://github.com/TUMFTM/racetrack-database) — merkez çizgi + genişlik + yarış çizgisi; **pist CSV formatımızın referansı**
- [Real-Time Optimal Trajectory Planning for Autonomous Racing (arXiv 2102.02315)](https://arxiv.org/pdf/2102.02315)
- [TUM Autonomous Motorsport — Indy Autonomous Challenge yazılımı (arXiv 2205.15979)](https://arxiv.org/pdf/2205.15979)

## 19.4 Fotogerçekçi dünya (Faz S3)

- [GaussianRPG — 3DGS ile açık kaynak kapalı çevrim sürüş simülatörü demosu](https://github.com/GimpelZhang/GaussianRPG)
- [HUGSIM — gerçek zamanlı, fotogerçekçi, kapalı çevrim sürüş simülatörü (arXiv 2412.01718)](https://arxiv.org/pdf/2412.01718)
- [DecoupleGS — büyük ölçekli uçtan uca otonom sürüş değerlendirmesi için etkileşimli 3DGS (arXiv 2608.01761)](https://arxiv.org/abs/2608.01761)

---

## Doküman Bilgisi

| | |
|---|---|
| **Sürüm** | v0.1 — taslak |
| **Tarih** | 26.09.2026 |
| **Kapsam** | `yazilim_mimari_plani.md` §7 ve §8.1'in genişletilmesi |
| **Durum** | Canlı doküman — `[K-S1..S8]` kapandıkça güncellenir |
| **Sonraki gözden geçirme** | Toplantı sonrası (`[K-S1]`, `[K-S3]`, `[K-S6]` kararlarıyla) |
