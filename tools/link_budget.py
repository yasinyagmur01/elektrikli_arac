#!/usr/bin/env python3
"""TELEMETRİ KARAR RAPORU — [K-RADYO] ve [K-KAYIT] hesapla çözülür.

Şartname öncesi dönemdeyiz ve organizasyondan cevap beklemiyoruz. O yüzden
karar gerektiren iki telemetri sorusu TAHMİNLE değil HESAPLA kapatılır:

  [K-RADYO]  Hangi radyo? -> link bütçesi + GEREKLİ VERİ HIZI karşılaştırması
  [K-KAYIT]  Kesinti kaydı nereye? -> 60 saniyelik veri hacmi ölçülür

Bu dosyanın en önemli çıktısı menzil değil: çoğu ekip menzile bakıp karar
veriyor, oysa alt-GHz bantlarda asıl bağlayıcı kısıt GÖREV DÖNGÜSÜ (duty cycle)
oluyor. Rapor ikisini birlikte gösterir.

Kullanım:  python3 tools/link_budget.py [--check]
"""
from __future__ import annotations

import argparse
import math
import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
CAND = ROOT / "tools" / "radio_candidates.yaml"
SIGNALS = ROOT / "common" / "signals.yaml"
OUT = ROOT / "docs" / "generated" / "telemetri_karar_raporu.md"

FRAME_OVERHEAD_BYTES = 10   # telemetry_frame.h: 8 başlık + 2 CRC
STATE_PAYLOAD_BYTES = 12    # zorunlu dört alan + zaman (STATE_STRUCT)
MAX_GAP_MS = 5_000          # md. 9.2-h
MAX_OUTAGE_S = 60           # md. 9.2-d/e


def fspl_db(freq_mhz: float, dist_m: float) -> float:
    """Serbest uzay yol kaybı. 32,45 + 20log10(MHz) + 20log10(km)."""
    return 32.45 + 20 * math.log10(freq_mhz) + 20 * math.log10(dist_m / 1000.0)


