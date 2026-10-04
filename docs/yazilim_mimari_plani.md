---
title: "Yazılım ve Gömülü Sistem Mimari Planı"
subtitle: "TEKNOFEST Uluslararası Elektrikli Araç Yarışları — Elektromobil Kategorisi · Şartname Öncesi Mimari Çerçeve"
date: "24.09.2026"
lang: tr
---

# 0. Bu Doküman Nedir, Ne Değildir

**Nedir:** Takımın yazılım + gömülü sistem tarafının, elektrik-elektronik tarafına dokunduğu her noktayı da kapsayan, karar öncesi bir **mimari çerçeve**dir. Amacı, ilk toplantıda "neyi neden seçiyoruz" tartışmasını ortak bir zeminde yapabilmektir.

**Ne değildir:** Nihai master plan değildir. Kart, MCU, radyo, motor sürücüsü seçimleri burada *kapatılmaz*; her biri için **karar kriteri**, **aday kümesi** ve **karar kapısı** tanımlanır. Mekanik tasarım ilerledikçe ve yeni şartname yayımlandıkça bu doküman güncellenecek canlı bir belgedir.

**Kullanılan işaretler:**

| İşaret | Anlamı |
|---|---|
| `[K-n]` | **Karar kapısı** — toplantıda veya belirtilen tarihte karara bağlanacak |
| `[V-n]` | **Varsayım** — doğrulanana kadar geçici kabul |
| `[A-n]` | **Açık soru** — şartname/organizasyon teyidi gerekiyor |
| `[R-xx]` | Risk analizi dokümanındaki risk kodu (A1…D3) |

**Dayanak dokümanlar:**

| No | Dosya | Kitapçık | Sürüm |
|---|---|---|---|
| 1 | `Bölüm_1_TR_17.07_liRb5.pdf` | İdari ve Mali Kurallar | Y22.V1.4 |
| 2 | `Bölüm_2_TR_17.07_rFNZB.pdf` | Teknik Kurallar | Y22.V1.2 |
| 3 | `Bölüm_3_TR_FRYi5.pdf` | Teknik Tasarım Kuralları | Y22.V1.1 |
| 4 | `Bölüm_4_TR_Jmdi2.pdf` | Görsel Tasarım Ödül Kılavuzu | Y22.V1.0 |
| 5 | `Bölüm_5_TR__17.07_JIc6H.pdf` | Teknik Kontrol ve Final Etkinlik | Y22.V1.0 |
| 6 | `Bölüm_6_TR_HE1ZJ.pdf` | Rapor Yazım Kuralları | Y22.V1.1 |
| 7 | `Bölüm_7_TR_17.07_D1aS1.pdf` | Yarış Haftası Programı | Y22.V1.0 |
| + | `yazilim_risk_analizi.pdf` | Yazılım Risk Analizi (34 madde) | 14.09.2026 |

> **`[V-1]` Çevrim varsayımı:** Elimizdeki kitapçıklar 2026 çevrimine aittir ve 2026 finali (31 Ağustos – 6 Eylül 2026, TÜBİTAK Gebze) tamamlanmıştır. Bu plan **2027 çevrimi** için kuruluyor; 2026 metinleri "en iyi bilinen taban" olarak kullanılıyor. Yeni şartname çıktığında Bölüm 12'deki fark analizi prosedürü işletilecektir. Mimarinin esnek tutulmasının ana sebebi budur.

---

# 1. Yönetici Özeti — 10 Maddede Mimari Duruş

1. **Araçta Linux/SBC yok.** Şartname araç içinde tek kart bilgisayar, dizüstü, telefon, switch, modem yasağı koyuyor (Bölüm 3, md. 9.2-i). Tüm araç-içi yazılım **mikrodenetleyici** üzerinde koşar. Bu, mimarinin en sert kısıtıdır ve her tasarım kararını yukarıdan bağlar. `[R-A13]`
2. **Telemetri tek yönlüdür ve "alıcı yüzey" minimumdur.** Araç yalnızca yayın yapar; merkezden geri yalnızca bağlantı teyit (ACK) mesajı gelebilir. Araç tarafında **komut ayrıştırıcı kod bulunmayacak**; ACK yalnızca bir `link_state` değişkenini günceller, tork/kontaktör/parametreye dokunamaz. OTA tamamen kapalıdır. `[R-A14]`
3. **Geliştirmeye telemetriden başlanır.** 34 riskin 20'si eleme/diskalifiye; bunların 8'i tek başına telemetride toplanıyor. Telemetri aynı zamanda donanım tedarikinden **en az bağımlı** modüldür — motor, batarya, şasi yokken bile bitirilebilir. `[R-A1..A4, A13, A14, B1, C2]`
4. **Güvenlik iki katmanlıdır: donanım zinciri + yazılım durum makinesi.** Aşırı sıcaklık kesmesi, acil durdurma ve şarj/sürüş kilitlemesi yazılıma *tek başına* emanet edilmez; her birinin donanımsal yedeği vardır. Yazılım hatası burada sadece diskalifiye değil, yangın demektir. `[R-A8, A10, A11, A18]`
5. **5 kW sınırı üç katmanlı savunmayla korunur:** (a) yazılımsal güç sınırlayıcı 4,5 kW hedefi, (b) motor sürücüsünde donanımsal akım limiti, (c) `V × I_sigorta ≤ 5 kW` kuralına uygun sigorta seçimi. Tek katmana güvenilmez. `[R-A7]`
6. **Resmî kayıt izleme merkezindedir, araç kaydı yalnızca kesinti penceresidir.** Şartname araç tarafında *sadece* bağlantının koptuğu aralığın kaydedilmesine izin veriyor (md. 9.2-e, 9.4-b-vi). Bu çoğu takımın kaçırdığı bir detaydır ve mimariyi doğrudan belirler. `[R-A2, A3]`
7. **Çekirdek yazılım donanımsız geliştirilebilir olacak.** Uygulama katmanı PC'de derlenip birim testi koşacak şekilde donanımdan soyutlanır; ilk günden sahte CAN yayıncısı ve HIL tezgâhı kurulur. Entegrasyonun son haftaya sıkışması en sinsi proje riskidir. `[R-D3]`
8. **Simülasyon, donanım seçimini besler — tersi değil.** Boyuna dinamik modeli + pist profili ile motor gücü, redüksiyon oranı, batarya kapasitesi ve soğutma ihtiyacı sayısal olarak çıkarılır. Yazılım ekibi bu modeli **hafta 1'de** üretip mekanik/EE ekibine girdi verir.
9. **Sıralama süre bazlıdır: `X = En İyi Süre + Ceza Süresi − Ödül Süresi`** (Bölüm 5, md. 3.1-c) ve 3 tur 20 dakikada bitmelidir. Yani strateji yazılımı "en az enerji" değil, **"enerji yeterken en hızlı"** optimizasyonu yapar. Bu, klasik Efficiency Challenge refleksinden farklıdır.
10. **Her mimari kararın bir risk karşılığı vardır.** Bölüm 12'deki matris, 34 riskin her birini mimarideki somut bir yapıya bağlar. Mimari, risk analizinin uygulanmış hâlidir.

---

# 2. Kısıt Haritası — Şartnameden Gelen Değişmezler

Bu bölüm, "tasarım özgürlüğü" ile "kural" arasındaki sınırı çizer. Buradaki maddeler tartışmaya açık değildir; sadece *nasıl* karşılanacakları tartışılır.

## 2.1 Yazılımı Doğrudan Bağlayan Kurallar

| # | Kural | Dayanak | Mimari karşılığı |
|:--|:-------------------------------|:---------|:-------------------------|
| K1 | Araçta SBC/telefon/switch/modem yasak; RF **veya** GSM **modülü** serbest | B3 9.2-a, 9.2-i | Tüm düğümler MCU. GSM *modülü* açıkça izinli — "modem yasağı" ile karıştırılmamalı |
| K2 | Haberleşme tek yönlü; yalnızca teyit mesajı geri dönebilir | B3 9.2-a | Salt-okunur alıcı durum makinesi, komut ayrıştırıcı yok |
| K3 | Kesinti ≤ 60 s; aşarsa "stabil çalışmıyor" → diskalifiye | B3 9.2-d | Çift yol (dual-link) + otomatik yeniden bağlanma + merkezde 60 s geri sayım |
| K4 | Araç tarafı kayıt **yalnızca** kesinti aralığını içerir, en fazla 60 s | B3 9.2-e, 9.4-b-vi | Kesinti-tetiklemeli oturum kaydı; sürekli SD kaydı ayrı dosyada tutulur |
| K5 | Merkez kaydı CSV; `;` ayraçlı, birimli başlık satırı, satır=örnek | B3 9.2-f | Tek bir "yazıcı fonksiyon"; başka hiçbir yerden dosyaya yazılmaz |
| K6 | Alan sırası: `zaman_ms;hiz_kmh;T_bat_C;V_bat_C;kalan_enerji_Wh` | B3 9.2-f | Şema sabiti + otomatik biçim doğrulayıcı |
| K7 | Zaman = araç açılışından itibaren **ms**; kayıtlar arası ≤ 5 s | B3 9.2-h | Tek zaman referansı; RTC/GPS saati **kullanılmaz** |
| K8 | Her açılışta **eşsiz isimli** yeni dosya; üzerine yazma yok | B3 9.2-h | Oturum kimliği (session ID) araçta üretilir, pakete gömülür |
| K9 | Zorunlu telemetri alanları: hız, en yüksek batarya sıcaklığı, paket gerilimi | B3 9.2-c | Paket şemasında zorunlu alanlar |
| K10 | Menzil hedefi ≥ 1000 m önerilir; pistte bina ve ormanlık var | B3 9.2-k | Link bütçesi hesabı + saha ölçümü zorunlu |
| K11 | Anlık elektriksel güç hiçbir koşulda > 5 kW olamaz | B3 3-a, B1 4.1.3-h | Üç katmanlı güç sınırlama |
| K12 | Batarya %100'de açık devre gerilimi ≤ 150 V | B2 9.2-k | BYS üst sınır alarmı + şarj kesme eşiği + hücre sayısı hesabı |
| K13 | Sigorta: `Gerilim × Sigorta Akımı ≤ 5 kW` | B2 9.2-m | EE tarafı; yazılım tarafında akım limiti bu değerin altına ayarlanır |
| K14 | Paket başına ≥ 2 yerleşik + 1 harici test sıcaklık sensörü | B3 5-e | Sensör sayısı ve teşhisi yazılımda parametrik |
| K15 | 55 °C sesli+ışıklı uyarı, 70 °C otomatik kesme (±15 °C bant) | B3 6-e-ii,iii | Yazılım eşiği + donanımsal termik yedek |
| K16 | Sesli uyarı 2 m'den ≥ 80 dB | B3 6-e-ii, 10-g | EE: buzzer/korna sürücü devresi; ölçümle doğrulanır |
| K17 | Hücre gerilim ölçümü **gerilim bölücü ile yapılamaz**; BYS entegresi veya fark yükselteci | B3 6-e-i | AFE seçimi zorunlu (bkz. 5.2) |
| K18 | Pasif **veya** aktif dengeleme zorunlu | B3 6-d | Pasif dengeleme + kontrolde gösterilebilir test modu |
| K19 | Ekranda: paket gerilimi, min/max hücre gerilimi, en sıcak hücre sıcaklığı, SoC | B3 6-c, 8.2-a-iv | HMI zorunlu ekran seti |
| K20 | Şarjda S1 kapalı/S2 açık; sürüşte S1 açık/S2 kapalı; hatada **ikisi de açık** | B3 8.2-a-iii,vi,vii | Merkezî durum makinesi + donanımsal karşılıklı kilit |
| K21 | Şarj başlat/bitir/akım miktarı **BYS** belirler; haberleşme koparsa YŞB şarjı sonlandırır | B3 8-xi | ≤ 1 s kalp atışı zaman aşımı |
| K22 | Şarj bağlıyken araç hareket edemez | B2 4-p | Çift kanallı fiş algılama + tork bloğu |
| K23 | İzolasyon alt limiti = (En yüksek batarya gerilimi) × 100 Ω/V; 100 kΩ önerilir | B3 10-f | Eşik parametresi; 150 V için 15 kΩ, öneri 100 kΩ |
| K24 | 50 kΩ / 200 kΩ / 1 MΩ test dirençleri **%20 hata** ile gösterilmeli | B3 10-k | Kalibrasyon tablosu + üç noktalı doğrulama |
| K25 | İzolasyon cihazı sistemi 1 MΩ altına **düşürmemeli** | B3 10-j | Ölçüm devresi empedans tasarımı |
| K26 | Yarışta izolasyon kaybında **enerji kesilmez**; uyarı + değer gösterimi yeter | B3 10-i | İzolasyon hatası F1/F2 sınıfı — asla F4 değil |
| K27 | Acil durdurma **tüm** enerji tüketen birimlerin (BYS, AKS dâhil) enerjisini keser | B2 4-e-viii | Temiz kapanma imkânı yok → satır bazlı flush + hold-up kondansatör |
| K28 | Güç kes-aç sonrası sistem sağlıklı ayağa kalkmalı | B3 9.4-a-vi | 50+ tekrarlı soğuk açılış kabul testi; kalibrasyon flash'ta |
| K29 | Teknik kontrol sırasında sisteme **müdahale edilemez** (bilgisayar bağlama dâhil) | B3 9.4-a-vii | Tüm mod geçişleri fiziksel anahtar/ekran menüsünden; code freeze |
| K30 | Gaz pedalı potansiyometre tipi el kontrollü **olamaz**; bırakınca sıfıra dönmeli | B2 7-a | Çift kanallı ayak pedalı + başlangıç konumu kilidi |
| K31 | Fren lambası **mekanik NK anahtarla** sürülür; pedal üstü buton uygun değil | B2 8.3-f,g, 9.19-b | Yazılım bu devreye **karışmaz** |
| K32 | Hız sabitleme: frene basınca devre dışı; yalnızca > 30 km/h etkin | B2 7-b | Öneri: yapılmasın (bkz. `[K-9]`) |
| K33 | Araç kendi tahrik gücüyle geri gidebilmeli | B2 9.20-a | Hız sınırlı geri vites + fren+durma kilidi |
| K34 | Hız göstergesi sürücünün görüş alanında + telemetri bilgisayarında | B2 9.18 | Aynı kaynaktan beslenen tek hız sinyali |
| K35 | Araç içi kamera ≥1080p, sesli, **harici güç yasak**, tarih-saat doğru | B2 9.21 | Yazılım kapsamı dışı ama kontrol listesine girer |
| K36 | 3 tur / 20 dakika; tur takibi **tamamen takımın sorumluluğu** | B1 4.1.3-a, B5 6-a | Ekranda tur sayacı + geri sayım; merkezde bağımsız ikinci sayaç |
| K37 | Antrenmanda pist hız limiti 50 km/h | B1 4.1.3-c | 45 km/h'te görsel+sesli uyarı; ≤%2 hız kalibrasyon hatası |
| K38 | Raporda beyan edilen fonksiyon kontrolde gösterilemezse diskalifiye | B3 9.4-a-iii | İzlenebilirlik matrisi: her beyan ↔ test kaydı |
| K39 | Raporda AI/GPT kullanımı yasak; şekillerin en fazla %5'i dış kaynak | B6 2.1 | Tüm blok şemalar takım tarafından çizilir |
| K40 | Elektromobil'de batarya **tek** enerji kaynağı; ikinci kaynak yasak. Tahrik hattında ≤1000 J pasif depolama | B2 7-c,d | Süperkapasitör destekli tahrik **yasak**; hold-up kondansatörü yalnızca LV kayıt devresinde |

## 2.2 Puanlama Baskısı (Rapor)

Teknik Tasarım Raporu 3000 puan üzerinden; yazılımın doğrudan/dolaylı sahiplendiği başlıklar:

| Başlık | Puan | Yazılım payı |
|---|---|---|
| Motor Sürücüsü | 400 | Kontrol yöntemi, koruma fonksiyonları, CAN arayüzü |
| Araç Kontrol Sistemi (AKS) | 300 | **Tamamı** |
| Batarya Yönetim Sistemi (BYS) | 200 | SoC algoritması, dengeleme, korumalar, haberleşme |
| Yerleşik Şarj Birimi (YŞB) | 200 | Şarj algoritması, BYS haberleşmesi |
| İzolasyon İzleme Cihazı | 150 | Ölçüm algoritması, kalibrasyon, AKS arayüzü |
| Araç Elektrik Şeması | 50 | Sinyal/haberleşme hatları |
| Rapor Düzeni | 200 | Blok şemalar, diyagramlar |
| **Yazılımın dokunduğu toplam** | **~1500 / 3000** | |

> Telemetri ayrı bir puan başlığı **değil** ama yokluğu/uygunsuzluğu doğrudan diskalifiye. Yani telemetri "puan getiren" değil, **"puanın önkoşulu olan"** kalemdir.

---

# 3. Referans Mimariler — Ne Öğrendik

## 3.1 TEKNOFEST Elektromobil Tarafından

Yayımlanmış takım dokümantasyonu sınırlı; ancak tekrarlayan desenler net:

- **CAN omurgası + CANopen benzeri yığın** en yaygın araç-içi haberleşme çözümü. Düğümler periyodik yayın (broadcast) yapıyor, merkezî sorgu yerine "publish" modeli tercih ediliyor.
- **Sub-GHz bare-metal telemetri**: 868,5 MHz civarında GFSK/LoRa ile periyodik yayın, araç tarafında MCU, merkezde USB radyo + PC uygulaması. Pistin ormanlık/binalı yapısı nedeniyle 2,4 GHz çözümler zayıf kalıyor.
- **STM32 hâkimiyeti**: F4/F7 serisi VCU ve telemetri tarafında, ayrı bir MCU BYS tarafında. Çok düğümlü mimari, tek dev MCU'lu mimariden daha yaygın.
- 2026 finalinde 315 başvurudan 56 takım finale kalmış; pist **1370 m**. Yani 3 tur ≈ **4,1 km**. Bu sayı enerji bütçesinin çıpasıdır.

**Çıkarım:** Tekerleği yeniden icat etmeye gerek yok; fark **güvenilirlikte** ve **teknik kontrolü ilk seferde geçmekte** yaratılıyor (ilk teknik kontrolde etiket alma = **3 sn ödül**, Bölüm 2 EK 2).

