<!-- OTOMATİK ÜRETİLDİ — tools/link_budget.py. Elle düzenlemeyin. -->
# Telemetri Karar Raporu — [K-RADYO] ve [K-KAYIT]

Şartname öncesi dönemdeyiz ve organizasyondan cevap beklemiyoruz. Bu iki karar tahminle değil hesapla kapatıldı.

## 1. Ne kadar veri hızına ihtiyacımız var

Çerçeve başına 22 bayt (10 başlık+CRC, 12 zorunlu alanlar).

| Çalışma noktası | Gereken hız | Dayanak |
|---|--:|---|
| Kuralın izin verdiği en seyrek kayıt (5 s) | 35 bps | B3 md. 9.2-h: kayıtlar arası en fazla 5 s |
| Rahat çalışma (1 Hz) | 176 bps | 5 s sınırına 5 kat pay |
| Tam teşhis (39 sinyal, kendi periyotlarında) | **9920 bps** | `common/signals.yaml` |

> **Önemli ayrım:** Kuralın istediği dört alan çok ucuz. Pahalı olan, bizim hata ayıklamak için istediğimiz tam teşhis akışı. Telemetri hızı CAN hızıyla aynı olmak zorunda değil — teşhis sinyalleri seyreltilerek gönderilir. Bu rapor ikisini ayrı ayrı gösterir.

## 2. Link bütçesi — 1000 m, binalar ve ormanlık alan dâhil

Ortam: 1000 m, anten 2+5 dBi, bina 15 dB, orman 10 dB (<1 GHz) / 20 dB (2,4 GHz), sönme payı 10 dB.

| Aday | Yol kaybı | Engel | Alınan | Pay | **Net pay** | Ham hız | Görev döngüsü | **Ortalama hız** |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| **LoRa 433 MHz  SF7** | 85 dB | 25 dB | -83 dBm | 40 dB | **+30 dB** | 5469 bps | %10 | 547 bps |
| LoRa 433 MHz  SF9 | 85 dB | 25 dB | -83 dBm | 46 dB | **+36 dB** | 1758 bps | %10 | 176 bps |
| LoRa 868 MHz  SF7 | 91 dB | 25 dB | -95 dBm | 28 dB | **+18 dB** | 5469 bps | %1 | 55 bps |
| 2,4 GHz nRF24L01+PA/LNA | 100 dB | 35 dB | -108 dBm | -14 dB | **-24 dB** | 250000 bps | %100 | 250000 bps |
| 2,4 GHz ESP-NOW (ESP32) | 100 dB | 35 dB | -108 dBm | -10 dB | **-20 dB** | 1000000 bps | %100 | 1000000 bps |

*Net pay* = sönme payı düşüldükten sonra kalan. Negatifse 1000 m'de güvenilir bağlantı yok demektir.

## 3. Karar: hangi aday hangi işi görüyor

| Aday | 1000 m'de bağlanır mı | Kuralı (5 s) karşılar mı | 1 Hz'i karşılar mı | Tam teşhisi karşılar mı |
|---|:--:|:--:|:--:|:--:|
| LoRa 433 MHz  SF7 | evet | evet | evet | **hayır** |
| LoRa 433 MHz  SF9 | evet | evet | **hayır** | **hayır** |
| LoRa 868 MHz  SF7 | evet | evet | **hayır** | **hayır** |
| 2,4 GHz nRF24L01+PA/LNA | **hayır** | evet | evet | evet |
| 2,4 GHz ESP-NOW (ESP32) | **hayır** | evet | evet | evet |

### `[K-RADYO]` önerisi: **LoRa 433 MHz  SF7**

Gerekçe: 1000 m'de binalar ve ormanlık alan düşüldükten sonra **+30 dB net payla** çalışıyor ve görev döngüsü sınırından sonra bile **547 bps** ortalama hız bırakıyor — kuralın istediği 35 bps'nin 16 katı.

**Bu hesabın söylediği asıl şey:** 2,4 GHz adayları veri hızında fazlasıyla yeterli ama 1000 m'de ormanlık alanla birlikte link payı eriyor. Alt-GHz adaylarda tersi: menzil rahat, darboğaz görev döngüsü. Yani seçim *menzil mi hız mı* değil, **hangi darboğazla yaşayacağımız**.

> `mevzuat_dogrulanacak: true` — kullanılacak bandın verici gücü ve görev döngüsü sınırları BTK/ETSI SRD kurallarıyla teyit edilmeli. Bu teyit organizasyona değil mevzuata sorulur; cevabı beklemeye gerek yok.

## 4. `[K-KAYIT]` — kesinti kaydı nereye

B3 md. 9.2-e: kesintide aktarılamayan paketler araçta **en fazla 60 saniye** tutulur ve **yalnızca kesinti aralığı** kaydedilir.

| Senaryo | 60 s'lik veri | Gereken tampon |
|---|--:|--:|
| Yalnızca zorunlu alanlar, 1 Hz | 1320 bayt | **1.3 KiB** |
| Tam teşhis akışı | 72.7 KiB | **73 KiB** |

### Karar: **SD kart gerekmez.**

Kuralın istediği kayıt 60 saniyede 1.3 KiB tutuyor. Bu, sıradan bir mikrodenetleyicinin **iç SRAM'ine** rahatça sığar; dairesel tampon olarak tutulur, kesinti bitince merkeze aktarılır. SD kart eklemek — dosya sistemi, bozulma riski, titreşimde kontak sorunu, ek SPI hattı — kazandırdığından fazlasını götürür.

Tam teşhis akışını da saklamak istersek 73 KiB gerekir; bu da çoğu MCU'nun SRAM'ine sığar ama sığmazsa **harici SPI flash** (ucuz, titreşime dayanıklı, dosya sistemi gerektirmez) SD karttan daha iyi seçenektir.

> Not: md. 9.2-e araç tarafında **yalnızca kesinti aralığının** kaydedilmesini istiyor. Sürekli kayıt tutmak kural dışıdır; resmî kayıt izleme merkezindedir (md. 9.2-f).
