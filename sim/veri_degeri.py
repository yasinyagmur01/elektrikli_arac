#!/usr/bin/env python3
"""BİLGİ DEĞERİ ANALİZİ — "hangi ölçüm bize ne kazandırır".

Duyarlılık tablosu (`sensitivity.py`) şunu söylüyor: hangi parametre sonucu çok
değiştiriyor. Bu dosya bir sonraki ve daha kullanışlı soruyu cevaplıyor:

    "Mekanik/EE ekibi bu ölçümü getirdiğinde BİZİM belirsizliğimiz ne kadar azalır
     ve kaç Wh daha küçük batarya sipariş edebiliriz?"

Yöntem (ortak rastgele sayılar / common random numbers):
  1. Bilinmeyen her parametre kendi aralığında rastgele örneklenir (N kez),
     pist senaryosu da örneklenir. Her örnek için tur simüle edilir.
     Çıkan dağılımın p5-p95 aralığı = BUGÜNKÜ belirsizliğimiz.
  2. Sonra tek bir parametre nominal değerine SABİTLENİR (o ölçüm geldi varsayımı),
     AYNI rastgele örnekler kullanılarak dağılım yeniden hesaplanır.
  3. Aradaki daralma, o ölçümün bize kazandırdığı kesinliktir.

Aynı rastgele örneklerin kullanılması şart: aksi hâlde ölçülen daralma, gerçek
etki değil örnekleme gürültüsü olur.

Çıktı: docs/generated/veri_degeri_tablosu.md
"""
from __future__ import annotations

import pathlib
import random
import sys
from dataclasses import replace

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from lap import simulate                        # noqa: E402
from model.longitudinal import VehicleParams    # noqa: E402
from track import track as track_mod            # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "generated" / "veri_degeri_tablosu.md"
PARAMS = ROOT / "sim" / "model" / "params.yaml"

N = 2500
SEED = 20261005
ENERGY_MARGIN = 1.30
SCENARIOS = ["iyimser", "nominal", "kotumser"]

# params.yaml anahtarı -> (VehicleParams alanı, insan adı, kimden, nasıl ölçülür)
UNKNOWNS = [
    ("mass_kg", "mass_kg", "Araç kütlesi", "Mekanik", "Kütle bütçesi, sonra tartım"),
    ("crr", "crr", "Lastik C_rr", "Mekanik", "Lastik datasheet veya coast-down testi"),
    ("cda_m2", "cda_m2", "Kabuk C_d·A", "Mekanik", "CFD veya coast-down testi"),
    ("wheel_radius_m", "wheel_radius_m", "Tekerlek yarıçapı", "Mekanik", "Lastik seçimi"),
    ("gear_ratio", "gear_ratio", "Redüksiyon oranı", "Mekanik", "Aktarma tasarımı"),
    ("eta_drivetrain", "eta_drivetrain", "Aktarma verimi", "Mekanik", "Aktarma tipi + ölçüm"),
    ("eta_motor", "eta_motor", "Motor+sürücü verimi", "EE", "Motor verim haritası"),
    ("eta_regen", "eta_regen", "Rejen verimi", "EE", "Motor sürücüsü datasheet + ölçüm"),
    ("aux_power_w", "aux_power_w", "Yardımcı tüketim", "EE", "Güç bütçesi ölçümü"),
]
# Parametre olmayan, ama belirsizliğin büyük kaynağı: pist senaryosu
TRACK_ROW = ("__track__", None, "Pist (viraj yarıçapları)", "Organizasyon",
             "GPS koordinatlarını talep et (B1 md. 4.1.1-e)")


def pct(values: list[float], q: float) -> float:
    s = sorted(values)
    i = min(int(q * (len(s) - 1)), len(s) - 1)
    return s[i]