## 3.2 Formula Student Electric (FSE/FSG) Tarafından

FS kuralları bizim şartnamenin birçok maddesinin kaynağı gibi davranıyor. Doğrudan ödünç alınabilecek olgun desenler:

- **APPS plausibility (çift kanallı gaz pedalı)**: iki bağımsız kanal, aralarındaki fark >%10 olursa **100 ms içinde tork sıfırlanır**. Bizde `[R-C3]`'ün birebir karşılığı.
- **BPPC (fren-gaz çakışması)**: fren basılıyken belirli bir gaz açıklığı → tork kesilir, ancak gaz <%5'e dönene kadar geri gelmez.
- **Ready-to-Drive Sound (RTDS)**: sürüşe hazır moda geçerken 1–3 s sesli uyarı. Şartnamede zorunlu değil ama teknik kontrolde "sistem durumu anlaşılır" izlenimi yaratır ve güvenliği artırır.
- **Shutdown circuit (güvenlik döngüsü)**: seri bağlı NK kontaklar zinciri; zincir kopunca kontaktör bobini enerjisiz kalır. Fail-safe tasarımın omurgası.
- **IMD**: FS'de Bender IR155/iso165C zorunlu ve **shutdown döngüsüne seri** bağlanır. **Bizde bu farklıdır:** şartname yarış sırasında izolasyon kaybında enerji kesilmesini istemiyor (K26). IMD'yi FS refleksiyle shutdown döngüsüne koymak burada **yarışı kaybettirir**. Bu, en kritik "kopyalama hatası" adayıdır.
- Açık kaynak referanslar: `Black-Forest-Formula-Team/VCU-STM32F767ZI` (FreeRTOS tabanlı VCU, inverter/sensör/BMS haberleşmesi), `FSLART/VCU_STM32_Firmware_V1` (bare-metal, HV durum yönetimi, throttle-by-wire, güvenlik izleme), `openinverter/stm32-vcu` (olgun EV dönüşüm VCU'su).

## 3.3 Shell Eco-marathon Urban Concept Tarafından

Enerji/strateji yazılımının olgun örneği burada:

- **Simülatör + geçmiş telemetri → tura özel gaz haritası (throttle map)**. Kazanan takımlar, her tur için önceden hesaplanmış hız profilini sürücüye gösteriyor; canlı telemetri taktiği düzeltiyor.
- Simülasyon **Simulink/MATLAB** ortamında: araç modeli + pist + atmosferik koşullar birlikte.
- **Urban Concept**'te her turda durup tekrar hızlanma zorunluluğu var — bizim pistte kasis ve 9 viraj benzer bir "hızlan-yavaşla" enerji profili yaratıyor. Rejeneratif frenleme stratejisi bu yüzden kritik.
- **Ders:** Veri toplamayan takım strateji yapamaz. Telemetri sadece kural gereği değil, **rekabet avantajı** olarak kurulmalı.

## 3.4 Açık Kaynak BYS Dünyasından

- **ENNOID-BMS**: STM32 master + isoSPI ile modüler slave kartlar, 400 V'a kadar. Mimari deseni (master/slave ayrımı) bizim için de doğru.
- **LTC6811 / ADBMS6815**: 12 hücreye kadar izleme, <1,2 mV toplam ölçüm hatası, isoSPI ile RF-bağışık haberleşme, dâhili pasif dengeleme ve teşhis. ADBMS6815, LTC6811'in ISO 26262 odaklı halefi.
- **BQ76952** (TI, 16 hücre): tek çip, daha ucuz, ama topluluk deneyimi daha karışık; tedarik kısıtı bildirilmiş.
- **isoSPI**: burulmuş çift üzerinden galvanik izolasyon, gürültülü ortamda dayanıklı. LTC6820 SPI↔isoSPI köprüsü.

**Çıkarım:** Hücre ölçümü için **ayrılmış AFE** kullanmak sadece iyi mühendislik değil, **şartname zorunluluğu** (K17).

## 3.5 Ortak Ders

| Gözlem | Bizim mimariye yansıması |
|---|---|
| Başarılı takımlar donanım beklerken yazılım yazıyor | HIL tezgâhı + PC'de koşan çekirdek, hafta 1 |
| Kaybettiren şey genelde entegrasyon, algoritma değil | Arayüz sözleşmeleri (DBC/ICD) erken donuyor |
| Teknik kontrolde "gösterebilmek" ≈ "yapmış olmak" | Ekranda teşhis/demo modu, laptopsuz |
| Veri olmadan strateji olmaz | Kayıt + replay aracı ilk sürümde |
| Kural kopyalarken bağlam kopyalanmıyor | IMD/shutdown örneği — her FS deseni bizde geçerli değil |

---

# 4. Sistem Mimarisi

## 4.1 Katmanlı Sistem Görünümü

```
┌───────────────────────────────────────────────────────────────────────┐
│                         İZLEME MERKEZİ (pist kenarı)                  │
│   Taban istasyon radyo ──> Alım servisi ──> CSV yazıcı (resmî kayıt)  │
│                                   └──────> Canlı arayüz (Qt/Web)      │
│                                   └──────> Analiz deposu (opsiyonel)  │
└───────────────────────────▲───────────────────────────────────────────┘
                            │  tek yönlü RF / GSM  (geri: yalnız ACK)
╔═══════════════════════════╪═══════════════════════════════════════════╗
║                        ARAÇ SINIRI                                    ║
║  ┌────────────────────────┴───────────────────────────┐               ║
║  │  TELEMETRİ & KAYIT DÜĞÜMÜ (TLM)                    │               ║
║  │  MCU + RF modülü + (ops. GSM) + SD + GPS           │               ║
║  └────────────────────────┬───────────────────────────┘               ║
║                           │                                           ║
║  ══════════════════ CAN OMURGASI (500 kbit/s, izoleli) ═══════════    ║
║     │            │             │            │            │            ║
║  ┌──┴───┐   ┌────┴────┐   ┌────┴────┐  ┌────┴────┐  ┌────┴─────┐      ║
║  │ AKS  │   │  BYS    │   │ Motor   │  │  YŞB    │  │ İzolasyon│      ║
║  │ VCU  │   │ (BMS)   │   │ Sürücü  │  │ (OBC)   │  │  İzleme  │      ║
║  └──┬───┘   └────┬────┘   └────┬────┘  └────┬────┘  └────┬─────┘      ║
║     │            │             │            │            │            ║
║  ┌──┴─────────┐  │        ┌────┴────┐       │            │            ║
║  │ HMI / Ekran│  │        │  MOTOR  │       │            │            ║
║  └────────────┘  │        └─────────┘       │            │            ║
║                  │                          │            │            ║
║  ┌───────────────┴──────────────────────────┴────────────┴─────────┐  ║
║  │   YÜKSEK GERİLİM (HV) ALANI:  Batarya · S1/S2 · Preşarj ·       │  ║
║  │   Sigorta · Ana devre kesici · Acil durdurma kontaktörleri      │  ║
║  └──────────────────────────────────────────────────────────────────┘ ║
║                                                                       ║
║  ┌──────────────────────────────────────────────────────────────────┐ ║
║  │   GÜVENLİK DÖNGÜSÜ (donanımsal, yazılımdan bağımsız):            │ ║
║  │   İç acil stop ─ Dış acil stop ─ BYS hata rölesi ─ Termik yedek  │ ║
║  │   → Kontaktör bobini (NO, fail-safe)                             │ ║
║  └──────────────────────────────────────────────────────────────────┘ ║
╚═══════════════════════════════════════════════════════════════════════╝
```

## 4.2 ECU Topolojisi — Üç Seçenek

`[K-1]` **Karar kapısı: ECU sayısı ve dağılımı.**

### Seçenek A — Yoğunlaştırılmış (3 düğüm)

```
[AKS+Telemetri+HMI tek MCU]  ─CAN─  [BYS]  ─CAN─  [İzolasyon]
                                              (Motor sürücüsü: hazır ürün)
```

| Artı | Eksi |
|---|---|
| En az kablo, en az konnektör, en hafif | Tek MCU arızası = her şey durur |
| En hızlı geliştirme | Telemetri ve tork kontrolü aynı çekirdekte → zamanlama çakışması |
| Maliyet düşük | Teknik kontrolde "AKS'yi fiziksel gösterin" dendiğinde ayrıştırması zor |
| | Ekip paralel çalışamaz (tek repo, tek kart) |

### Seçenek B — Dengeli (4–5 düğüm) — **önerilen başlangıç**

```
[AKS/VCU] ─┬─CAN─ [BYS] ─isoSPI─ [Hücre ölçüm kartları]
           ├─CAN─ [Telemetri + Kayıt]
           ├─CAN─ [İzolasyon İzleme]
           ├─CAN─ [YŞB]
           ├─CAN─ [Motor Sürücüsü (hazır veya özgün)]
           └─SPI/UART─ [HMI Ekran MCU]
```

| Artı | Eksi |
|---|---|
| Sorumluluk ayrımı net; alt ekipler paralel çalışır | Daha fazla kart, konnektör, harness |
| Telemetri düğümü bağımsız → erken bitirilebilir `[R-D2]` | CAN yük ve zamanlama tasarımı gerekiyor |
| Bir düğüm ölse diğerleri güvenli moda geçer | Daha fazla güç tüketimi |
| Teknik kontrolde her birim ayrı gösterilebilir | |
| Rapor puanlaması (ayrı başlıklar) ile birebir örtüşüyor | |

### Seçenek C — Tam Dağıtık (6+ düğüm, sensör düğümleri dâhil)

| Artı | Eksi |
|---|---|
| En modüler, en ölçeklenebilir | İlk yıl için aşırı mühendislik |
| Arıza izolasyonu en iyi | Harness ağırlığı ve karmaşıklığı |
| | Entegrasyon riski `[R-D3]` en yüksek |

**Öneri:** **Seçenek B** ile başla. AKS ve Telemetri kartlarını **aynı PCB tasarımı/aynı MCU ailesi** üzerinde, farklı yazılım yüküyle üret → stok, yedek parça ve öğrenme eğrisi tek. Gerekirse Seçenek A'ya (birleştirme) veya C'ye (bölme) geçiş, CAN arayüzü sabit kaldığı sürece maliyetsizdir. Mimarinin esnekliği tam olarak buradan gelir.

### Karar kriterleri (toplantıda tartışılacak)

| Kriter | Ağırlık önerisi | Not |
|---|---|---|
| Yazılım ekibinin kişi sayısı ve paralel çalışma ihtiyacı | Yüksek | 2–3 kişiyse A, 4+ kişiyse B |
| PCB üretim/tedarik süresi ve bütçe | Yüksek | Tek tasarım × N adet ucuzlatır |
| Teknik kontrolde ayrı gösterim kolaylığı | Orta | B lehine |
| Harness ağırlığı (verim/hız) | Orta | Mekanikle birlikte |
| Arıza toleransı | Yüksek | B/C lehine |

## 4.3 Haberleşme Omurgası — CAN Tasarımı

### 4.3.1 Fiziksel katman

| Parametre | Seçim | Gerekçe |
|---|---|---|
| Protokol | Klasik CAN 2.0B | Hazır motor sürücüsü/YŞB ile uyum. CAN FD'yi **tüm** düğümler desteklemedikçe açma. |
| Hız | 500 kbit/s | Otomotiv standardı; 8 byte çerçeve, 40 m'ye kadar sorunsuz |
| Kablo | Burgulu çift + ekran (STP), 120 Ω karakteristik | `[R-C1]` |
| Terminasyon | **Tam 2 adet** 120 Ω, hattın iki ucunda | En sık yapılan hata: her kartta terminasyon bırakmak |
| Alıcı-verici | **Galvanik izoleli** (ör. ISO1042, ADM3053) — en azından HV'ye yakın düğümlerde | Gürültü + güvenlik |
| Topoloji | Omurga + ≤30 cm stub | Yıldız topoloji yasak |
| Güzergâh | Güç kablolarından ≥ 20 cm ayrı, dik kesişim | EMC |

### 4.3.2 Mesaj kataloğu — ilk taslak

> **Not:** Bu taslak `[K-2]` karar kapısına girdidir; tek doğrusu **DBC dosyasıdır**, bu tablo değil. Kod, DBC'den üretilir (bkz. 6.4).

| CAN ID | Ad | Yayıncı | Periyot | İçerik |
|:-----|:-------------|:--------|:------|:--------------------------------|
| `0x080` | `SYS_Emergency` | Herkes | Olay | Hata sınıfı, kaynak düğüm, DTC kodu |
| `0x100` | `BMS_Pack` | BYS | 100 ms | Paket V (0,1 V), paket I (±0,1 A), SoC (%0,5), durum |
| `0x101` | `BMS_Limits` | BYS | 100 ms | Max deşarj akımı (DCL), max şarj akımı (CCL), max güç |
| `0x102` | `BMS_CellExtremes` | BYS | 200 ms | Min/max hücre V + indeks, min/max hücre T + indeks |
| `0x103` | `BMS_Temps` | BYS | 500 ms | Sensör başına sıcaklık (çoklu çerçeve/multiplex) |
| `0x104` | `BMS_Diag` | BYS | 500 ms | Sensör arıza bayrakları, dengeleme durumu, SoH |
| `0x110` | `BMS_ChargeCmd` | BYS | 100 ms | Şarj izni, hedef V, hedef I  → **YŞB'nin tek komut kaynağı** (K21) |
| `0x180` | `VCU_State` | AKS | 50 ms | Araç durumu, tork isteği, S1/S2 talebi, hata sınıfı |
| `0x181` | `VCU_Motion` | AKS | 100 ms | Hız (0,1 km/h), mesafe, tur no, geçen süre |
| `0x182` | `VCU_Energy` | AKS | 200 ms | Kalan enerji (Wh), tüketilen (Wh), geri kazanılan (Wh), anlık güç (W) |
| `0x183` | `VCU_Pedals` | AKS | 50 ms | Gaz %, fren durumu, APPS geçerlilik bayrakları |
| `0x200` | `MCU_Status` | Motor sürücüsü | 50 ms | Gerçek tork, devir, faz akımı, sürücü sıcaklığı, hata |
| `0x201` | `MCU_Cmd` | AKS | 50 ms | Tork/akım komutu, yön, etkinleştirme |
| `0x300` | `IMD_Status` | İzolasyon | 1000 ms | R_iso (+), R_iso (−), R_eşdeğer, durum, kalibrasyon geçerli mi |
| `0x400` | `OBC_Status` | YŞB | 500 ms | Gerçek çıkış V/I, sıcaklık, şebeke durumu, hata |
| `0x7E0+n` | `NODE_Heartbeat` | Her düğüm | 100 ms | Düğüm ID, uptime, yazılım sürümü (git hash kısa), hata sayacı |

**Tasarım kuralları:**

1. **ID = öncelik.** Küçük ID = yüksek öncelik. Güvenlik > kontrol > durum > teşhis.
2. **Her düğüm kalp atışı yayar.** Tüketici 3 periyot (300 ms) içinde duymazsa → o düğüm "kayıp", ilgili sinyaller geçersiz, güvenli varsayıma düşülür. YŞB için bu süre **≤ 1 s** (K21).
3. **Hiçbir sinyal "çıplak" tüketilmez.** Her sinyalin bir `valid` bayrağı ve bir yaşı vardır. Eski veri = yok veri.
4. **Fiziksel değer ↔ ham değer dönüşümü tek yerde:** DBC'den üretilen encode/decode katmanında. Uygulama katmanı ölçekleme bilmez.
5. **Hata sayaçları izlenir** (TEC/REC, bus-off). Bus-off sayısı telemetride ve ekranda görünür `[R-C1]`.
6. **Yük hedefi < %30.** Yukarıdaki katalog 500 kbit/s'de kabaca %10–15 yük üretir; genişleme payı bırakılıyor.

`[K-2]` **Karar kapısı: CAN ID şeması, hız ve DBC sahipliği.** DBC dosyası `common/` altında tek kaynak; değişiklik PR ile ve tüm düğüm sahiplerinin onayıyla.

## 4.4 Güvenlik Mimarisi

### 4.4.1 İki katman ilkesi

> **Hiçbir can/yangın güvenliği fonksiyonu yalnızca yazılıma bırakılmaz.**

| Fonksiyon | Yazılım katmanı | Donanım yedeği |
|---|---|---|
| Aşırı sıcaklık kesme (70 °C) | BYS eşik + kontaktör açma | Termik anahtar (klikson) güvenlik döngüsünde seri |
| Aşırı gerilim / aşırı akım | BYS koruma + tork limiti | Sigorta (`V×I ≤ 5 kW`), motor sürücüsü donanım limiti |
| Acil durdurma | — (yazılım karışmaz) | İç + dış NK buton → kontaktör bobini |
| Sesli/ışıklı sıcaklık uyarısı | BYS tetikler | Sıcaklık göstergesi ↔ flaşör **elektriksel** bağlantı (K15, B3 6-e-ii) |
| Şarj/sürüş kilitleme | Durum makinesi S1/S2 | Karşılıklı donanımsal kilit (S1 ve S2 aynı anda kapanamaz) |
| Fren lambası | **Yok** — yazılım dokunmaz | Mekanik NK anahtar (K31) |
| Güç sınırı 5 kW | Yazılımsal limiter | Sürücü akım limiti + sigorta |

### 4.4.2 Araç durum makinesi

```
                        ┌──────────┐
                        │   OFF    │
                        └────┬─────┘
                             │ LV enerji
                        ┌────▼─────┐   öz-test hatası
                        │   INIT   ├──────────────────┐
                        │ öz-test  │                  │
                        └────┬─────┘                  │
                             │ tüm düğümler hazır     │
                        ┌────▼─────┐                  │
             ┌──────────┤ STANDBY  ├──────────┐       │
             │          │ HV kapalı│          │       │
   şarj fişi │          └──────────┘          │ sürüş │
   algılandı │                                │ talebi│
  (çift kanal)│                               │+fren  │
        ┌────▼────────┐              ┌────────▼──────┐│
        │ CHG_PRECHG  │              │  DRV_PRECHG   ││
        │ S1↓ S2↑     │              │  S1↑ S2↓      ││
        └────┬────────┘              └────────┬──────┘│
             │ busV ≥ %95                     │ busV ≥ %95
        ┌────▼────────┐              ┌────────▼──────┐│
        │  CHARGING   │              │  DRIVE_READY  ││
        │ BYS kontrol │              │  (RTDS sesi)  ││
        └────┬────────┘              └────────┬──────┘│
             │ tamam/iptal                    │ gaz>0 │
        ┌────▼────────┐              ┌────────▼──────┐│
        │ CHG_DONE    │              │    DRIVE      ││
        └─────────────┘              └───┬───────┬───┘│
                                         │       │    │
                                  derate │       │ ağır hata
                                    ┌────▼───┐   │    │
                                    │  LIMP  │   │    │
                                    └────┬───┘   │    │
                                         │       │    │
                                  ┌──────▼───────▼────▼──┐
                                  │       FAULT          │
                                  │  S1↑ S2↑  tork=0     │
                                  │  DTC kaydı + telemetri│
                                  └──────────────────────┘
```

**Geçiş muhafızları (guard):**

| Geçiş | Şart |
|---|---|
| INIT → STANDBY | Tüm zorunlu CAN düğümleri kalp atışı veriyor; sensör öz-testleri geçti; kalibrasyon flash'tan okundu |
| STANDBY → DRV_PRECHG | Şarj fişi **yok** (çift kanal teyitli) **VE** fren basılı **VE** gaz pedalı <%5 **VE** aktif hata yok |
| DRIVE_READY → DRIVE | Sürücü gaza bastı; RTDS tamamlandı |
| DRIVE → geri vites | Araç hızı < 3 km/h **VE** fren basılı **VE** fiziksel geri vites anahtarı `[K-8]` |
| STANDBY → CHG_PRECHG | Şarj fişi **var** (çift kanal) **VE** araç hızı = 0 **VE** BYS şarja izin veriyor |
| Herhangi → FAULT | F4 sınıfı hata |
| FAULT → STANDBY | Yalnızca **güç kes-aç** ile (otomatik kurtarma yok) |

**`[V-2]`** FAULT'tan otomatik çıkış olmaması bilinçli bir tercihtir: teknik kontrolde "hata verdi ama kendi kendine düzeldi" senaryosu jüriye güven vermez, sahada da tehlikelidir.

### 4.4.3 Hata sınıflandırması

| Sınıf | Adı | Davranış | Örnek |
|---|---|---|---|
| **F0** | Bilgi | Kaydet | Dengeleme başladı |
| **F1** | Uyarı | Ekran + telemetri bayrağı | **İzolasyon direnci düştü** (K26), hücre dengesizliği |
| **F2** | Derate | Tork/güç sınırla | Batarya sıcak (55 °C), sürücü sıcak, SoC düşük |
| **F3** | Güvenli duruş | Tork = 0, HV açık kalır, araç yuvarlanır | APPS geçersiz, BYS CAN kaybı, fren-gaz çakışması |
| **F4** | Kapatma | S1 & S2 açık, tork = 0 | 70 °C aşımı, hücre aşırı/düşük gerilim, paket >150 V, preşarj zaman aşımı |

> **Kritik not:** İzolasyon kaybı **asla F4 değildir**. Bölüm 3 md. 10-i açıkça "yarış esnasında aracın yarış dışı kalmaması için, izolasyon kaybı durumunda aracın enerjisinin kesilmesine gerek yoktur" diyor. Formula Student mimarisinden kopyalanırsa yarış kaybedilir. `[R-A12]`

### 4.4.4 Preşarj mantığı

```
1. Ön koşul: bus gerilimi < 10 V, tüm kontaktörler açık, hata yok
2. Negatif kontaktör kapat                         → 50 ms bekle
3. Preşarj rölesi kapat (R_preşarj üzerinden)
4. Döngü: V_bus izle; V_bus ≥ 0,95 × V_paket olana kadar (max T_preşarj)
   ├─ Başarılı  → 5. adım
   └─ Zaman aşımı veya V_bus artmıyor → F4 FAULT (kısa devre şüphesi)
5. Pozitif ana kontaktör kapat                     → 50 ms bekle
6. Preşarj rölesini aç
7. V_bus < %90 düşerse herhangi bir anda → F4
```

`T_preşarj ≈ 5 × R_preşarj × C_bus`, üstüne %50 pay. `[A-1]` Motor sürücüsü giriş kapasitansı (C_bus) bilinmeden bu hesap yapılamaz — sürücü seçimiyle birlikte kapanacak.

**Kontaktör sahipliği `[K-3]`:** Preşarj ve ana kontaktörleri **AKS mi BYS mi** sürecek? Şartname ikisine de izin veriyor ("AKS veya BYS tarafından", B3 8.2-a-iii). Öneri: **BYS sürsün** — çünkü hücre/sıcaklık verisine en yakın o; AKS talep eder, BYS onaylar ve uygular. Böylece BYS, AKS çökse bile bataryayı koruyabilir.

---

# 5. Alt Sistem Mimarileri

## 5.1 AKS / VCU — Araç Kontrol Sistemi

Şartname 9.1.1'de **7 ana fonksiyon** sayıyor. Rapora yazılan her fonksiyon teknik kontrolde gösterilmek zorunda `[R-A16]`. Bu yüzden her fonksiyonun yanına **"nasıl gösterilir"** sütunu ekliyoruz — bu, raporu yazarken doğrudan kullanılacak.

| # | Fonksiyon (B3 9.1.1) | Mimari karşılığı | Teknik kontrolde nasıl gösterilir |
|---|---|---|---|
| a | Motor tork kontrolü | Pedal haritası → hız/güç limiti → rampa → CAN tork komutu | Tekerlek havadayken gaz uygulaması; ekranda tork isteği vs. gerçek tork |
| b | Geri kazanımlı frenleme optimizasyonu | BYS'nin CCL'sine göre dinamik rejen akımı sınırı | Ekranda rejen akımı + BYS CCL'si yan yana; gaz bırakıldığında negatif akım |
| c | Araç enerji yönetim sistemi | Wh entegratörü + SoC + kalan menzil + tur bütçesi | Ekranda kalan Wh; telemetride aynı değer |
| d | Araç içi haberleşme sistemi | CAN omurgası + DBC + kalp atışı izleme | Kablo çekme testi → ekranda "BYS kayıp" uyarısı ve güvenli moda düşüş |
| e | Arıza teşhisi | DTC yöneticisi + olay günlüğü + sensör tanılaması | Ekran menüsünden DTC listesi; sensör kısa/açık devre simülasyonu |
| f | Araç durumunun izlenmesi ve kullanıcıya iletilmesi | HMI ekran + sesli/ışıklı uyarılar | Doğrudan ekran gösterimi |
| g | Araç verilerinin izleme merkezine aktarılması | Telemetri düğümü | Canlı merkez ekranı + CSV dosyası |

### 5.1.1 Tork yolu (zincir)

```
Gaz pedalı (2 kanal)
   │  ├─ Kanal makullük kontrolü (|A−B| > %10 → 100 ms içinde tork=0)  [R-C3]
   │  ├─ Açık/kısa devre teşhisi (kanal aralık dışı)
   │  └─ Başlangıç konumu kilidi (açılışta gaz > %5 ise sürüşe izin verme)
   ▼
Ham gaz % ──> Ölü bant + filtreleme (düşük geçiren, ~20 ms)
   ▼
Sürüş modu haritası  [ECO | NORMAL | GERİ | SÜRÜNME]
   ▼
Ham tork isteği (Nm)
   ▼
┌─────────── SINIRLAYICILAR (en kısıtlayıcı kazanır) ───────────┐
│ 1. Güç sınırı:   P = V_paket × I_paket ≤ 4500 W  [R-A7]       │
│ 2. BYS deşarj akım limiti (DCL)                               │
│ 3. Sıcaklık deratesi (batarya / motor / sürücü)                │
│ 4. Hız sınırı (antrenman modunda 45 km/h uyarı, 48 km/h kesme) │
│ 5. Geri viteste hız sınırı (ör. 8 km/h)                        │
│ 6. Fren önceliği (BPPC): fren basılı + gaz > %25 → tork = 0    │
│ 7. SoC koruması (kritik SoC'de güç kısma)                      │
└───────────────────────────┬───────────────────────────────────┘
   ▼
Eğim (slew rate) sınırlayıcı — kalkışta tork basamağı yok  [R-A7]
   ▼
CAN tork komutu ──> Motor sürücüsü ──> (sürücünün kendi donanım limiti)
```

### 5.1.2 Sürünme modu (creep) — Dinamik Sürüş Testi sigortası

`[R-A15]` dinamik sürüş testinde aracın durması **elemedir** ve elenince batarya/BYS/AKS/telemetri/izolasyon dâhil hiçbir teknik kontrole girilemez. Bu yüzden düşük hızda tork kontrolü ayrı bir mod olarak tasarlanır:

- 0–5 km/h aralığında kapalı çevrim hız kontrolü (küçük ama kesintisiz tork)
- Manevra sırasında sürücü gazı tamamen bıraksa bile araç **durmaz**, yavaşça ilerler (fren basılana kadar)
- Kasis/rampa üzerinde geri kaçmayı önleyen hill-hold davranışı `[K-4]`

### 5.1.3 Hız ölçümü ve kalibrasyon

`[R-A19]` antrenmanda 50 km/h aşımı diskalifiye; gösterge 48 gösterirken gerçekte 53 gidilmesi klasik hatadır.

| Kaynak | Rol | Not |
|---|---|---|
| Tekerlek sensörü (hall + mıknatıs halkası / ABS dişlisi) | **Birincil** | Diş sayısı ↑ = düşük hızda çözünürlük ↑ (≥24 diş önerilir) |
| Motor konum sensörü (hall/enkoder) üzerinden | **İkincil** | Dişli oranı × lastik çevresi |
| GPS | **Çapraz doğrulama** | 1 Hz yeterli; sadece sağlama için |

**Kalibrasyon prosedürü:** Lastik çevresi *fiziksel roll-out testi* ile ölçülür (tebeşir işareti, 10 tur, ortalama) — katalog değeri **kullanılmaz**. Üç kaynak arasındaki fark >%2 ise ekranda uyarı + telemetri bayrağı.

**Gösterge ve telemetri aynı sinyalden beslenir.** İki ayrı hesap = iki ayrı hata kaynağı.

### 5.1.4 Tur ve süre yönetimi

`[R-B4]` 3 tur 20 dakikada; takip tamamen takımın sorumluluğunda.

- **Birincil:** GPS geofence (start/finish çizgisinde ~15 m yarıçaplı bölge, yön kontrolü ile) — pist GPS koordinatları talep üzerine TÜBİTAK'tan alınabilir (B1 4.1.1-e)
- **İkincil:** Kümülatif mesafe (tekerlek sayacı) — 1370 m ± %10 pencere
- **Üçüncül:** Direksiyon üzerinde fiziksel "tur" butonu (sürücü onayı)
- **Bağımsız dördüncü:** İzleme merkezinde ayrı sayaç (araçtan gelen mesafe + operatör onayı)
- Ekranda: **büyük tur numarası**, geçen süre, 20 dk geri sayımı, tur başına ortalama hız

## 5.2 BYS / BMS — Batarya Yönetim Sistemi

### 5.2.1 Topoloji seçimi `[K-5]`

| Seçenek | Açıklama | Uygunluk |
|---|---|---|
| **Merkezî** | Tek kart, tüm hücre uçları karta geliyor | ≤ 24 hücre, kısa kablo. Basit ama harness ağır ve gürültüye açık |
| **Modüler (master/slave)** | Her modülde AFE kartı, isoSPI ile master'a | **Önerilen.** 40S civarı paketlerde temiz, ENNOID deseninde kanıtlı |
| **Hazır ürün** | Ticari BYS | Rapor puanı (200) ve "özgünlük" açısından zayıf; ancak Yıl-1 için yedek plan |

> Şartname hazır ürün kullanımını yasaklamıyor ama "seçilme nedeni, teknik özellikleri, bağlantı şeması ve çalışma prensibi" isteniyor (B3 9.4 sonu). Özgün tasarım puan ve teknik kontrol savunması açısından belirgin avantajlı.

### 5.2.2 Ölçüm zinciri

| Ölçüm | Yöntem | Kural |
|---|---|---|
| Hücre gerilimi | **Adanmış AFE** — LTC6811 / ADBMS6815 / BQ76952 sınıfı | Gerilim bölücü **yasak** (K17) |
| Paket gerilimi | İzole gerilim ölçümü (ayrı kanal, AFE toplamıyla çapraz kontrol) | 150 V üst sınır alarmı (K12) |
| Paket akımı | Hall etkili sensör (LEM HASS/HTFS sınıfı) **veya** şönt + izole amplifikatör | Çift aralık önerilir: ±100 A kaba + ±20 A hassas → SoC doğruluğu |
| Sıcaklık | NTC 10k (paket başına ≥2 + 1 harici test) | Yerleşim **termal analiz sonucuna göre** (K14, B3 5-f) |
| İzolasyon | Ayrı cihaz (5.5) | — |

**Sensör teşhisi (yazılım) `[R-A9]`:**

| Arıza | Tespit | Tepki |
|---|---|---|
| Açık devre (kopuk) | ADC değeri üst raya dayalı | Sensör geçersiz; kalan sensörlerin **en kötüsü** esas alınır |
| Kısa devre | ADC alt raya dayalı | Aynı |
| Donmuş değer | N örnek boyunca değişim yok (+ komşu sensörler değişiyor) | Sensör şüpheli → uyarı |
| Komşuluk tutarsızlığı | Bir sensör diğerlerinden > ΔT sapıyor | Uyarı + ekranda sensör detayı |
| **Tüm sensörler geçersiz** | — | **F4** — en kötü durum varsayımı |

Ekranda sensör bazında değer gösterimi olmalı; teknik kontrolde "hangi sensör nerede, ne gösteriyor" sorusu kesin gelir.

### 5.2.3 SoC ve kalan enerji `[R-B2]`

```
Kulon sayımı (birincil)
   SoC(t) = SoC(0) − (1/Q_kullanılabilir) ∫ η(I,T)·I dt
      │
      ├─ Dinlenmede OCV düzeltmesi
      │     Koşul: |I| < I_eşik  VE  süre > t_dinlenme  VE  |dV/dt| < eşik
      │     LFP için: düz OCV platosunda **zayıf** güven ağırlığı,
      │               uçlarda (< %15, > %85) **güçlü** ağırlık
      │
      ├─ Sıcaklık kompanzasyonu (kullanılabilir kapasite T'ye bağlı)
      │
      └─ (Opsiyonel, Faz-2) 1-RC veya 2-RC eşdeğer devre + EKF
            durumlar: [SoC, V_RC_hızlı, V_RC_yavaş]

Kalan enerji (Wh) — şartnamenin istediği alan:
   E_kalan = E_kullanılabilir_toplam − ∫ P dt        (birincil, doğrudan ölçüm)
   E_kontrol = SoC × E_nominal × f(T)                (çapraz kontrol)
   Fark > %10 → telemetride bayrak + ekranda uyarı
```

**Kalibrasyon:** Gerçek kapasite, tam şarj→tam deşarj çevrimiyle ölçülür ve flash'a yazılır. Katalog Ah değeri kullanılmaz. Her 10 çevrimde bir yeniden ölçülmesi önerilir.

**Kimya notu:** LFP'nin düz OCV eğrisi SoC tahminini zorlaştırır; bu yüzden **akım sensörü doğruluğu** LFP'de NMC'den daha kritiktir. Kimya seçimi `[K-6]` ile bağlantılı.

`[K-6]` **Hücre kimyası:** LFP (güvenli, uzun ömür, düz OCV → zor SoC, ağır) vs NMC (yüksek enerji yoğunluğu, hafif, daha dik OCV → kolay SoC, termal kaçak riski yüksek). LiPo **yasak** (B2 9.2-a). Karar mekanik (ağırlık) + EE (termal) + yazılım (SoC) ortak kararıdır.

### 5.2.4 Dengeleme `[R-B3]`

- **Pasif dengeleme** (direnç üzerinden boşaltma) yeterli ve şartnameye uygun (K18)
- Yalnızca şarj sonunda ve |I| küçükken aktif; sürüşte kapalı
- **Teknik kontrol için "gösterilebilir test modu":** ekranda "dengeleme aktif", hangi hücrelerin boşaltıldığı, min-max hücre gerilim farkı (mV)
- Termal sınır: aynı anda boşaltılan hücre sayısı sınırlanır (kart ısınması)

### 5.2.5 Sıcaklık koruma zinciri `[R-A8]` — en kritik zincir

```
T_max hesabı (tüm geçerli sensörlerin maksimumu)
   │
   ├─ T ≥ 45 °C  → F2: soğutma fanı tam güç, tork deratesi başlar
   ├─ T ≥ 55 °C  → F1+F2: **sesli (≥80 dB @2m) + ışıklı uyarı**, derate derinleşir
   │                 ↳ flaşör sürüşü: BYS çıkışı + donanımsal bağlantı (K15)
   └─ T ≥ 70 °C  → **F4: batarya elektriksel bağlantısı kesilir** (S1 & S2 açık)
                     ↳ yedek: termik anahtar güvenlik döngüsünde seri
```

**Test edilebilirlik:** Şartname 55–70 °C arasında "test imkânı sağlayacak bir aralık" istiyor. Harici test sensörü tam da bunun için var. Fonksiyonel test **gerçek ısıtmayla** (ısı tabancası / sıcak su banyosu) yapılmalı, simüle değerle değil — teknik kontrolde gerçek ısıtma istenebilir.

## 5.3 Telemetri — Araç Tarafı

> Risk analizinin sonuç bölümünün de söylediği gibi: **geliştirmeye buradan başlanacak.** 8 risk buraya bağlı ve modül donanım tedarikinden bağımsız.

### 5.3.1 Radyo seçimi `[K-7]`

| Seçenek | Menzil | Artı | Eksi | Değerlendirme |
|---|---|---|---|---|
| **Sub-GHz LoRa (SX1262/SX1276)** 868 MHz | km+ | Yüksek link bütçesi (~170 dB), bina/ağaç arkasında iyi, altyapı bağımsız | Düşük veri hızı, ETSI görev çevrimi kısıtı | **Birincil aday** |
| **Sub-GHz FSK/GFSK** 868 MHz | ~1–2 km | Daha yüksek veri hızı, düşük gecikme | LoRa'dan daha az dayanıklı | Alternatif |
| **RFD900 sınıfı modem** | 15 km+ | Çok güçlü, anten çeşitlemesi, kanıtlı | Genelde **915 MHz** — TR'de bant uygunluğu sorunlu `[A-2]` | Bant doğrulanmadan seçilmez |
| **GSM/LTE modülü** (SIM7600 / Quectel EC25 / BG95) | Şebeke | Menzil sorunu yok, yüksek bant genişliği | Şebeke bağımlılığı, gecikme değişkenliği, Gebze'de kapsama `[A-3]` | **İkincil yol adayı** |
| **2,4 GHz (ESP-NOW, nRF24)** | 50–300 m | Ucuz, kolay | **Yetersiz menzil** — 1000 m hedefini karşılamaz | Elenmiştir |

**Öneri: çift yol (dual-link).** Birincil sub-GHz P2P + ikincil GSM. Her iki yol da **tek yönlü** ve aynı paket formatını taşır; merkez sıra numarasıyla birleştirip tekilleştirir. `[R-A1]` diskalifiye riskini tek başına en çok düşüren karardır. Maliyeti: bir ek modül + merkezde birleştirme mantığı.

> **Kural netliği:** B3 md. 9.2-a "bir RF **veya** GSM modülü aracılığıyla" diyor. Yasak olan "switch, modem vb. mobil cihazlar"dır (md. 9.2-i) — yani hazır bir 4G router/hotspot. Lehimli bir GSM **modülü** açıkça izinlidir. Yine de ikili yol kullanılacaksa `[A-4]` Google Groups'tan yazılı teyit alınmalıdır.

### 5.3.2 Link bütçesi ve anten `[R-A1]`

```
Alınan güç (dBm) = TX gücü − TX kablo/konnektör kaybı + TX anten kazancı
                   − Yol kaybı − Gölgeleme/fading payı
                   + RX anten kazancı − RX kablo kaybı
Link marjı = Alınan güç − Alıcı hassasiyeti      →  hedef ≥ 15–20 dB
```

Yapılacaklar:

1. **Hesap** — serbest uzay yol kaybı + en az 15 dB fazla kayıp payı (bina, ağaç, viraj)
2. **Saha ölçümü** — pistte tur boyunca RSSI/paket kaybı haritası; en kötü nokta belirlenir
3. **Anten yerleşimi** (mekanik ekiple ortak karar):
   - Araç anteni **mümkün olan en yüksek noktada**, yeterli toprak düzlemiyle
   - Motor sürücüsü ve HV kablolarından uzak (gürültü)
   - **`[K-10]` Kabuk malzemesi kritik:** karbon fiber kabuk RF'i **bloke eder**. Anten kabuk dışında olmalı veya kabukta cam elyaf/kevlar "RF penceresi" bırakılmalı. Bu karar, kompozit kalıbı çekilmeden verilmeli.
   - Merkezde yönlü anten (Yagi/panel) + yüksek direk
4. **Otomatik yeniden bağlanma:** bağlantı kaybı → geri çekilmeli (backoff) yeniden deneme; kanal değiştirme opsiyonu
5. **Prova:** "kopar-bekle-bağlan" senaryosu teknik kontrol öncesi **≥5 kez** birebir denenecek

### 5.3.3 Paket formatı (taslak)

```
┌────┬─────┬───────┬──────┬───────┬──────┬───────┬──────┬───────┬───────┬──────┐
│SOF │ ver │ oturum│ seq  │ t_ms  │ hız  │ T_max │ V_pak│ Wh_kal│ bayrak│ CRC16│
│0xAA│ u8  │  u16  │ u16  │  u32  │ u16  │  i16  │ u16  │  u16  │  u16  │ u16  │
│0x55│     │       │      │       │ 0.1  │ 0.1°C │ 0.1V │  1 Wh │       │      │
└────┴─────┴───────┴──────┴───────┴──────┴───────┴──────┴───────┴───────┴──────┘
                                    ≈ 23 byte
Genişleme (aynı çerçevede veya ikinci tip paket):
  SoC (u8, %0.5) · anlık güç (i16, W) · min/max hücre V (u16×2)
  R_iso (u16, kΩ) · tur no (u8) · motor sıcaklığı (i16) · GPS (i32×2)
```

| Alan | Neden var |
|---|---|
| `oturum` | `[R-A3]` — merkez her açılışta yeni dosya açar; araçta üretilir |
| `seq` | `[R-C2]` — kayıp paket tespiti, tekilleştirme (çift yol), kesinti hesabı |
| `t_ms` | K7 — **araç açılışından itibaren ms**, tek zaman referansı |
| `CRC16` | B3 9.2-c-v "opsiyonel olarak bütünlük kontrolü" — biz zorunlu yapıyoruz |
| `bayrak` | Hata sınıfı, sensör geçerliliği, mod, link durumu |

**Gönderim periyodu:** 1 Hz (kural ≤5 s). 2 Hz de yapılabilir; radyo görev çevrimi ve link bütçesine göre `[K-7]` ile birlikte kararlaştırılır. **Kural sınırına yaslanma** — 1 Hz, 5 s kuralına 5× marj bırakır.

### 5.3.4 Alıcı yüzey minimizasyonu `[R-A14]`

Araç tarafında gelen veriyi işleyen kod **yalnızca şunu yapar**:

```c
/* Araçta bulunan TEK gelen-mesaj işleyicisi.
   Komut ayrıştırma, parametre yazma, mod değiştirme YOKTUR. */
void tlm_on_rx(const uint8_t *buf, size_t len)
{
    if (len != ACK_LEN)          return;   /* sabit uzunluk */
    if (buf[0] != ACK_MAGIC)     return;   /* sabit imza    */
    if (!crc_ok(buf, len))       return;
    link.last_ack_ms  = time_ms();         /* TEK yan etki  */
    link.last_ack_seq = rd_u16(buf + 1);
}
```

Bu fonksiyon dışında araçta hiçbir yerde RF alım verisi okunmaz. Kod incelemesinde denetlenecek kural olarak yazılır. OTA kütüphanesi projeye **hiç dâhil edilmez** (bağımlılık olarak bile).

### 5.3.5 Kesinti kaydı `[R-A2, A4]` — sık kaçırılan detay

Şartname araç tarafında **yalnızca kesinti aralığının** kaydedilmesine izin veriyor (B3 9.2-e ve 9.4-b-vi).

```
Bağlantı durumu izleme:
   ACK son geldiği andan itibaren geçen süre > T_kopuk (ör. 3 s)
      → link = KOPUK, kesinti oturumu AÇ, t_baslangic kaydet
   ACK tekrar geldi
      → kesinti oturumu KAPAT, t_bitis kaydet

Araç SD kartında:
   outage_<oturum>_<n>.csv      ← SADECE kesinti aralığındaki satırlar
                                   (teknik kontrolde gösterilecek dosya)
   session_<oturum>_full.csv    ← tam kayıt: mühendislik/analiz için,
                                   resmî kayıt DEĞİLDİR, ayrı klasörde
```

**Neden ayrı:** Teknik kontrolde "araç içinde kayıt sadece kopuk olduğu sürede alınmalı" kuralına uyulduğu gösterilecek. Mühendislik kaydını aynı dosyada tutmak kuralı ihlal eder gibi görünür. İki ayrı dizin, iki ayrı isimlendirme.

**Ani enerji kesilmesine dayanıklılık `[R-A4]`** (acil durdurma her şeyin enerjisini keser, K27):

1. Satır bazlı **anında flush** — tampon biriktirilmez
2. Kayıt devresi beslemesine **hold-up kondansatörü** (ör. 10 000 µF) → kesme sonrası ~100–300 ms yazma penceresi
   - **Not:** Bu kondansatör LV kayıt devresindedir; tahrik hattındaki ≤1000 J sınırıyla (K40) ilgisi yoktur — raporda bu ayrım açıkça yazılmalı
3. Sabit boyutlu, önceden tahsis edilmiş dairesel tampon — dinamik bellek yok
4. Dosya sistemi: FAT32 üzerinde her satırda `f_sync`, veya daha güvenlisi **ham blok kaydı** (dosya sistemi yok) + PC'de dönüştürme
5. **Resmî kayıt merkezdedir** — araç kaydı yedektir. Bu, riskin ağırlığını tasarımla düşürür.

## 5.4 İzleme Merkezi (Telemetri Bilgisayarı)

> Araç dışında olduğu için burada PC serbesttir. Kısıtlar araç tarafındadır.

### 5.4.1 Mimarî

```
┌──────────────────────────────────────────────────────────────┐
│ Taban istasyon: MCU + RF modülü  ──USB(CDC)──> PC            │
│ (ops.) GSM yolu: TCP/UDP veya MQTT dinleyici                 │
└───────────────────────┬──────────────────────────────────────┘
                        ▼
┌──────────────────────────────────────────────────────────────┐
│ ALIM SERVİSİ                                                 │
│  · Çerçeve ayrıştırma + CRC doğrulama                        │
│  · Çift yol birleştirme (seq bazlı tekilleştirme)            │
│  · Oturum kimliği değişimi tespiti → YENİ DOSYA  [R-A3]      │
│  · Bağlantı durumu + 60 s geri sayım  [R-A1]                 │
└──────┬─────────────────────┬─────────────────────┬───────────┘
       ▼                     ▼                     ▼
┌─────────────┐      ┌──────────────┐     ┌──────────────────┐
│ CSV YAZICI  │      │ CANLI ARAYÜZ │     │ ANALİZ DEPOSU    │
│ (resmî)     │      │              │     │ (opsiyonel)      │
│ append-only │      │ Hız (büyük)  │     │ SQLite/Parquet   │
│ tek fonksiyon│     │ T_bat, V_bat │     │ veya InfluxDB    │
│ her satırda │      │ Wh, SoC      │     │ + Grafana        │
│ fsync       │      │ Tur/süre     │     │                  │
└─────────────┘      │ Link durumu  │     └──────────────────┘
                     │ Hata/DTC     │
                     └──────────────┘
```

### 5.4.2 Teknoloji seçimi `[K-11]`

| Seçenek | Artı | Eksi |
|---|---|---|
| **Python + PySide6/Qt**, PyInstaller ile tek exe | Hızlı geliştirme, offline, bağımlılık yok, raporda açıklaması kolay | Performans sınırı (bizim veri hızımızda sorun değil) |
| Python (FastAPI + WebSocket) + web arayüz (React/Svelte) | Modern, uzaktan izlenebilir, çoklu ekran | Tarayıcı + sunucu bağımlılığı, pistte kırılgan |
| C#/WPF veya Qt/C++ | Performans, tek binary | Geliştirme yavaş, ekip bilgisi gerektirir |
| InfluxDB + Grafana | Hazır görselleştirme, güçlü analiz | **Resmî CSV kaydı buna bağlanmamalı** — Docker/DB çökerse kayıt gider |

**Öneri:** **Python + PySide6 tek uygulama.** Resmî CSV yazımı bu uygulamanın içinde, hiçbir dış servise bağlı olmadan. InfluxDB/Grafana **isteğe bağlı ikinci tüketici** olarak eklenir; çökerse kayıt etkilenmez. Bu ayrım pistte hayat kurtarır.

Kütüphaneler: `pyserial` (taban istasyon), `PySide6` (arayüz), `pyqtgraph` (canlı grafik — matplotlib'den belirgin hızlı), `crccheck`, `cantools` (DBC ortak kullanımı), `pytest` (test), `numpy`/`pandas` (analiz).

### 5.4.3 Resmî CSV — tek yazıcı fonksiyon `[R-A2]`

```python
# Bu format tek bir yerde tanımlıdır. Başka hiçbir yerden dosyaya yazılmaz.
CSV_HEADER = "zaman_ms;hiz_kmh;T_bat_C;V_bat_C;kalan_enerji_Wh"
CSV_SEP    = ";"

def write_sample(fh, t_ms, hiz, t_bat, v_bat, wh):
    fh.write(f"{t_ms}{CSV_SEP}{hiz}{CSV_SEP}{t_bat}{CSV_SEP}{v_bat}{CSV_SEP}{wh}\n")
    fh.flush(); os.fsync(fh.fileno())     # her satırda diske
```

**Dosya adı:** `kayit_<YYYYMMDD_HHMMSS>_<oturumID>.csv` — oturum kimliği araçtan gelir, merkez değişimi görünce **yeni dosya açar**, asla üzerine yazmaz (K8).

**Otomatik biçim doğrulayıcı** (`tools/csv_validator.py`) — her sürüş sonrası otomatik koşar:

- [ ] Başlık satırı birebir doğru mu?
- [ ] Ayraç `;` mi, alan sayısı 5 mi?
- [ ] Alan sırası doğru mu?
- [ ] `zaman_ms` monoton artıyor mu, tam sayı mı?
- [ ] Ardışık satırlar arası fark ≤ 5000 ms mi? (K7)
- [ ] Sayısal alanlarda NaN/boş/bilimsel gösterim var mı?
- [ ] Dosya adı eşsiz mi, üzerine yazma olmuş mu?
- [ ] Ondalık ayracı **nokta** mı? (Türkçe yerel ayar virgül üretebilir — sessiz ve öldürücü hata)

> **`[A-5]` Format belirsizliği:** Şartnamedeki örnek satır `10000;30;24400;100;10000` — `T_bat_C` alanında **24400** değeri var. Bu ya milikelvin/miliderece ölçeklemesi ya da dokümantasyon hatasıdır. Ayrıca başlıkta `V_bat_C` yazıyor (`_C` soneki gerilim için anlamsız). **Google Groups üzerinden yazılı teyit alınmalıdır.** Cevap gelene kadar doğrulayıcı her iki yorumu da kabul eder; teyitten sonra sabitlenir.

### 5.4.4 Arayüz gereksinimleri (teknik kontrol odaklı)

Teknik kontrolde jüri şunlara bakacak (B3 9.4-b):

| Ekran öğesi | Gerekçe |
|---|---|
| **Hız — en büyük ve en görünür öğe** | `[R-B1]` gösterilemezse 1,5 sn ceza; hiç yoksa diskalifiye |
| Batarya en yüksek sıcaklığı, paket gerilimi, kalan enerji | B3 9.2-c zorunlu alanlar |
| **Bağlantı durumu + kesinti geri sayımı (60 s)** | `[R-A1]` — jüri bağlantıyı bilerek koparacak; geri sayım görünürse panik yok |
| Aktif kayıt dosyası yolu + satır sayısı | B3 9.4-b-iii "kayıt dosyasını net gösteriniz" |
| Oturum kimliği | Yeni dosya açıldığını göstermek için |
| Paket kayıp oranı / RSSI | Link kalitesi, savunma için |
| Tur sayacı (bağımsız) + 20 dk geri sayım | `[R-B4]` |
| Hata/DTC listesi | Teşhis fonksiyonu gösterimi |

## 5.5 İzolasyon İzleme Cihazı

Şartname özel ve FS'den **farklı** davranış istiyor. Detaylar K23–K26.

### 5.5.1 Ölçüm yöntemi `[K-12]`

| Yöntem | Prensip | Değerlendirme |
|---|---|---|
| **Asimetrik direnç (anahtarlamalı köprü)** | Bilinen direnç sırayla HV+ ve HV−'den şaseye anahtarlanır; açık/kapalı gerilim okumalarından R_iso+ ve R_iso− ayrı ayrı çözülür | **Önerilen.** Ucuz, doğru, iki rayı ayırt eder. Y-kondansatörünün yerleşme süresi beklenmelidir. |
| Simetrik köprü (sabit) | Sabit dirençlerle sürekli ölçüm | Basit ama simetrik kaçakları göremez |
| Düşük frekanslı sinyal enjeksiyonu | HV bara üzerine AC sinyal basılır, kaçak akım ölçülür | En hassas, Bender'ların yaptığı; en karmaşık |
| Hazır ürün (Bender IR155 vb.) | — | Güvenli ama pahalı ve 150 puanlık rapor başlığında özgünlük kaybı |

### 5.5.2 Yazılım gereksinimleri

```
Ölçüm döngüsü (1 Hz):
  1. Röle A kapat (HV+ → R_test → şase), yerleşme bekle (Y-kap!)
  2. V_+, V_− oku
  3. Röle A aç, röle B kapat (HV− tarafı), yerleşme bekle
  4. V_+, V_− oku
  5. R_iso+ ve R_iso− çöz, R_eşdeğer hesapla
  6. Medyan/kayan ortalama filtre (gürültü)
  7. Eşik karşılaştır:
       R_eş < R_limit  → uyarı: **sesli (≥80 dB @2m) + görsel** + CAN bayrağı
       ASLA kontaktör açma (K26)
  8. CAN'e yayınla (0x300), ekranda kΩ olarak göster
```

**Kalibrasyon `[R-A12]`:** 50 kΩ, 200 kΩ ve 1 MΩ referans dirençleriyle tablo çıkarılır; ara değerler interpolasyonla. Hedef: **%20'nin epey altında hata** (%10 hedeflenmeli ki marj kalsın). Ölçüm devresi, sisteme bağlandığında izolasyonu 1 MΩ altına düşürmemeli (K25) — devre empedansı tasarımı buna göre.

**Eşik:** 150 V paket için kural alt limiti 15 kΩ, ama şartname 100 kΩ'a çıkarılmasını öneriyor. **100 kΩ seçilmeli** — hem tavsiyeye uyulur hem güvenlik artar.

**AKS haberleşmesi izole olmalı** (B3 Tablo 10'da "AKS ile haberleşme izole şekilde gerçekleştirilmiş midir?" diye soruluyor) → izoleli CAN alıcı-verici veya dijital izolatör.

## 5.6 Yerleşik Şarj Birimi (YŞB)

Yazılım açısından iki iş: **BYS komut sadakati** ve **kalp atışı güvenliği**.

```
BYS ──(CAN 0x110 @100ms)──> YŞB
      { sarj_izni, hedef_V, hedef_I, kalp_atisi_sayaci }

YŞB tarafı mantığı:
  her 100 ms:
     if (now − son_gecerli_mesaj) > 1000 ms:        # K21
         cikis_akimi = 0
         role_ac()
         durum = HABERLESME_KAYBI
     else:
         akim_hedefi = min(hedef_I, kendi_donanim_limiti)
         CC/CV algoritması uygula
```

- Şarj başlat/bitir/akım miktarı kararı **yalnızca BYS'de**. YŞB'nin kendi başına şarja başlaması mimari hatadır.
- Şarj algoritması: CC-CV (sabit akım → sabit gerilim → akım eşiğinde kes) + sıcaklık penceresi (0–45 °C dışında şarj yok)
- **Fiziksel kablo çekme testi** yapılacak: şarj sırasında CAN kablosu çekilir, akım 1 s içinde sıfırlanmalı `[R-A11]`
- Şarj fişi algılama **çift kanallı** (iki bağımsız sinyal) — tek kanal arızası hareketle sonuçlanmamalı `[R-A10, K22]`

## 5.7 HMI — Sürücü Ekranı

### 5.7.1 Teknoloji `[K-13]`

| Seçenek | Artı | Eksi |
|---|---|---|
| **MCU + TFT + LVGL** (ör. STM32 + 4,3″ SPI/RGB panel) | Tam kontrol, özgün, raporda güçlü | Geliştirme eforu yüksek |
| Akıllı ekran modülü (Nextion / 4D Systems) | Çok hızlı geliştirme, sürükle-bırak arayüz | Kapalı ekosistem, "hazır ürün" algısı |
| Segment LCD + LED + buzzer | En basit, en dayanıklı | Zengin bilgi gösterilemez, teşhis menüsü yok |

**Öneri:** LVGL. Hem `[R-A5]`'i (laptopsuz teşhis/mod değiştirme) hem `[R-A16]`'yı (fonksiyon gösterimi) çözer.

> **`[A-6]` Dikkat:** Akıllı ekran modülleri kendi MCU'sunu içerir; bu "tek kart bilgisayar" sayılmaz ama teknik kontrolde soru gelebilir. LVGL'li kendi kartımız bu tartışmayı tamamen ortadan kaldırır.

### 5.7.2 Ekran düzeni

**Sürüş ekranı (varsayılan):**
```
┌──────────────────────────────────────────────┐
│           4 2  km/h            ● LINK        │  ← hız: en büyük öğe (K34)
│                                              │
│  TUR 2/3        KALAN  14:32                 │  ← [R-B4]
│  ────────────────────────────────────────    │
│  SoC  68%   ████████░░     Wh  1240          │
│  V    128.4 V     I   -12.3 A    P  1.6 kW   │
│  T_bat  34°C (max, S3)   T_mot  52°C         │
│  R_iso  850 kΩ              MOD: NORMAL      │
└──────────────────────────────────────────────┘
```

**Diğer sayfalar** (fiziksel buton/enkoder ile gezinme — **laptop gerekmez** `[R-A5]`):

| Sayfa | İçerik |
|---|---|
| Hücre detayı | Min/max hücre V + indeks, fark (mV), dengeleme durumu |
| Sıcaklık detayı | Her sensör ayrı ayrı, geçerlilik durumu |
| DTC / olay günlüğü | Aktif ve geçmiş hatalar, zaman damgalı |
| Haberleşme | Her düğüm için kalp atışı durumu, CAN hata sayaçları, RSSI, paket kaybı |
| Teknik kontrol modu | Demo senaryoları: dengeleme testi, sıcaklık zinciri testi, izolasyon okuması |
| Kalibrasyon | Lastik çevresi, kapasite, eşikler — **fiziksel kilit anahtarı** ile açılır |

### 5.7.3 Uyarı hiyerarşisi

| Seviye | Görsel | Sesli | Örnek |
|---|---|---|---|
| Bilgi | Mavi ikon | — | Dengeleme aktif |
| Uyarı (F1) | Sarı, yanıp sönen | Kısa bip | İzolasyon düşük, 45 km/h aşıldı |
| Ciddi (F2/F3) | Kırmızı, tam ekran şerit | Kesikli | Batarya 55 °C, APPS hatası |
| Kritik (F4) | Kırmızı tam ekran | **Sürekli ≥80 dB** | 70 °C kesme, kontaktör açıldı |

Ekran okunabilirliği: güneş altında ≥800 nit; titreşime dayanıklı montaj; sürücünün görüş alanında (K34) — **mekanik ekiple ortak yerleşim kararı**.

## 5.8 Motor Sürücüsü `[K-14]`

Rapor puanlamasında **en yüksek başlık (400 puan)**. İki yol:

| Yol | Artı | Eksi |
|---|---|---|
| **Hazır ürün** (Kelly KLS-S sınıfı, CAN'li) | Hızlı, güvenilir, korumalar hazır, kutulu (kural gereği zorunlu) | Rapor puanında zayıf, protokol kapalı/sınırlı, alan zayıflatma yok |
| **Özgün tasarım** (STM32G4 + FOC + kapı sürücü + güç katı) | En yüksek puan, tam kontrol, rejen stratejisi serbest | Yüksek risk, EMC zor, uzun geliştirme, güvenlik riski |
| **Karma** | Yıl-1 hazır, Yıl-2 özgün | Gerçekçi ve önerilen |

**Yazılımı ilgilendiren gereksinimler** (hangi yol seçilirse seçilsin):

- CAN üzerinden **tork/akım komutu** kabul etmeli (hız komutu değil — tork kontrolü şart)
- Gerçek tork, devir, faz akımı, sıcaklık, hata kodu **geri bildirmeli**
- **Rejeneratif frenleme akımı dışarıdan sınırlanabilmeli** — BYS'nin CCL'sine göre dinamik `[R-C4]`
- Donanımsal akım limiti ayarlanabilir olmalı (5 kW savunmasının 2. katmanı)
- Kapalı muhafaza içinde olmalı, fiş konektör kullanılmalı (B3 md. 4-a,c — kutulanmamışsa diskalifiye, konnektörsüzse 1,5 sn)

> **Kelly notu:** Topluluk deneyimi "öğrenme eğrisi en düşük ama alan zayıflatma gibi özellikleri yok" diyor. **VESC** açık kaynak ve tam kontrol veriyor ama 12 V girişleri yok, ek donanım gerekiyor ve genelde daha düşük gerilim sınıfı. **Sevcon Gen4** CANopen ile olgun ama pahalı ve konfigürasyonu zahmetli. Seçim, motor tipi ve gerilimle birlikte `[K-14]`'te kapanır.

---

# 6. Yazılım Mimarisi

## 6.1 Katmanlı yapı (her düğümde aynı iskelet)

```
┌───────────────────────────────────────────────────────────┐
│ UYGULAMA KATMANI            (donanımdan bağımsız, PC'de   │
│  · Durum makineleri          derlenir ve test edilir)     │
│  · Kontrol algoritmaları                                  │
│  · SoC/enerji hesabı                                      │
│  · Teşhis mantığı                                         │
├───────────────────────────────────────────────────────────┤
│ SERVİS KATMANI                                            │
│  · Sinyal havuzu (yaş + geçerlilik damgalı)               │
│  · Zaman servisi (tek referans, ms)                       │
│  · Parametre/kalibrasyon (flash, CRC'li, çift bankalı)    │
│  · Kayıt servisi (dairesel tampon)                        │
│  · Planlayıcı / görev yönetimi                            │
│  · Watchdog & sağlık izleme                               │
├───────────────────────────────────────────────────────────┤
│ HABERLEŞME KATMANI                                        │
│  · CAN: DBC'den ÜRETİLMİŞ encode/decode                   │
│  · Telemetri çerçeveleme (CRC, seq)                       │
│  · isoSPI / UART / SPI / I2C protokolleri                 │
├───────────────────────────────────────────────────────────┤
│ DONANIM SOYUTLAMA (HAL) — portlama sınırı                 │
│  · ADC, PWM, GPIO, Timer, FDCAN, DMA, RTC, Flash          │
│  · PC'de "sahte" (mock) implementasyon mevcut             │
└───────────────────────────────────────────────────────────┘
```

**Altın kural:** Uygulama katmanında `#include "stm32f4xx_hal.h"` **geçmez**. Bu tek kural, `[R-D3]`'ü (donanım bekleme) çözen şeydir.

## 6.2 RTOS seçimi `[K-15]`

| Seçenek | Ne zaman doğru |
|---|---|
| **Bare-metal + süper döngü + zamanlayıcı kesmeleri** | Telemetri, izolasyon, ekran gibi tek görevli düğümler. En öngörülebilir, en kolay hata ayıklanır. |
| **FreeRTOS** | AKS gibi çok görevli düğümler. Kütüphane gibi davranır, bare-metal'e yakın, öğrenme eğrisi düşük, STM32CubeMX ile hazır gelir. **AKS için önerilen.** |
| **Zephyr** | Uzun vadeli, çok kartlı, CI/CD ağırlıklı projeler için güçlü (device tree, Kconfig, hazır sürücüler, entegre test). Ancak "%80 konfigürasyon %20 kod" — ilk yıl için öğrenme maliyeti yüksek. |

**Öneri:** Kritik zamanlamalı ve basit düğümlerde **bare-metal**, AKS'de **FreeRTOS**. Zephyr, ekip olgunlaştıysa Yıl-2 değerlendirmesi.

> Araştırma notu: "FreeRTOS seni 'merhaba dünya'ya daha hızlı götürür; Zephyr seni 'CI/CD'li, otomatik testli, çok kartlı üretim yazılımına' daha hızlı götürür; kesişim noktası projenin 2–3. haftası." Bizim takvimimizde ilk yıl FreeRTOS'un tarafında.

### Görev yapısı (AKS örneği)

| Görev | Periyot | Öncelik | İş |
|---|---|---|---|
| `task_safety` | 10 ms | En yüksek | Durum makinesi, hata değerlendirme, kontaktör talebi |
| `task_torque` | 10 ms | Yüksek | Pedal okuma, sınırlayıcılar, tork komutu |
| `task_can_rx` | Olay | Yüksek | CAN alım kuyruğu → sinyal havuzu |
| `task_can_tx` | 10 ms | Orta | Periyodik yayın |
| `task_energy` | 100 ms | Orta | SoC/Wh entegrasyonu, tur takibi |
| `task_hmi` | 50 ms | Düşük | Ekran güncelleme |
| `task_diag` | 500 ms | Düşük | DTC yönetimi, sağlık raporu |
| `task_idle` | — | — | Yığın (stack) yüksek su işareti izleme |

**Watchdog deseni:** Her kritik görev periyodik olarak kendi bayrağını set eder; `task_safety` hepsini kontrol edip donanım watchdog'unu besler. Bir görev takılırsa watchdog reset atar → `[R-A6]` için güvenli davranış.

## 6.3 Dil ve kodlama standardı

| Konu | Karar |
|---|---|
| Dil | **C (C11)** gömülü tarafta; C++ yalnızca gerekçelendirilerek |
| Standart | **MISRA C:2012 alt kümesi** — "tam uyum" değil, seçilmiş ~40 kural; sapmalar yorumla gerekçelendirilir |
| Bellek | **Dinamik tahsis yok** (malloc/free yasak). Her şey statik veya havuzdan. |
| Kesme | Kesme içinde uzun iş yok; sadece kuyruk besleme |
| Kayan nokta | Kritik yolda kaçın; FPU varsa kullan ama determinizmi ölç |
| Tam sayı | Sabit noktalı ölçekleme tercih edilir (`int32_t` + ölçek faktörü) |
| Statik analiz | `cppcheck` + `clang-tidy` CI'da zorunlu; uyarı = hata |
| Derleyici | `-Wall -Wextra -Werror -Wconversion` |
| Biçim | `clang-format` (tek `.clang-format` dosyası, CI'da kontrol) |
| Dokümantasyon | Doxygen yorumları; blok şemalar rapora doğrudan gidecek `[R-A20]` |

## 6.4 DBC merkezli kod üretimi

```
common/vehicle.dbc          ← TEK DOĞRU KAYNAK
      │
      ├─ cantools → C encode/decode  →  firmware/*/generated/
      ├─ cantools → Python sınıfları →  ground_station/, tools/
      └─ dbc_lint.py (CI)            →  ID çakışması, periyot,
                                        ölçek/ofset, yük hesabı kontrolü
```

Avantaj: AKS, BYS, telemetri ve yer istasyonu **aynı** tanımı kullanır. "Ben 0,1 V ölçekle gönderiyordum, sen 1 V bekliyordun" sınıfı hatalar tamamen ortadan kalkar. Bu, entegrasyon haftasında en çok zaman yiyen hata sınıfıdır.

## 6.5 Depo yapısı

```
elektrikli_arac/
├── docs/
│   ├── before_sartname_teknofest_site/   # şartname PDF'leri
│   ├── sartname_metin/                   # pdftotext çıktıları (sürüm farkı için)
│   ├── yazilim_mimari_plani.md/.pdf      # bu doküman
│   ├── yazilim_risk_analizi.pdf
│   ├── icd_arayuz_kontrol.md             # EE ↔ YZ ↔ MEK arayüz sözleşmesi
│   ├── izlenebilirlik_matrisi.md         # kural ↔ tasarım ↔ test
│   └── soru_cevap_gruplar.md             # Google Groups resmî cevapları
├── common/
│   ├── vehicle.dbc
│   ├── protocol/          # telemetri çerçeve tanımı (C + Python paylaşımlı)
│   └── lib/               # crc, ring buffer, filtre, pid, sabit nokta
├── firmware/
│   ├── vcu/    bms/    telemetry/    imd/    hmi/
│   └── common_hal/       # port katmanı + PC mock
├── ground_station/        # Python + PySide6
├── tools/
│   ├── csv_validator.py           # [R-A2]
│   ├── log_replay.py              # kayıttan arayüzü besle
│   ├── can_simulator.py           # sahte BYS/motor sürücüsü
│   ├── link_budget.py             # radyo hesabı
│   ├── sartname_diff.py           # yeni sürüm farkı   [R-D1]
│   └── hil/                       # HIL senaryoları
├── sim/                   # araç modeli + pist + strateji
├── hardware/              # KiCad (EE ekibiyle ortak)
└── .github/workflows/     # CI
```

## 6.6 Test stratejisi

| Seviye | Ne test edilir | Araç | Nerede koşar |
|---|---|---|---|
| **Birim** | Durum makinesi geçişleri, SoC hesabı, sınırlayıcılar, CRC, CSV biçimi | Unity/Ceedling veya GoogleTest | PC, her commit'te |
| **Model (MIL/SIL)** | Kontrol algoritması davranışı | Python/Simulink + C çekirdeği | PC, her PR'da |
| **Entegrasyon** | CAN mesaj alışverişi, kalp atışı zaman aşımları | `can_simulator.py` + gerçek kart | Tezgâh |
| **HIL** | Tam araç senaryoları | HIL tezgâhı | Tezgâh, gecelik |
| **Kabul** | Teknik kontrol senaryoları birebir | Gerçek araç | Saha |

### Zorunlu kabul testleri (teknik kontrolün aynası)

| Test | Tekrar | Kabul kriteri | Risk |
|---|---|---|---|
| Soğuk açılış | **50×** | Hepsinde sağlıklı ayağa kalkma, kalibrasyon korunmuş | `[R-A6]` |
| Bağlantı kopar-bekle-bağlan | **≥5×** | Merkez kaydı devam ediyor, araç kesinti kaydı doğru | `[R-A1]` |
| Acil durdurma (kayıt sırasında) | **20×** | CSV bozulmamış, son satır tam | `[R-A4]` |
| Dinamik sürüş manevrası | **≥10×, 5 ardışık başarı** | Araç hiç durmadı, geri gitti | `[R-A15]` |
| Sıcaklık zinciri (gerçek ısıtma) | 3× | 55 °C uyarı, 70 °C kesme, ≥80 dB @2 m | `[R-A8]` |
| İzolasyon test dirençleri | 3 değer × 3× | 50k/200k/1M, hata < %10 | `[R-A12]` |
| Şarj CAN kablosu çekme | 5× | ≤1 s'de akım sıfır, kontaktör açık | `[R-A11]` |
| S1/S2 matrisi | Tam matris | Şarj/sürüş/hata durumlarında doğru konumlar | `[R-A10]` |
| Güç sınırı (kalkış, kasis sonrası) | 10× | Anlık güç < 4,7 kW | `[R-A7]` |
| Hız kalibrasyon | GPS ile | 3 kaynak arası fark ≤ %2 | `[R-A19]` |
| CSV biçim doğrulama | Her sürüş | Doğrulayıcı 0 hata | `[R-A2]` |
| APPS makullük | 20× | Fark >%10 → 100 ms'de tork 0 | `[R-C3]` |

## 6.7 CI/CD

```yaml
# .github/workflows/ci.yml — kavramsal
on: [push, pull_request]
jobs:
  build:      # tüm firmware hedefleri (arm-none-eabi-gcc), -Werror
  test:       # PC'de birim testler + kapsama raporu
  static:     # cppcheck, clang-tidy, clang-format --dry-run
  dbc:        # DBC lint: ID çakışması, yük hesabı, ölçek tutarlılığı
  csv:        # altın dosya (golden file) testi: CSV biçimi  [R-A2]
  sim:        # araç modeli regresyon testi (tur süresi/enerji sapması)
  package:    # yer istasyonu exe (PyInstaller) + firmware .bin artefaktı
```

**Sürüm politikası:**

- `main` her zaman çalışır durumda; geliştirme dal (branch) + PR ile
- Her video/teknik kontrol öncesi **etiketli sürüm** (`v1.2.0-teknik-onay`)
- **Code freeze:** kontrolden 72 saat önce; sonrasında yalnızca ekip oyuyla kritik düzeltme `[R-A5]`
- Her etiketle birlikte: firmware .bin'leri, CRC'leri, yer istasyonu exe'si, test raporu, yapılandırma dökümü arşivlenir

---

# 7. Modelleme, Simülasyon ve Strateji Yazılımı

> **Bu bölüm, "donanım belli değil" durumunun cevabıdır.** Yazılım ekibi, donanım seçimini *bekleyen* değil, *yönlendiren* taraf olur.

## 7.1 Boyuna dinamik modeli

```
m·dv/dt = F_tahrik − F_yuvarlanma − F_aerodinamik − F_eğim − F_fren

F_tahrik       = (T_motor · i_dişli · η_aktarma) / r_teker
F_yuvarlanma   = C_rr · m · g · cos(θ)
F_aerodinamik  = ½ · ρ · C_d · A · v²
F_eğim         = m · g · sin(θ)          ← pist eğim profilinden (B1 Şekil 4)

Elektriksel taraf:
P_batarya = (T_motor·ω)/(η_motor(T,ω)·η_sürücü) + P_yardımcı
V_bara    = V_ocv(SoC) − I · R_iç(SoC, T)
```

**Model girdileri (mekanik/EE ekibinden gelecek):** kütle (sürücü + 75 kg yolcu dâhil), C_rr (lastik), C_d·A (kabuk), dişli oranı, teker yarıçapı, motor verim haritası, batarya iç direnci.

**Model çıktıları (mekanik/EE ekibine gidecek):**

| Çıktı | Kimi bağlar |
|---|---|
| Gerekli tepe tork ve süreğen güç | Motor seçimi |
| Optimum dişli/redüksiyon oranı | Aktarma tasarımı |
| 3 tur için gereken enerji (Wh) + %30 marj | Batarya kapasitesi, hücre sayısı |
| Tepe akım profili | Kablo kesiti, sigorta, kontaktör, BYS akım sensörü aralığı |
| Batarya ısı üretimi (I²R) | Soğutma tasarımı |
| Tur süresi–enerji Pareto eğrisi | Yarış stratejisi |
| Rejen ile geri kazanılabilir enerji | Rejen stratejisi, BYS CCL tasarımı |

## 7.2 Pist modeli

TÜBİTAK Gebze pisti: **1370 m**, 9 viraj (3 sağ / 6 sol), **saat yönünün tersi**, kasis ve zemin farklılıkları var, eğim profili şartnamede verilmiş. GPS koordinatları talep üzerine alınabilir (B1 4.1.1-e).

- Pist **segmentlere** bölünür: düz / viraj (yarıçap → maksimum viraj hızı) / kasis / eğim
- Her segment için hız tavanı: `v_max = min(v_viraj, v_kasis, 50 km/h)`
- 3 tur = **4110 m**, 20 dakika sınırı → ortalama en az **12,3 km/h** gerekiyor (rahat), ama sıralama süre bazlı olduğu için hedef mümkün olan en yüksek ortalama hız

## 7.3 Strateji optimizasyonu

```
Amaç:    min(toplam süre)
Kısıtlar:
   · P_elektriksel(t) ≤ 5000 W        (kural, hedef 4500 W)
   · Σ E_tüketilen ≤ E_kullanılabilir  (batarya)
   · v(s) ≤ v_max(s)                  (viraj/kasis/kural)
   · T_batarya(t) ≤ 55 °C             (derate başlamasın)
   · toplam süre ≤ 20 dk
```

Yöntem seçenekleri `[K-16]`:

| Yöntem | Araç | Not |
|---|---|---|
| Kural tabanlı (segment başına sabit hız hedefi) | Python | Basit, açıklaması kolay, ilk sürüm için yeterli |
| Dinamik programlama (mesafe ızgarası üzerinde) | Python/NumPy | Kesin optimum, offline hesaplanır |
| Optimal kontrol (doğrudan kolokasyon) | CasADi / MATLAB | En güçlü, en karmaşık |
| Veri güdümlü (geçmiş turlardan öğrenme) | pandas + regresyon | Saha verisi biriktikçe |

**Çıktı = sürücüye gösterilen hedef hız profili.** Ekranda "şu an 38 km/h olmalısın, 41 gidiyorsun" tipi bir gösterge. Bu **araçta** hesaplanır (önceden yüklenmiş tablo + GPS konumu), merkezden komut gelmez — K2 ile tam uyumlu.

> Shell Eco-marathon'da kazanan takımların yaptığı tam olarak budur: "tura özel gaz haritaları ve hız profilleri sürücüye öngörü kazandırır, canlı telemetri taktiği düzeltir." Bizde sıralama süre bazlı olduğu için amaç fonksiyonu değişir ama yöntem aynıdır.

## 7.4 Rejeneratif frenleme stratejisi `[R-C4]`

```
Rejen tork limiti = min(
    motor_rejen_kapasitesi(ω),
    (BYS_CCL × V_paket) / ω / η,          ← BYS'den CAN ile dinamik gelir
    SoC_tavanı_limiti,                     ← SoC > %90 ise rejen kıs
    sıcaklık_limiti,                       ← T < 5 °C veya T > 45 °C ise kıs
    yol_tutuş_limiti                       ← ön/arka dağılımı (mekanik)
)
```

**`[R-C5]` Kritik kural etkileşimi:** Fren lambası **mekanik NK anahtarla** sürülür (K31). Rejen, gaz bırakıldığında devreye girer ve fren lambasını yakmaz — bu **kurala uygundur** ve yazılım fren lambası devresine hiçbir şekilde karışmaz. Rejen seviyesi yüksekse gaz bırakınca güçlü yavaşlama olur; bunu fren lambasıyla ilişkilendirme girişimi kural ihlalidir.

## 7.5 Dijital ikiz ve veri döngüsü

```
Simülasyon  ──tahmin──>  Saha sürüşü  ──telemetri/log──>  Analiz
     ▲                                                       │
     └───────────── model parametrelerini güncelle ──────────┘
```

Her test sürüşü sonrası: ölçülen tur süresi/enerji ile model tahmini karşılaştırılır; C_rr, C_d·A, verim haritası güncellenir. Bir ay içinde model gerçeğe yakınsar ve strateji güvenilir olur. `tools/log_replay.py` bu döngünün motorudur.

---

# 8. Geliştirme Altyapısı

## 8.1 HIL tezgâhı ("masa üstü araç") `[R-D3]`

> İlk günden kurulur. Araç olmadan araç yazılımı geliştirmenin tek yolu budur.

```
┌──────────────── HIL TEZGÂHI ────────────────────────────────────┐
│                                                                 │
│  ┌────────────────┐    CAN     ┌──────────────┐                 │
│  │ SİMÜLATÖR MCU  │◄──────────►│ GERÇEK AKS   │                 │
│  │                │            │  KARTI       │                 │
│  │ · sahte BYS    │            └──────┬───────┘                 │
│  │ · sahte motor  │                   │ SPI/UART                │
│  │   sürücüsü     │            ┌──────┴───────┐                 │
│  │ · sahte YŞB    │            │ GERÇEK EKRAN │                 │
│  │ · sahte IMD    │            └──────────────┘                 │
│  └───────┬────────┘                                             │
│          │ USB                ┌───────────────────────────────┐ │
│  ┌───────┴────────┐           │ FİZİKSEL GİRİŞ PANELİ         │ │
│  │ PC: araç modeli│           │ · gerçek gaz pedalı (2 kanal) │ │
│  │ (Python/Simulink)          │ · fren anahtarı               │ │
│  │ + senaryo koşucu│          │ · şarj fişi simülatörü        │ │
│  └────────────────┘           │ · acil stop butonu            │ │
│                               │ · geri vites anahtarı         │ │
│  ┌──────────────────────────┐ └───────────────────────────────┘ │
│  │ TEST YÜKLERİ             │                                   │
│  │ · direnç bankı 50k/200k/1M (izolasyon testi — kontrolün aynısı)│
│  │ · ısıtılabilir NTC (sıcaklık zinciri testi)                  │ │
│  │ · küçük test paketi veya programlanabilir güç kaynağı        │ │
│  └──────────────────────────┘                                   │
└─────────────────────────────────────────────────────────────────┘
```

**Senaryo koşucu** (gecelik CI): 50 soğuk açılış, 100 link kopması, 20 acil durdurma, tam S1/S2 matrisi, tüm hata enjeksiyonları — otomatik, rapor üretir.

**Maliyet:** Bir STM32 Nucleo (simülatör) + bir CAN alıcı-verici seti + pedal + anahtarlar + dirençler. Araç bütçesinin yanında ihmal edilebilir; getirisi entegrasyon haftasını kurtarmak.

## 8.2 Şartname sürüm takibi `[R-D1]`

Şartnameler yarış dönemi içinde birden fazla kez güncelleniyor (VERSİYONLAR tablolarından görülüyor). Kaçırılan bir güncelleme tasarımı geçersiz kılar.

**Prosedür:**

1. **Tek sorumlu kişi** atanır (yedeği ile birlikte)
2. Her indirilen PDF `docs/before_sartname_teknofest_site/` altına **sürüm etiketiyle** konur
3. `tools/sartname_diff.py` çalıştırılır:
   ```bash
   pdftotext -layout yeni.pdf yeni.txt && diff -u eski.txt yeni.txt > fark.diff
   ```
   Metin çıktıları depoda tutulduğu için `git diff` doğrudan farkı gösterir — bu basit numara, elle karşılaştırmadan kat kat güvenilirdir.
4. Her güncelleme için **1 sayfalık etki analizi notu**: hangi maddeler değişti, hangi tasarım kararları etkilendi, hangi testler tekrarlanacak
5. T3KYS e-postaları ve Google Groups aynı kişi tarafından takip edilir; resmî cevaplar `docs/soru_cevap_gruplar.md`'ye tarih ve soru numarasıyla işlenir

## 8.3 İzlenebilirlik matrisi `[R-A16]`

| Kural maddesi | Gereksinim | Tasarım öğesi | Test kaydı | Rapor bölümü | Durum |
|:--------|:-----------|:--------------------|:--------|:-----|:---|
| B3 9.2-d | Kesinti ≤60 s | Çift yol + reconnect | `TC-TLM-004` video | 9.2 | ☐ |
| B3 6-e-iii | 70 °C'de kesme | BYS eşik + termik yedek | `TC-BMS-011` video | 6.3 | ☐ |
| … | … | … | … | … | … |

Bu tablo iki iş yapar: (1) raporda beyan edilen her fonksiyonun sahada gösterilebilir olmasını garanti eder, (2) teknik kontrol öncesi eksik kalan hiçbir şey olmadığını kanıtlar. Rapor yazarken doğrudan kaynak olur.

---

# 9. Elektrik-Elektronik Arayüz Planı

> Bu bölüm, yazılım ile EE ekibi arasındaki **sözleşmedir**. `docs/icd_arayuz_kontrol.md` olarak ayrı ve canlı tutulur.

## 9.1 Enerji alanları ve yazılımın dokunduğu noktalar

```
┌──── HV ALANI (≤150 V) ────────────────────────────────────────┐
│ Batarya paketi ─ Servis kesici ─ Sigorta (V×I≤5kW) ─ S1/S2    │
│   ─ Preşarj devresi ─ Motor sürücüsü ─ YŞB                    │
│                                                               │
│ Yazılım buraya SADECE şunlarla dokunur:                       │
│   · İzole ölçüm (AFE, izole gerilim/akım sensörü)             │
│   · İzole haberleşme (isoSPI, izoleli CAN)                    │
│   · Kontaktör bobin sürüşü (LV tarafından, izole)             │
└───────────────────────────────────────────────────────────────┘
                              │ izole DC-DC
┌──── LV ALANI (12 V / 5 V / 3,3 V) ────────────────────────────┐
│ AKS · BYS · Telemetri · İzolasyon · Ekran · Sensörler         │
│ Aydınlatma · Korna · Flaşör · Fanlar                          │
└───────────────────────────────────────────────────────────────┘
```

**Kritik kısıt `[R-A4]` / K27:** Acil durdurma butonu **BYS ve AKS dâhil** tüm enerji tüketen birimlerin enerjisini keser. Yani LV besleme acil devre kesicinin **çıkışından** alınmalıdır. Bunun sonucu: temiz kapanma imkânı yoktur → hold-up kondansatörü ve satır bazlı flush zorunludur.

**Harici batarya yasağı:** Bölüm 2 EK 1'de "Harici batarya beslemesi var → (Batarya kapasitesi) sn" cezası var. Yani LV, ana paketten izole DC-DC ile alınmalıdır; ayrı bir 12 V akü cezalıdır. (Kamera **istisna**: dâhili bataryası kullanılabilir, harici güç **yasak** — K35.)

## 9.2 Sinyal listesi (ilk taslak — ICD'de detaylanacak)

| # | Sinyal | Tip | Kaynak → Hedef | Not |
|:--|:-------------------|:-----------|:-----------------|:---------------------|
| 1 | Gaz pedalı kanal A | Analog 0–5 V | Pedal → AKS | Çift kanal, ters eğimli olması tercih edilir |
| 2 | Gaz pedalı kanal B | Analog 0–5 V | Pedal → AKS | Makullük karşılaştırması |
| 3 | Fren anahtarı (yazılım) | Dijital | Pedal → AKS | Fren lambası devresinden **bağımsız** kontak |
| 4 | Fren lambası | — | Mekanik NK → lamba | **Yazılım yok** (K31) |
| 5 | Tekerlek hız darbesi | Dijital/Frekans | Hall → AKS | ≥24 darbe/tur |
| 6 | Motor konum/devir | CAN veya Hall | Sürücü → AKS | Çapraz doğrulama |
| 7 | Hücre gerilimleri | isoSPI | AFE → BYS | Gerilim bölücü yasak (K17) |
| 8 | Paket akımı | Analog/dijital | Hall sensör → BYS | Çift aralık önerilir |
| 9 | Paket gerilimi | İzole analog | → BYS | 150 V alarm |
| 10 | Sıcaklık ×N | Analog NTC | Paket → BYS | ≥2 yerleşik + 1 harici (K14) |
| 11 | S1 kontaktör kontrolü | Dijital (yüksek akım sürücü) | BYS → kontaktör | Fail-safe NO |
| 12 | S2 kontaktör kontrolü | Dijital | BYS → kontaktör | Karşılıklı kilit |
| 13 | Preşarj rölesi | Dijital | BYS → röle | |
| 14 | Kontaktör geri besleme | Dijital | Yardımcı kontak → BYS | Yapışma (weld) tespiti |
| 15 | Şarj fişi algılama A/B | Dijital ×2 | Soket → AKS/BYS | Çift kanal (K22) |
| 16 | Flaşör/buzzer tetikleme | Dijital | BYS → sürücü devre | + elektriksel doğrudan bağlantı (K15) |
| 17 | İzolasyon ölçüm röleleri | Dijital | IMD MCU → röleler | |
| 18 | İzolasyon uyarı çıkışı | Dijital | IMD → buzzer | ≥80 dB @2 m |
| 19 | Geri vites anahtarı | Dijital | Panel → AKS | Fiziksel anahtar |
| 20 | Sürüş modu anahtarı | Dijital | Panel → AKS | Laptopsuz mod geçişi `[R-A5]` |
| 21 | Kalibrasyon kilidi | Dijital | Anahtar → AKS | Kalibrasyon menüsünü açar |
| 22 | Fan PWM | PWM | BYS → fan | Sıcaklığa bağlı |
| 23 | Far / korna | Dijital | Panel → röle | Kural gereği butonla |
| 24 | CAN_H / CAN_L | Diferansiyel | Omurga | STP, 120 Ω ×2 |
| 25 | GPS UART | UART | GPS → Telemetri | Tur + hız doğrulama |
| 26 | RF modülü | SPI | → Telemetri | |
| 27 | SD kart | SPI/SDIO | → Telemetri | Kesinti kaydı |

## 9.3 Güç bütçesi (taslak)

| Birim | Tipik | Tepe | Not |
|---|---|---|---|
| AKS | ~0,5 W | 1 W | |
| BYS (master + AFE'ler) | ~1,5 W | 3 W | Dengeleme sırasında tepe |
| Telemetri (RF TX dâhil) | ~1 W | 2 W | TX anında tepe |
| İzolasyon izleme | ~0,3 W | 0,5 W | |
| Ekran (arka aydınlatma) | ~2 W | 4 W | Güneş altında tam parlaklık |
| Sensörler | ~1 W | 1,5 W | |
| Fanlar | ~5 W | 15 W | Sıcaklığa bağlı |
| Aydınlatma + korna | ~10 W | 40 W | Korna anlık |
| **Toplam (sürüş)** | **~20 W** | **~65 W** | |

20 W × 20 dk ≈ **6,7 Wh** yardımcı tüketim. Toplam enerji bütçesinde küçük ama ihmal edilmemeli. **DC-DC dönüştürücü ≥100 W ve izole** seçilmeli.

## 9.4 EMC ve topraklama `[R-C1]`

| Konu | Kural |
|---|---|
| CAN kablolama | Burgulu çift + ekran; ekran **tek uçtan** şaseye |
| Güç/sinyal ayrımı | ≥20 cm mesafe; zorunlu kesişmeler **dik açıyla** |
| Motor faz kabloları | Burgulu veya ekranlı; sürücüye en kısa yol |
| LV topraklama | Yıldız topoloji, tek nokta şase bağlantısı |
| HV–şase | **Galvanik izole** (izolasyon izleme bunu ölçüyor) |
| Kontaktör bobinleri | Serbest dönüş diyotu (flyback) + snubber |
| ADC girişleri | RC filtre + TVS koruma |
| Anahtarlamalı yükler | Ayrı besleme hattı, yerel bypass kondansatörleri |
| Konnektörler | Otomotiv sınıfı, kilitli, titreşim dayanımlı (Deutsch DT / TE Superseal sınıfı) |
| Koruma sınıfı | **≥IP44 zorunlu**, IP55 tavsiye (B2 md. 4-d) |
| HV kablo kesiti | Taşınan RMS akım ≤ 5 × kesit(mm²); sigorta ≤ 7 × kesit (B2 4-g,k) |

**Test:** Motor tam yükte çalışırken CAN hata sayaçları izlenir. TEC/REC artıyorsa kablolama/terminasyon/ekranlama sorunu var demektir — sahada "bazen çalışıyor" hatası buradan çıkar.

---

# 10. Donanım Seçim Karar Çerçevesi

> Hiçbir seçim burada kapanmıyor. Aşağıdakiler **aday kümeleri** ve **karar kriterleridir.**

## 10.1 MCU seçimi `[K-17]`

| Kriter | Ağırlık | Neden |
|---|---|---|
| **CAN çevre birimi** (tercihen FDCAN, ≥2 kanal AKS'de) | Kritik | Omurga |
| ADC sayısı/çözünürlük (≥12 bit, ≥10 kanal) | Yüksek | Pedal, sıcaklık, gerilim |
| Timer/PWM yeterliliği | Yüksek | Fan, buzzer, enkoder arayüzü |
| Flash/RAM (≥256 KB / ≥64 KB) | Orta | LVGL varsa ≥512 KB / ≥128 KB |
| **Tedarik edilebilirlik ve stok** | **Kritik** | Bulunamayan çip proje durdurur |
| Ekip deneyimi + Türkçe/İngilizce kaynak | Yüksek | Öğrenme süresi |
| Araç sıcaklık sınıfı (−40…+85 °C) | Orta | Yaz koşulları |
| Geliştirme kartı erişilebilirliği | Yüksek | Paralel çalışma |

**Aday kümesi:**

| Aile | Güçlü yanı | Nerede |
|---|---|---|
| **STM32G4** | Motor kontrolü için tasarlanmış, FDCAN, hızlı ADC, matematik hızlandırıcı | Motor sürücüsü, AKS |
| **STM32F4** | En yaygın, en çok kaynak, ucuz kartlar | AKS, BYS, telemetri |
| **STM32F7 / H7** | Yüksek performans, LVGL için rahat | Ekran, AKS+ekran birleşikse |
| **STM32L4** | Düşük güç | Telemetri (gerekirse) |
| **ESP32-S3** | Wi-Fi/BLE (araçta kapatılır), ucuz, hızlı prototip | Yer istasyonu tabanı, HIL simülatörü |
| **RP2350** | Ucuz, PIO esnekliği | Yardımcı düğümler |

**Öneri:** Tek aile seçilsin (**STM32**), kart tasarımları ortaklaşsın. Farklı düğümlerde aynı ailenin farklı üyeleri kullanılabilir ama HAL ve araç zinciri tek kalır.

> **Kritik uyarı:** ESP32'yi araç içinde kullanırken Wi-Fi/BLE **derleme zamanında devre dışı** bırakılmalı ve raporda açıkça belirtilmeli; aksi hâlde "modem/mobil cihaz" tartışması açılabilir `[R-A13]`. RF telemetri için ayrı, amaca özel modül tercih edilmesi bu tartışmayı tamamen kapatır.

## 10.2 Kart stratejisi `[K-18]`

| Aşama | Yaklaşım | Süre |
|---|---|---|
| **Faz 0 — Prototip** | Nucleo/Discovery + breakout + breadboard/perfboard | Hafta 1–6 |
| **Faz 1 — Ara kart** | Nucleo + özel taşıyıcı kart (konnektör, koruma, alıcı-verici) | Hafta 6–14 |
| **Faz 2 — Nihai kart** | Tam özgün PCB, otomotiv konnektör, kutulu | Hafta 14+ |

**Neden aşamalı:** Faz 1, teknik kontrole girilebilecek kadar sağlam olmalı; Faz 2'ye yetişememe riskine karşı Faz 1 **her zaman çalışır durumda tutulur**. Bu, tek noktadan çökmeyi önleyen en pratik tedbirdir.

PCB araçları: **KiCad 9** (ücretsiz, açık kaynak, ekip lisans sorunu yok). Üretim: JLCPCB/PCBWay sınıfı — kargo süresi takvime yazılmalı (2–3 hafta pay).

## 10.3 Diğer bileşen kararları

| Bileşen | Karar kapısı | Kriterler |
|---|---|---|
| Hücre kimyası ve formatı | `[K-6]` | Enerji yoğunluğu, güvenlik, SoC kolaylığı, tedarik, maliyet, 150 V sınırı |
| BYS AFE | `[K-5]` | Hücre sayısı/kanal, isoSPI, dengeleme akımı, teşhis, tedarik |
| Akım sensörü | `[K-19]` | Aralık, doğruluk (SoC'yi bu belirler), bant genişliği, izolasyon |
| Motor + sürücü | `[K-14]` | Simülasyon çıktısı (tork/güç), CAN protokolü açıklığı, rejen kontrolü, kutulu olması |
| Radyo modülü | `[K-7]` | Menzil, TR bant uygunluğu, tedarik, kütüphane olgunluğu |
| Ekran | `[K-13]` | Parlaklık, boyut, arayüz, titreşim dayanımı |
| Konnektörler | `[K-20]` | IP sınıfı, akım, kilit, tedarik — **erken karar**, harness tasarımını bağlar |
| Kontaktör | `[K-21]` | DC kesme kapasitesi, bobin gücü, yardımcı kontak (geri besleme için) |

---

# 11. Doğrulama ve Teknik Kontrol Hazırlığı

## 11.1 Aşama kapıları (2026 takvimine göre; 2027'de tarihler kayacak)

| Aşama | 2026 tarihi | Yazılımın hazır olması gerekenler |
|---|---|---|
| Başvuru | 23.03 | — |
| **Alt Sistem Kontrol Videosu** | 03.05 | Araç mimarisi blok şeması, kontrol ve yazılım altyapısı anlatımı, BYS tanıtımı. Araç **nihai olmak zorunda değil** (B2 10.1-c) |
| **Teknik Tasarım Raporu** | 12.05 | Tüm tablolar (Tablo 6, 8, 9, 10, 11), algoritma açıklamaları, blok şemalar, ekran görüntüleri, kayıt dosyası görüntüsü |
| **Teknik Onay Videoları** (3 adet) | 07.08 | **Araç nihai formda.** Dinamik sürüş + fren testi + teknik onay. Telemetri ve AKS çalışır durumda |
| Yarış haftası | Ağu–Eyl | Teknik kontrol ×3 hak, code freeze, saha ölçümleri tamam |

**`[R-D2]` İç takvim kuralı:** Teknik Onay videosu tarihinden **6 hafta geriye** çalışılır. Telemetri ilk bitirilen modüldür.

## 11.2 Video aşamaları için yazılım kontrol listesi

**Alt Sistem Kontrol Videosu (≤7 dk, kesintisiz, post-prodüksiyon yasak):**

- [ ] Araç mimarisi blok diyagramı — **takım tarafından çizilmiş** `[R-A20]`
- [ ] Kontrol ve yazılım altyapısı: AKS, veri izleme, güvenlik yazılımı, haberleşme altyapısı
- [ ] BYS: hücre yapısı, koruma sistemleri, sıcaklık sensörleri
- [ ] Her alt sistemi sorumlu üye anlatıyor
- [ ] Video kesintisiz — **prova şart**, tek çekimde 7 dakika anlatmak sanıldığından zor

**Teknik Onay Videosu — Tablo 2'deki tüm maddeler:**

- [ ] Acil durdurma düğmesi gösterimi (konum, erişilebilirlik, montaj bütünlüğü)
- [ ] Aşırı akım devre kesici
- [ ] BYS sıcaklık sensörlerinin varlığı
- [ ] Motor sürücüsünün **kutulanmış** olması
- [ ] Stop lambaları ve farların **çalışır** gösterimi
- [ ] Fonksiyonel doğrulama — "var" demek yetmez, çalıştığı gösterilecek

**Dinamik Sürüş Testi Videosu:** 25 m test alanı, manevra, **geri gidiş**. `[R-A15]` — ≥10 tekrar prova, 5 ardışık başarı hedefi.

## 11.3 Yarış haftası kontrol listesi (yazılım)

**Her sabah:**
- [ ] Kamera şarjı, hafıza kartı boş, **tarih-saat doğru** `[R-A17]`
- [ ] Yer istasyonu açıldı, doğru COM portu, taban istasyon bağlı
- [ ] Yeni oturum → yeni dosya doğrulandı
- [ ] Araç açılışı → 3 CAN düğümü de kalp atışı veriyor
- [ ] Hız kalibrasyonu son değerlerle
- [ ] Firmware sürümü = etiketli sürüm (git hash ekranda)

**Yarış öncesi:**
- [ ] Kamera kaydı başlatıldı
- [ ] Telemetri canlı, RSSI kabul edilebilir
- [ ] Tur sayacı sıfırlandı, 20 dk geri sayım hazır
- [ ] Batarya %30–60 (teknik kontrol için) / dolu (yarış için)
- [ ] **Araçta telefon yok** `[R-A13]`

**Yarış sonrası:**
- [ ] Kamera kaydı durduruldu, **iki ayrı ortama** yedeklendi `[R-A17]`
- [ ] CSV dosyası doğrulayıcıdan geçirildi
- [ ] CSV + araç kesinti kaydı yedeklendi
- [ ] Telemetri logu analiz için arşivlendi

---

# 12. Risk → Mimari Karşılık Matrisi

| Kod | Risk | Mimarideki karşılığı | Bölüm |
|:---|:----------------------|:------------------------------------------|:-----|
| **A1** | Telemetri kesintisi >60 s | Çift yol (sub-GHz + GSM), link bütçesi + saha ölçümü, otomatik reconnect, merkezde 60 s geri sayım, anten yerleşimi (kabuk malzemesi dâhil) | 5.3.1, 5.3.2, 5.4.4 |
| **A2** | Kayıt formatı uymuyor | Tek yazıcı fonksiyon, format sabitleri, otomatik doğrulayıcı, CI'da altın dosya testi, ondalık ayraç kontrolü | 5.4.3, 6.7 |
| **A3** | Kayıt üzerine yazılma | Oturum kimliği araçta üretilir, pakete gömülür; merkez değişimi görünce yeni dosya; append-only | 5.3.3, 5.4.1 |
| **A4** | Enerji kesilince kayıt bozulur | Satır bazlı fsync, hold-up kondansatörü, ön-tahsisli dairesel tampon, resmî kayıt merkezde | 5.3.5, 9.1 |
| **A5** | Kontrolde müdahale ihtiyacı | Ekran menüsü + fiziksel anahtarlarla tüm mod/teşhis; laptop gereksiz; code freeze; 3× prova | 5.7.2, 6.7 |
| **A6** | Güç kes-aç sonrası kalkmama | Donanım watchdog, düğüm bekleme zaman aşımı + güvenli mod, kalibrasyon flash'ta (CRC'li çift banka), 50× soğuk açılış testi | 6.2, 6.6 |
| **A7** | 5 kW aşımı | 3 katman: yazılım limiter (4,5 kW) + sürücü donanım limiti + sigorta; tork rampası; telemetride anlık güç | 5.1.1, 4.4.1 |
| **A8** | Sıcaklık kesme zinciri çalışmıyor | BYS eşikleri + donanımsal termik yedek + flaşör elektriksel bağlantı; gerçek ısıtmayla fonksiyonel test | 5.2.5, 4.4.1 |
| **A9** | Sıcaklık sensörü sayısı/arızası | Açık/kısa/donmuş değer teşhisi, en kötü durum varsayımı, ekranda sensör detayı, termal analize göre yerleşim | 5.2.2 |
| **A10** | S1–S2 kilitleme hatası | Merkezî durum makinesi + donanımsal karşılıklı kilit + çift kanallı fiş algılama + tam test matrisi | 4.4.2, 5.6 |
| **A11** | Şarj haberleşmesi koparken şarj sürer | ≤1 s kalp atışı zaman aşımı; şarj kararı yalnızca BYS'de; fiziksel kablo çekme testi | 5.6 |
| **A12** | İzolasyon %20 bandı tutmuyor | 3 noktalı kalibrasyon tablosu (%10 hedef), 1 MΩ yükleme sınırı, izole haberleşme, **F1/F2 sınıfı — asla F4** | 5.5 |
| **A13** | Yasak cihaz | Yalnızca MCU; RF/GSM **modülü** (hazır modem değil); ESP32'de Wi-Fi derleme zamanı kapalı; kontrol listesinde telefon yasağı | 4.2, 10.1 |
| **A14** | Tek yönlü haberleşme ihlali | Alıcı yüzey minimizasyonu (tek fonksiyon, tek yan etki), komut ayrıştırıcı yok, OTA bağımlılık olarak bile yok, kod incelemesi kuralı | 5.3.4 |
| **A15** | Dinamik testte durma/geri gidememe | Sürünme modu + hill-hold, hız sınırlı geri vites (fren+durma kilidi), 10× prova | 5.1.2 |
| **A16** | Beyan–gerçeklik uyuşmazlığı | İzlenebilirlik matrisi; her beyan için test kaydı/video; 7 ana fonksiyonun "nasıl gösterilir" tablosu | 5.1, 8.3 |
| **A17** | Kamera kaydı yok/yüklenmedi | Sabah + yarış öncesi/sonrası kontrol listeleri; iki ayrı ortama yedekleme | 11.3 |
| **A18** | Paket gerilimi >150 V | BYS üst sınır alarmı + şarj kesme eşiği, hücre sayısı × max hücre gerilimi hesabı, telemetride zorunlu izleme | 5.2.2 |
| **A19** | Hız kalibrasyonu → 50 km/h aşımı | Fiziksel roll-out ölçümü, 3 kaynak çapraz doğrulama (≤%2), 45 km/h uyarı, gösterge+telemetri tek kaynak | 5.1.3 |
| **A20** | Rapor biçim / AI kullanımı | Tüm blok şemalar takımca çizilir; 5 zorunlu tablo; benzerlik taraması; bu doküman yalnızca **iç planlama**, rapora kopyalanmaz | 0, 11.2 |
| **B1** | Hız telemetride gösterilemiyor | Paket şemasında zorunlu alan; arayüzde en büyük öğe | 5.3.3, 5.4.4 |
| **B2** | SoC hatası | Kulon sayımı + OCV düzeltmesi + sıcaklık kompanzasyonu; gerçek kapasite kalibrasyonu; Wh çapraz kontrolü | 5.2.3 |
| **B3** | Dengeleme çalışmıyor | Pasif dengeleme + gösterilebilir test modu + ekranda min-max fark | 5.2.4 |
| **B4** | Tur takibi hatası | GPS geofence + mesafe + fiziksel buton + merkezde bağımsız sayaç; ekranda büyük sayaç ve geri sayım | 5.1.4 |
| **B5** | Enerji yönetimi yetersiz | Simülasyon tabanlı tur bütçesi, rejen optimizasyonu, ekranda kalan enerji/menzil, test sürüşleriyle model kalibrasyonu | 7 |
| **C1** | CAN gürültü/veri kaybı | İzoleli alıcı-verici, STP, 2×120 Ω, ayrı güzergâh, TEC/REC izleme ve gösterimi | 4.3.1, 9.4 |
| **C2** | Zaman damgası tutarsızlığı | Tek zaman referansı (açılış = 0 ms), her pakette seq + zaman damgası, merkezin alış saati ayrı iç kayıtta | 5.3.3 |
| **C3** | Gaz pedalı arızası | Çift kanal + %10 makullük + 100 ms tork kesme, açık/kısa teşhisi, başlangıç konumu kilidi, fren önceliği | 5.1.1 |
| **C4** | Rejen batarya limitini zorluyor | BYS → AKS dinamik CCL mesajı; SoC/gerilim/sıcaklığa göre rejen sınırlama | 7.4, 4.3.2 |
| **C5** | Rejen – fren lambası çakışması | Fren lambası tamamen mekanik NK anahtarla; yazılım bu devreye **hiç** dokunmaz | 7.4, 9.2 |
| **C6** | Hız sabitleme kurala aykırı | **Öneri: yapılmasın** `[K-9]`. Yapılırsa: fren donanımsal keser, alt eşik 30 km/h | `[K-9]` |
| **D1** | Şartname sürümü kaçırıldı | Tek sorumlu + yedeği, metin çıktıları depoda → `git diff`, her güncellemede 1 sayfalık etki analizi | 8.2 |
| **D2** | Takvim sıkışması | Teknik Onay'dan 6 hafta geriye planlama; telemetri ilk biten modül | 11.1 |
| **D3** | Donanım bekleme / entegrasyon sıkışması | PC'de derlenen uygulama katmanı, sahte CAN yayıncısı, HIL tezgâhı hafta 1 | 6.1, 8.1 |

---

# 13. Yol Haritası ve Karar Kapıları

## 13.1 Faz planı (donanımdan bağımsız başlangıç)

```
FAZ 0 — TEMEL (Hafta 1–4)                       ► Donanım GEREKMEZ
├─ Depo, CI, kodlama standardı, klasör yapısı
├─ DBC ilk taslağı + cantools üretim zinciri
├─ Telemetri protokolü tanımı (C + Python ortak)
├─ Yer istasyonu iskeleti: CSV yazıcı + doğrulayıcı + basit arayüz
├─ Araç simülasyon modeli v1 (pist + boyuna dinamik)
├─ Şartname metin çıktıları depoya + diff aracı
└─ ÇIKTI: Motor/batarya boyutlandırma raporu → EE ve MEK ekibine

FAZ 1 — TEZGÂH (Hafta 4–10)                     ► Geliştirme kartları
├─ HIL tezgâhı: simülatör MCU + giriş paneli + test yükleri
├─ AKS durum makinesi + tork zinciri (HIL'de doğrulanmış)
├─ Telemetri araç tarafı: paketleme, CRC, kesinti kaydı, RF link
├─ Saha ölçümü: pist RSSI haritası (pist erişimi varsa)
├─ BYS: AFE haberleşmesi, ölçüm, sıcaklık zinciri (test paketiyle)
├─ İzolasyon izleme prototipi + 3 noktalı kalibrasyon
└─ KARAR KAPISI [K-1, K-2, K-5, K-7, K-15, K-17] kapanır

FAZ 2 — ENTEGRASYON (Hafta 10–18)               ► Ara kartlar + gerçek bileşenler
├─ Gerçek motor sürücüsü + motor entegrasyonu
├─ Gerçek batarya paketi + BYS
├─ YŞB + şarj durum makinesi + kalp atışı testi
├─ HMI ekranı + tüm sayfalar
├─ Tam araç durum makinesi, S1/S2 matrisi testi
└─ KARAR KAPISI [K-3, K-6, K-13, K-14] kapanır

FAZ 3 — DOĞRULAMA (Hafta 18–26)                 ► Araçta
├─ Kabul testleri (6.6 tablosu) — tümü kayıtlı
├─ Model kalibrasyonu: saha verisi → simülasyon
├─ Strateji yazılımı: hız profili, sürücü rehberi
├─ Video çekimleri (prova + çekim)
├─ İzlenebilirlik matrisi tamamlanır
└─ Code freeze, etiketli sürüm

FAZ 4 — YARIŞ (Yarış haftası)
├─ Günlük kontrol listeleri
├─ Saha ölçümü ve anten ince ayarı
├─ Teknik kontrol provaları (3 hak, ilkinde geçmek 3 sn ödül)
└─ Yarış operasyonu
```

## 13.2 Kritik yol

```
Simülasyon modeli ──> Motor/batarya boyutlandırma ──> Tedarik (uzun!) ──> Entegrasyon
                 └──> (paralel) Telemetri ──> HIL ──> AKS ──> Entegrasyon
```

**Tedarik en uzun kalemdir.** Simülasyon modelinin erken bitmesi, siparişlerin erken verilmesi demektir. Yazılımın projeye en büyük katkısı burada başlar.

## 13.3 Karar kapıları özeti

| Kod | Karar | Ne zaman | Kim |
|:-----|:--------------------------------------|:-------------|:--------------|
| `[K-1]` | ECU topolojisi (A/B/C) | Toplantı 1 | Yazılım + EE |
| `[K-2]` | CAN ID şeması, hız, DBC sahipliği | Hafta 2 | Yazılım |
| `[K-3]` | Kontaktör sahipliği (AKS mi BYS mi) | Hafta 8 | Yazılım + EE |
| `[K-4]` | Hill-hold yapılsın mı | Hafta 10 | Yazılım + Mekanik |
| `[K-5]` | BYS topolojisi + AFE | Hafta 4 | EE + Yazılım |
| `[K-6]` | Hücre kimyası ve formatı | Hafta 4 | EE + Mekanik + Yazılım |
| `[K-7]` | Telemetri radyosu (+ çift yol mu) | Hafta 3 | Yazılım |
| `[K-8]` | Geri vites: fiziksel anahtar mı ekran menüsü mü | Hafta 10 | Yazılım + Mekanik |
| `[K-9]` | Hız sabitleme yapılsın mı | Toplantı 1 | **Öneri: hayır** |
| `[K-10]` | Kabuk malzemesi ↔ anten yerleşimi | **Kalıp öncesi** | Mekanik + Yazılım |
| `[K-11]` | Yer istasyonu teknolojisi | Hafta 2 | Yazılım |
| `[K-12]` | İzolasyon ölçüm yöntemi | Hafta 6 | EE + Yazılım |
| `[K-13]` | Ekran teknolojisi | Hafta 8 | Yazılım |
| `[K-14]` | Motor sürücüsü: hazır mı özgün mü | Hafta 6 | EE + Yazılım + Bütçe |
| `[K-15]` | RTOS (bare-metal / FreeRTOS / Zephyr) | Hafta 3 | Yazılım |
| `[K-16]` | Strateji optimizasyon yöntemi | Hafta 16 | Yazılım |
| `[K-17]` | MCU ailesi | Hafta 3 | Yazılım + EE |
| `[K-18]` | Kart stratejisi (prototip→ara→nihai) | Hafta 4 | EE + Yazılım |
| `[K-19]` | Akım sensörü | Hafta 6 | EE + Yazılım |
| `[K-20]` | Konnektör ailesi | Hafta 6 | EE + Mekanik |
| `[K-21]` | Kontaktör modeli | Hafta 6 | EE |

---

# 14. Takım Organizasyonu ve Arayüz Sorumlulukları

## 14.1 Rol dağılımı (yazılım tarafı)

| Rol | Sorumluluk | Not |
|---|---|---|
| Yazılım lideri | Mimari bütünlük, DBC sahipliği, kod incelemesi, sürüm yönetimi | Tek kişi |
| AKS geliştirici | Durum makinesi, tork zinciri, teşhis | 1–2 kişi |
| BYS geliştirici | AFE, SoC, dengeleme, koruma zinciri | 1–2 kişi — EE ile iç içe |
| Telemetri geliştirici | Araç tarafı + protokol | 1 kişi |
| Yer istasyonu geliştirici | Arayüz, CSV, analiz | 1 kişi |
| Simülasyon/strateji | Model, optimizasyon, veri analizi | 1 kişi |
| **Şartname sorumlusu** | Sürüm takibi, Google Groups, izlenebilirlik matrisi | Yedeği ile `[R-D1]` |
| Test/kalite | HIL senaryoları, kabul testleri, video provaları | 1 kişi |

Küçük ekipte roller birleşebilir; **şartname sorumlusu ayrı kalmalı** — bu rol birleştirildiğinde her zaman ihmal edilir.

## 14.2 Ekipler arası arayüz sözleşmeleri

| Arayüz | İçerik | Doküman | Donma zamanı |
|---|---|---|---|
| **Yazılım ↔ EE** | Sinyal listesi, pinout, gerilim seviyeleri, konnektör, CAN fiziksel | `icd_arayuz_kontrol.md` | Faz 1 sonu |
| **Yazılım ↔ Mekanik** | Sensör yerleşimi, anten konumu (+ kabuk malzemesi), ekran konumu, kablo güzergâhı, kütle bütçesi | ICD + CAD | Kalıp öncesi |
| **Yazılım → Mekanik/EE** | Simülasyon çıktıları: tork/güç ihtiyacı, enerji, dişli oranı, soğutma yükü | Boyutlandırma raporu | **Faz 0 sonu** |
| **EE → Yazılım** | Sensör kalibrasyon katsayıları, sürücü protokol dokümanı, batarya hücre veri sayfası | Bileşen dosyası | Faz 2 başı |
| **Yazılım ↔ Rapor** | Blok şemalar, tablo verileri, ekran görüntüleri, algoritma açıklamaları | Rapor taslağı | Rapordan 3 hafta önce |

## 14.3 Toplantı ritmi

| Toplantı | Sıklık | İçerik |
|---|---|---|
| Yazılım standup | Haftada 2 | Engel, ilerleme, entegrasyon ihtiyacı |
| Sistem entegrasyon | Haftalık | Üç disiplin birlikte; ICD değişiklikleri |
| Karar kapısı | Kapı geldiğinde | Kriterler üzerinden, kayıt altına alınarak |
| Şartname gözden geçirme | Her güncellemede | Etki analizi notu sunumu |
| Test gözden geçirme | İki haftada bir | Kabul testi durumu, izlenebilirlik matrisi |

---

# 15. Toplantıda Karara Bağlanacaklar

## 15.1 Hemen karar gerektirenler

1. **`[K-1]` ECU topolojisi** — Seçenek B önerisi kabul mü? Bu, kart sayısını ve ekip bölünmesini belirler.
2. **`[K-9]` Hız sabitleme** — Öneri: yapılmasın. Kural riski getiriyor, kazancı düşük.
3. **`[K-14]` Motor sürücüsü** — Hazır mı özgün mü? 400 puanlık başlık ama en riskli kalem. Karma yol (Yıl-1 hazır) öneriliyor.
4. **`[K-10]` Kabuk malzemesi ↔ anten** — Mekanik kalıp kararı alınmadan bu konuşulmalı; karbon fiber seçilirse RF penceresi tasarıma girmeli.
5. **Şartname sorumlusu kim?** — Yedeğiyle birlikte, bugün atanmalı.

## 15.2 Netleştirilecek açık sorular

| Kod | Soru | Nasıl çözülür |
|---|---|---|
| `[A-1]` | Motor sürücüsü giriş kapasitansı (preşarj hesabı için) | Sürücü seçimiyle |
| `[A-2]` | RFD900 sınıfı modüllerin TR'de bant uygunluğu | BTK frekans planı kontrolü |
| `[A-3]` | Gebze pistinde GSM kapsama kalitesi | Saha ölçümü veya operatör kapsama haritası |
| `[A-4]` | Çift yol (RF + GSM) telemetri kurala uygun mu | **Google Groups yazılı soru** |
| `[A-5]` | CSV'deki `T_bat_C` ölçeklemesi (24400?) ve `V_bat_C` başlık hatası | **Google Groups yazılı soru** |
| `[A-6]` | Akıllı ekran modülü (Nextion vb.) "yasak cihaz" sayılır mı | Google Groups veya kendi kartımızla konuyu kapat |
| `[A-7]` | Yeni şartname çıkış tarihi ve beklenen değişiklikler | teknofest.org + T3KYS takibi |

## 15.3 Bu hafta başlanabilecek işler (donanım beklemeden)

- [ ] Git deposu ve klasör yapısı kurulumu
- [ ] Şartname PDF'lerinin metin çıktıları depoya (`sartname_diff.py` altyapısı)
- [ ] Simülasyon modeli v1 — pist geometrisi + boyuna dinamik
- [ ] Telemetri protokol tanımı (C struct + Python parser, ortak kaynak)
- [ ] Yer istasyonu iskeleti + CSV yazıcı + doğrulayıcı
- [ ] DBC ilk taslağı
- [ ] Google Groups sorularının yazılıp gönderilmesi (`[A-4]`, `[A-5]`, `[A-6]`)
- [ ] ICD dokümanının ilk versiyonu (boş şablon + sinyal listesi taslağı)

---

# 16. Kaynaklar

## 16.1 Birincil (şartname)

- TEKNOFEST 2026 Uluslararası Elektrikli Araç Yarışları Resmî Kural Kitapçıkları, Bölüm 1–7 — `docs/before_sartname_teknofest_site/`
- Yazılım Risk Analizi (34 madde), 14.09.2026

## 16.2 Yarışma ve organizasyon

- [TEKNOFEST — Uluslararası Elektrikli Araç Yarışları](https://teknofest.org/tr/yarismalar/uluslararasi-elektrikli-arac-yarislari/)
- [TRT Haber — TEKNOFEST 2026 elektrikli araç yarışları (56 takım, 1370 m pist)](https://www.trthaber.com/haber/bilim-teknoloji/gelecegin-elektrikli-araclari-teknofest-2026da-piste-cikiyor-955469.html)
- [TÜBİTAK — Efficiency Challenge Elektrikli Araç Yarışları](https://tubitak.gov.tr/tr/haber/teknofest-kapsaminda-tubitak-tarafindan-gerceklestirilen-efficiency-challenge-elektrikli-arac-yarislari-sona-erdi)

## 16.3 Araç kontrol sistemi (VCU) referansları

- [Black-Forest-Formula-Team/VCU-STM32F767ZI](https://github.com/Black-Forest-Formula-Team/VCU-STM32F767ZI) — FreeRTOS tabanlı FS VCU; inverter, sensör, BMS haberleşmesi
- [FSLART/VCU_STM32_Firmware_V1](https://github.com/FSLART/VCU_STM32_Firmware_V1) — bare-metal FS VCU; HV durum yönetimi, throttle-by-wire, güvenlik izleme
- [sarparslan/stm32-ev-vcu](https://github.com/sarparslan/stm32-ev-vcu) — FreeRTOS VCU; BMS/motor kontrolcü/şarj cihazı CAN koordinasyonu, sürüş/şarj/hata yönetimi
- [openinverter — jsphuebner/stm32-vcu](https://github.com/jsphuebner/stm32-vcu) — olgun EV dönüşüm VCU'su
- [dwifk0/IKA-MAGNESIA-LYDIA](https://github.com/dwifk0/IKA-MAGNESIA-LYDIA) — TEKNOFEST 2026 İKA finalisti; tek STM32F767ZI üzerinde güvenlik kilitleri, mod hakemi, gaz profili

## 16.4 Batarya yönetim sistemi

- [EnnoidMe/ENNOID-BMS](https://github.com/EnnoidMe/ENNOID-BMS) — açık kaynak modüler BMS (STM32 master + isoSPI slave)
- [Analog Devices LTC6811-1](https://www.analog.com/en/products/ltc6811-1.html) — 12 hücre, <1,2 mV hata, isoSPI
- [Analog Devices ADBMS6815](https://www.analog.com/en/products/adbms6815.html) — LTC6811 halefi, ISO 26262 odaklı
- [Hasssq/Battery-Management-System-LTC6811-STM32](https://github.com/Hasssq/Battery-Management-System-LTC6811-STM32)
- [emsmadhucherukuri-creator/SOC](https://github.com/emsmadhucherukuri-creator/SOC) — gömülü C SoC kestirimi: kulon sayımı + 3 durumlu EKF + LFP OCV tablosu, heap yok, OS bağımsız
- [LiFePO4 SOC Estimation under OCV-SOC Curve Error (arXiv 2410.23646)](https://arxiv.org/pdf/2410.23646) — LFP'nin düz OCV platosu sorunu
- [A Critical Look at Coulomb Counting (arXiv 2101.05435)](https://arxiv.org/pdf/2101.05435)

## 16.5 İzolasyon izleme

- [Insulation Resistance Measurement in Automotive Environment (Theseus)](https://www.theseus.fi/bitstream/handle/10024/881757/Al-Dulaimi_Taha.pdf?sequence=2) — ölçüm yöntemleri karşılaştırması
- [Battery Design — Isolation Resistance of a Pack](https://www.batterydesign.net/isolation-resistance-of-a-pack/) — anahtarlamalı direnç yöntemi, Y-kapasitans yerleşme süresi
- [Design of a High-Voltage Insulation Resistance Detection System (MDPI Batteries 11(4):143)](https://www.mdpi.com/2313-0105/11/4/143)
- [Bender — Insulation monitoring in Formula Student](https://de-blog.bender-group.com/en/formula_student)
- [Formula Student Rules 2026](https://www.formulastudent.de/fileadmin/user_upload/all/2026/rules/FS-Rules_2026_v1.1.pdf) — IMD, shutdown circuit, APPS/BPPC desenleri

## 16.6 Telemetri ve radyo

- [Semtech SX1262](https://www.semtech.com/products/wireless-rf/lora-connect/sx1262) — +22 dBm, ~170 dB link bütçesi
- [Embedwise — LoRa Link Budget Calculator](https://embedwise.com/calculators/lora-link-budget/) — fade marjı ve fazla kayıp payı
- [UAVCHIP — LoRa transceiver seçimi: SX1276 vs SX1262 vs CC1101](https://uavchip.com/blog/lora-rf-transceiver.html)
- [RFD900 Radio Modem (ArduPilot)](https://ardupilot.org/copter/docs/common-rfd900.html) — anten çeşitleme, yüksek güç
- [Espressif ESP-NOW](https://www.espressif.com/en/solutions/low-power-solutions/esp-now) — 50–300 m; bu uygulama için yetersiz
- [Electric UI — kablosuz link gecikme karşılaştırması](https://electricui.com/blog/latency-comparison)

## 16.7 Yer istasyonu ve veri

- [Western-Formula-Racing/data-acquisition](https://github.com/Western-Formula-Racing/data-acquisition) — FS telemetri/veri toplama sistemi
- [Grafana IoT dashboard with InfluxDB — self-hosted rehber](https://wz-it.com/en/knowledge/iot/grafana-iot-dashboard-influxdb/)
- [vasilogi/iot-dashboard-mqtt-telegraf-influxdb-grafana](https://github.com/vasilogi/iot-dashboard-mqtt-telegraf-influxdb-grafana)

## 16.8 Strateji ve enerji yönetimi

- [SZEnergy Team — Shell Eco-marathon Europe kazanan strateji](https://sciengineer.com/from-strategy-to-victory-szenergy-teams-winning-formula-at-shell-eco-marathon-europe/) — Simulink modeli + tura özel gaz haritaları
- [Optimized Eco-Driving with Real-Time Telemetry (CET Journal)](https://www.cetjournal.it/cet/24/114/147.pdf)
- [Optimizing EV Efficiency with Real-Time Telemetry using ML (arXiv 2311.08085)](https://arxiv.org/pdf/2311.08085)
- [Shell Eco-marathon — Data & Telemetry Award](https://www.shellecomarathon.com/2025-programme/regional-europe-and-africa.html)

## 16.9 Gömülü altyapı

- [Shawn Hymel — Zephyr vs FreeRTOS: doğru RTOS seçimi](https://shawnhymel.com/3106/zephyr-vs-freertos-how-to-choose-the-right-rtos-for-your-embedded-project/)
- [Hubble — Zephyr vs FreeRTOS 2026: bellek, ekosistem, geliştirici deneyimi](https://hubble.com/community/comparisons/zephyr-vs-freertos-for-iot-in-2026-memory-footprint-ecosystem-and-devex-compared/)
- [embeddedbits — Gömülü işletim sistemleri 2026: bare metal, FreeRTOS, Zephyr, QNX, Linux](https://embeddedbits.org/embedded-operating-systems-in-2026-choosing-between-bare-metal-freertos-zephyr-qnx-and-embedded-linux/)
- [MathWorks — Hardware-in-the-Loop nedir](https://www.mathworks.com/discovery/hardware-in-the-loop-hil.html)
- [Renode / QEMU — ARM Cortex-M simülasyon araçları karşılaştırması](https://industrialmonitordirect.com/blogs/knowledgebase/arm-cortex-m-simulators-qemu-renode-keil-comparison)

## 16.10 Motor sürücüsü

- [Kelly KLS-S Cheetah serisi kullanım kılavuzu](https://media.kellycontroller.com/new/Kelly-Cheetah-series-KLS-SUserManualV1.13-13.pdf) — CAN yayını, sıfır hıza kadar rejen
- [Sevcon Gen4 Applications Reference Manual](https://www.thunderstruck-ev.com/images/Gen4%20Product%20Manual%20V3%204.pdf) — CANopen
- [VESC Project — rejen akım sınırlama](https://www.vesc-project.com/node/3519)

---

## Doküman Bilgisi

| | |
|---|---|
| **Sürüm** | v0.1 — şartname öncesi taslak |
| **Tarih** | 24.09.2026 |
| **Kapsam** | Yazılım + gömülü sistem + elektrik-elektronik arayüzü |
| **Durum** | Canlı doküman — karar kapıları kapandıkça güncellenir |
| **Sonraki gözden geçirme** | Toplantı sonrası (`[K-1]`, `[K-9]`, `[K-14]`, `[K-10]` kararlarıyla) |

> **Uyarı:** Bu doküman **iç planlama belgesidir**. Teknik Tasarım Raporu'na doğrudan kopyalanamaz — Bölüm 6 md. 2.1 gereği rapor metni ve şekilleri takım tarafından özgün olarak üretilmelidir `[R-A20]`.