def required_rates(signals: list[dict]) -> dict:
    """Kuralın istediği ve bizim istediğimiz veri hızlarını hesaplar."""
    bits_per_frame = (FRAME_OVERHEAD_BYTES + STATE_PAYLOAD_BYTES) * 8

    tlm = [s for s in signals if s.get("telemetry")]
    # Teşhis katmanı: her sinyal kendi periyodunda gönderilseydi ham yük
    payload_bps = 0.0
    for s in tlm:
        period = float(s.get("period_ms") or 0)
        if period <= 0:
            continue
        nbytes = 1 if s["type"] == "bool" else (2 if abs(float(s["max"])) < 32000 else 4)
        payload_bps += nbytes * 8 * (1000.0 / period)

    return {
        "zorunlu_5s": bits_per_frame / 5.0,         # md. 9.2-h üst sınırı
        "zorunlu_1hz": bits_per_frame / 1.0,        # rahat çalışma noktası
        "teshis_tam": payload_bps + bits_per_frame, # 39 sinyal, kendi periyotlarında
        "teshis_sinyal_sayisi": len(tlm),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    cfg = yaml.safe_load(CAND.read_text(encoding="utf-8"))
    env = cfg["ortam"]
    sigs = yaml.safe_load(SIGNALS.read_text(encoding="utf-8"))["signals"]
    need = required_rates(sigs)

    rows = []
    for c in cfg["adaylar"]:
        f = float(c["frekans_mhz"])
        path = fspl_db(f, float(env["mesafe_m"]))
        orman = (env["orman_kaybi_24ghz_db"] if f > 1000
                 else env["orman_kaybi_sub_ghz_db"])
        engel = float(env["bina_kaybi_db"]) + float(orman)
        alinan = (float(c["tx_gucu_dbm"]) + float(env["anten_arac_dbi"])
                  + float(env["anten_merkez_dbi"]) - path - engel)
        pay = alinan - float(c["hassasiyet_dbm"])
        net_pay = pay - float(env["gerekli_sonma_payi_db"])
        ort_hiz = float(c["bit_hizi_bps"]) * float(c["gorev_dongusu_yuzde"]) / 100.0
        rows.append({
            "ad": c["ad"], "f": f, "path": path, "engel": engel,
            "alinan": alinan, "pay": pay, "net": net_pay,
            "ham": float(c["bit_hizi_bps"]), "duty": float(c["gorev_dongusu_yuzde"]),
            "ort": ort_hiz,
            "zorunlu_ok": ort_hiz >= need["zorunlu_5s"],
            "rahat_ok": ort_hiz >= need["zorunlu_1hz"],
            "teshis_ok": ort_hiz >= need["teshis_tam"],
            "not": c.get("not", ""),
        })

    uygun = [r for r in rows if r["net"] > 0 and r["zorunlu_ok"]]
    uygun.sort(key=lambda r: (r["rahat_ok"], r["net"]), reverse=True)
    secim = uygun[0] if uygun else None

    # --- [K-KAYIT]: 60 saniyelik kesinti tamponu
    bps_zorunlu = need["zorunlu_1hz"]
    buf_zorunlu = bps_zorunlu * MAX_OUTAGE_S / 8.0
    buf_teshis = need["teshis_tam"] * MAX_OUTAGE_S / 8.0

    o: list[str] = []
    w = o.append
    w("<!-- OTOMATİK ÜRETİLDİ — tools/link_budget.py. Elle düzenlemeyin. -->")
    w("# Telemetri Karar Raporu — [K-RADYO] ve [K-KAYIT]")
    w("")
    w("Şartname öncesi dönemdeyiz ve organizasyondan cevap beklemiyoruz. "
      "Bu iki karar tahminle değil hesapla kapatıldı.")
    w("")
    w("## 1. Ne kadar veri hızına ihtiyacımız var")
    w("")
    w(f"Çerçeve başına {FRAME_OVERHEAD_BYTES + STATE_PAYLOAD_BYTES} bayt "
      f"({FRAME_OVERHEAD_BYTES} başlık+CRC, {STATE_PAYLOAD_BYTES} zorunlu alanlar).")
    w("")
    w("| Çalışma noktası | Gereken hız | Dayanak |")
    w("|---|--:|---|")
    w(f"| Kuralın izin verdiği en seyrek kayıt (5 s) | {need['zorunlu_5s']:.0f} bps | "
      f"B3 md. 9.2-h: kayıtlar arası en fazla 5 s |")
    w(f"| Rahat çalışma (1 Hz) | {need['zorunlu_1hz']:.0f} bps | "
      f"5 s sınırına 5 kat pay |")
    w(f"| Tam teşhis ({need['teshis_sinyal_sayisi']} sinyal, kendi periyotlarında) | "
      f"**{need['teshis_tam']:.0f} bps** | `common/signals.yaml` |")
    w("")
    w("> **Önemli ayrım:** Kuralın istediği dört alan çok ucuz. Pahalı olan, "
      "bizim hata ayıklamak için istediğimiz tam teşhis akışı. Telemetri hızı "
      "CAN hızıyla aynı olmak zorunda değil — teşhis sinyalleri seyreltilerek "
      "gönderilir. Bu rapor ikisini ayrı ayrı gösterir.")
    w("")
    w("## 2. Link bütçesi — 1000 m, binalar ve ormanlık alan dâhil")
    w("")
    w(f"Ortam: {env['mesafe_m']:.0f} m, anten {env['anten_arac_dbi']:.0f}+"
      f"{env['anten_merkez_dbi']:.0f} dBi, bina {env['bina_kaybi_db']:.0f} dB, "
      f"orman {env['orman_kaybi_sub_ghz_db']:.0f} dB (<1 GHz) / "
      f"{env['orman_kaybi_24ghz_db']:.0f} dB (2,4 GHz), "
      f"sönme payı {env['gerekli_sonma_payi_db']:.0f} dB.")
    w("")
    w("| Aday | Yol kaybı | Engel | Alınan | Pay | **Net pay** | Ham hız | "
      "Görev döngüsü | **Ortalama hız** |")
    w("|---|--:|--:|--:|--:|--:|--:|--:|--:|")
    for r in rows:
        mark = "**" if r is secim else ""
        w(f"| {mark}{r['ad']}{mark} | {r['path']:.0f} dB | {r['engel']:.0f} dB | "
          f"{r['alinan']:.0f} dBm | {r['pay']:.0f} dB | "
          f"**{r['net']:+.0f} dB** | {r['ham']:.0f} bps | %{r['duty']:.0f} | "
          f"{r['ort']:.0f} bps |")
    w("")
    w("*Net pay* = sönme payı düşüldükten sonra kalan. Negatifse 1000 m'de "
      "güvenilir bağlantı yok demektir.")
    w("")
    w("## 3. Karar: hangi aday hangi işi görüyor")
    w("")
    w("| Aday | 1000 m'de bağlanır mı | Kuralı (5 s) karşılar mı | "
      "1 Hz'i karşılar mı | Tam teşhisi karşılar mı |")
    w("|---|:--:|:--:|:--:|:--:|")
    for r in rows:
        yes = lambda b: "evet" if b else "**hayır**"  # noqa: E731
        w(f"| {r['ad']} | {yes(r['net'] > 0)} | {yes(r['zorunlu_ok'])} | "
          f"{yes(r['rahat_ok'])} | {yes(r['teshis_ok'])} |")
    w("")
    if secim:
        w(f"### `[K-RADYO]` önerisi: **{secim['ad']}**")
        w("")
        w(f"Gerekçe: 1000 m'de binalar ve ormanlık alan düşüldükten sonra "
          f"**{secim['net']:+.0f} dB net payla** çalışıyor ve görev döngüsü "
          f"sınırından sonra bile **{secim['ort']:.0f} bps** ortalama hız "
          f"bırakıyor — kuralın istediği {need['zorunlu_5s']:.0f} bps'nin "
          f"{secim['ort'] / need['zorunlu_5s']:.0f} katı.")
    else:
        w("### `[K-RADYO]`: hiçbir aday iki koşulu birden sağlamıyor")
        w("")
        w("Anten kazancını artırmak veya mesafe hedefini düşürmek gerekir.")
    w("")
    w("**Bu hesabın söylediği asıl şey:** 2,4 GHz adayları veri hızında "
      "fazlasıyla yeterli ama 1000 m'de ormanlık alanla birlikte link payı "
      "eriyor. Alt-GHz adaylarda tersi: menzil rahat, darboğaz görev döngüsü. "
      "Yani seçim *menzil mi hız mı* değil, **hangi darboğazla yaşayacağımız**.")
    w("")
    w("> `mevzuat_dogrulanacak: true` — kullanılacak bandın verici gücü ve "
      "görev döngüsü sınırları BTK/ETSI SRD kurallarıyla teyit edilmeli. "
      "Bu teyit organizasyona değil mevzuata sorulur; cevabı beklemeye gerek yok.")
    w("")
    w("## 4. `[K-KAYIT]` — kesinti kaydı nereye")
    w("")
    w(f"B3 md. 9.2-e: kesintide aktarılamayan paketler araçta **en fazla "
      f"{MAX_OUTAGE_S} saniye** tutulur ve **yalnızca kesinti aralığı** kaydedilir.")
    w("")
    w("| Senaryo | 60 s'lik veri | Gereken tampon |")
    w("|---|--:|--:|")
    w(f"| Yalnızca zorunlu alanlar, 1 Hz | {buf_zorunlu:.0f} bayt | "
      f"**{buf_zorunlu / 1024:.1f} KiB** |")
    w(f"| Tam teşhis akışı | {buf_teshis / 1024:.1f} KiB | "
      f"**{buf_teshis / 1024:.0f} KiB** |")
    w("")
    w(f"### Karar: **SD kart gerekmez.**")
    w("")
    w(f"Kuralın istediği kayıt 60 saniyede {buf_zorunlu / 1024:.1f} KiB tutuyor. "
      f"Bu, sıradan bir mikrodenetleyicinin **iç SRAM'ine** rahatça sığar; "
      f"dairesel tampon olarak tutulur, kesinti bitince merkeze aktarılır. "
      f"SD kart eklemek — dosya sistemi, bozulma riski, titreşimde kontak "
      f"sorunu, ek SPI hattı — kazandırdığından fazlasını götürür.")
    w("")
    w("Tam teşhis akışını da saklamak istersek "
      f"{buf_teshis / 1024:.0f} KiB gerekir; bu da çoğu MCU'nun SRAM'ine sığar "
      "ama sığmazsa **harici SPI flash** (ucuz, titreşime dayanıklı, dosya "
      "sistemi gerektirmez) SD karttan daha iyi seçenektir.")
    w("")
    w("> Not: md. 9.2-e araç tarafında **yalnızca kesinti aralığının** "
      "kaydedilmesini istiyor. Sürekli kayıt tutmak kural dışıdır; "
      "resmî kayıt izleme merkezindedir (md. 9.2-f).")

    text = "\n".join(o) + "\n"
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("telemetri_karar_raporu.md güncel değil — "
                  "python3 tools/link_budget.py", file=sys.stderr)
            return 1
        print("link_budget: rapor güncel.")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"yazıldı: {OUT.relative_to(ROOT)}")
    if secim:
        print(f"  [K-RADYO] önerisi: {secim['ad']}  "
              f"(net pay {secim['net']:+.0f} dB, ort. {secim['ort']:.0f} bps)")
    print(f"  [K-KAYIT] 60 s tamponu: {buf_zorunlu / 1024:.1f} KiB (zorunlu alanlar)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