def main() -> int:
    cfg = yaml.safe_load(PARAMS.read_text(encoding="utf-8"))
    tracks = {s: track_mod.load(s) for s in SCENARIOS}
    rng = random.Random(SEED)

    # --- 1) Ortak rastgele örnek matrisi
    samples = []
    for _ in range(N):
        row = {k: rng.uniform(float(cfg[k]["min"]), float(cfg[k]["max"]))
               for k, _f, _l, _o, _h in UNKNOWNS}
        row["__track__"] = rng.choice(SCENARIOS)
        samples.append(row)

    def run(fixed: str | None) -> tuple[list[float], list[float]]:
        """Bir parametre sabitlenmiş hâlde enerji ve gereken tork dağılımı."""
        energies, torques = [], []
        for row in samples:
            vals = dict(row)
            if fixed == "__track__":
                vals["__track__"] = "nominal"
            elif fixed is not None:
                vals[fixed] = float(cfg[fixed]["nominal"])
            veh = VehicleParams(
                mass_kg=vals["mass_kg"], crr=vals["crr"], cda_m2=vals["cda_m2"],
                wheel_radius_m=vals["wheel_radius_m"], gear_ratio=vals["gear_ratio"],
                eta_drivetrain=vals["eta_drivetrain"], eta_motor=vals["eta_motor"],
                eta_regen=vals["eta_regen"], aux_power_w=vals["aux_power_w"],
                max_motor_torque_nm=60.0,  # büyük motor: tork sınırı bağlamasın ki
                power_limit_w=float(cfg["limits"]["power_target_w"]),  # gereken tork ölçülebilsin
            )
            res = simulate(veh, tracks[vals["__track__"]])
            energies.append(res.energy_wh)
            torques.append(res.peak_motor_torque_nm)
        return energies, torques

    base_e, base_t = run(None)
    base_span = pct(base_e, 0.95) - pct(base_e, 0.05)
    base_batt = pct(base_e, 0.95) * ENERGY_MARGIN
    base_tq = pct(base_t, 0.95)

    rows = []
    for key, _field, label, owner, how in UNKNOWNS + [TRACK_ROW]:
        e, t = run(key)
        span = pct(e, 0.95) - pct(e, 0.05)
        rows.append({
            "label": label, "owner": owner, "how": how,
            "span": span,
            "shrink": (base_span - span) / base_span * 100.0,
            "batt": pct(e, 0.95) * ENERGY_MARGIN,
            "tq": pct(t, 0.95),
        })
    rows.sort(key=lambda r: r["shrink"], reverse=True)

    out: list[str] = []
    w = out.append
    w("<!-- OTOMATİK ÜRETİLDİ — sim/veri_degeri.py. Elle düzenlemeyin. -->")
    w("# Bilgi Değeri — Hangi Ölçüm Bize Ne Kazandırır")
    w("")
    w(f"Yöntem: bilinmeyen 9 parametre ve pist senaryosu kendi aralıklarında "
      f"{N} kez rastgele örneklendi, her örnek için tur simüle edildi. "
      f"Sonra tek bir bilinmeyen **ölçülmüş gibi** nominale sabitlenip "
      f"AYNI örneklerle tekrar hesaplandı. Aradaki daralma, o ölçümün değeridir.")
    w("")
    w("## Bugünkü durumumuz")
    w("")
    w(f"- 3 turluk enerji: **{pct(base_e, 0.05):.0f} … {pct(base_e, 0.95):.0f} Wh** "
      f"(p5–p95, genişlik {base_span:.0f} Wh)")
    w(f"- Bu yüzden sipariş edilmesi gereken batarya: **{base_batt:.0f} Wh** "
      f"(p95 + %30 marj)")
    w(f"- Gereken motor tepe torku: **{base_tq:.0f} Nm** (p95)")
    w("")
    w("Belirsizlik ne kadar büyükse, güvenli tarafta kalmak için o kadar büyük "
      "batarya ve motor almak zorundayız. **Her ölçüm, bu fazladan alınan payı "
      "geri kazandırır.**")
    w("")
    w("## Hangi veri ne kazandırıyor")
    w("")
    w("| Sıra | Gelecek veri | Kimden | Enerji belirsizliği | Daralma | "
      "Yeni batarya hedefi | Değişim |")
    w("|--:|---|---|--:|--:|--:|--:|")
    for i, r in enumerate(rows, 1):
        delta = r["batt"] - base_batt
        w(f"| {i} | {r['label']} | {r['owner']} | ±{r['span'] / 2:.0f} Wh | "
          f"**%{r['shrink']:.0f}** | {r['batt']:.0f} Wh | "
          f"{delta:+.0f} Wh |")
    w("")
    w("**Nasıl okunur**")
    w("")
    w("- *Daralma*: o tek ölçümün belirsizliğimizi yüzde kaç azalttığı. "
      "Planlama netliği budur.")
    w("- *Değişim*: ölçüm geldiğinde batarya hedefinin ne kadar değişeceği. "
      "**Eksi = hedef küçülüyor**, yani daha hafif ve ucuz batarya; doğrudan "
      "paraya, kiloya ve hacme çevrilir. Artı çıkarsa nominal varsayımımız "
      "iyimsermiş demektir — bunu erken öğrenmek de kazançtır.")
    w("- İki sütun farklı sıralanabilir: *daralma* dağılımın genişliğini, "
      "*değişim* ise üst ucunun (p95) nereye kaydığını ölçer. "
      "Bir ölçüm belirsizliği az daraltıp hedefi çok düşürebilir.")
    w("")
    w("## 292 Wh mi, 417 Wh mı? — iki sayının farkı")
    w("")
    w("`boyutlandirma_raporu.md` batarya hedefini **417 Wh** veriyor, bu analiz "
      f"**{base_batt:.0f} Wh**. İkisi de doğru, farklı soruların cevabı:")
    w("")
    w("| | Yöntem | Sayı | Ne zaman kullanılır |")
    w("|---|---|--:|---|")
    w("| **En kötü köşe** | Her parametre aynı anda kötü ucunda | 417 Wh | "
      "**Sipariş kararı.** Tek bir kötü sürpriz yarışı bitirir; batarya "
      "bittiğinde tur tamamlanamaz. |")
    w(f"| **Olasılıksal (p95)** | Parametreler bağımsız rastgele | {base_batt:.0f} Wh | "
      "**İlerleme takibi.** Ölçümler geldikçe bu sayının düşüşü, belirsizliğin "
      "kapandığını gösterir. |")
    w("")
    w("Her parametrenin aynı anda kötü uçta olması düşük olasılıklıdır; ama "
      "parametreler bağımsız da değildir (ağır araç genelde büyük kabuk ve "
      "kötü aerodinamik demektir). O yüzden **sipariş en kötü köşeye göre "
      "verilir**, p95 ise ekibin ilerlemesini izlemek için kullanılır.")
    w("")
    w("## Nasıl elde edilir")
    w("")
    w("| Veri | Yöntem |")
    w("|---|---|")
    for r in rows:
        w(f"| {r['label']} | {r['how']} |")
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"yazıldı: {OUT.relative_to(ROOT)}")
    print(f"  bugünkü batarya hedefi: {base_batt:.0f} Wh, tork hedefi: {base_tq:.0f} Nm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
