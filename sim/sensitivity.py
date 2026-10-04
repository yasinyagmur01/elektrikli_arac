#!/usr/bin/env python3
"""DUYARLILIK TABLOSU — "hangi tasarım kararı neyi ne kadar değiştiriyor".

Boyutlandırma raporu "ne gerekiyor" sorusunu cevaplıyor. Bu dosya bir sonraki
soruyu cevaplıyor: **mekanik ve EE ekibinin hangi kararı en çok fark yaratıyor?**

Yöntem: nominal araçtan başlanır, her parametre TEK BAŞINA min ve maks ucuna
çekilir, tur süresi ve 3 turluk enerji yeniden hesaplanır. Böylece "kabuğu mu
iyileştirelim, ağırlığı mı düşürelim" tartışması fikir değil, sayı üzerinden
yapılır.

Çıktı: docs/generated/duyarlilik_tablosu.md
"""
from __future__ import annotations

import pathlib
import sys
from dataclasses import replace

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from lap import simulate                       # noqa: E402
from model.longitudinal import VehicleParams, kph  # noqa: E402
from track import track as track_mod           # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "generated" / "duyarlilik_tablosu.md"
PARAMS = ROOT / "sim" / "model" / "params.yaml"

# params.yaml adı -> (VehicleParams alanı, insan okunur ad, kimin kararı)
SWEEP = [
    ("mass_kg",        "mass_kg",        "Kütle",                 "Mekanik"),
    ("crr",            "crr",            "Yuvarlanma katsayısı",  "Mekanik (lastik)"),
    ("cda_m2",         "cda_m2",         "Cd·A (kabuk)",          "Mekanik (kabuk)"),
    ("wheel_radius_m", "wheel_radius_m", "Tekerlek yarıçapı",     "Mekanik"),
    ("gear_ratio",     "gear_ratio",     "Redüksiyon oranı",      "Mekanik (aktarma)"),
    ("eta_drivetrain", "eta_drivetrain", "Aktarma verimi",        "Mekanik"),
    ("eta_motor",      "eta_motor",      "Motor+sürücü verimi",   "EE"),
    ("eta_regen",      "eta_regen",      "Rejen verimi",          "EE"),
    ("aux_power_w",    "aux_power_w",    "Yardımcı tüketim",      "EE"),
]


def nominal_vehicle(cfg: dict) -> VehicleParams:
    return VehicleParams(
        mass_kg=float(cfg["mass_kg"]["nominal"]),
        crr=float(cfg["crr"]["nominal"]),
        cda_m2=float(cfg["cda_m2"]["nominal"]),
        wheel_radius_m=float(cfg["wheel_radius_m"]["nominal"]),
        gear_ratio=float(cfg["gear_ratio"]["nominal"]),
        eta_drivetrain=float(cfg["eta_drivetrain"]["nominal"]),
        eta_motor=float(cfg["eta_motor"]["nominal"]),
        eta_regen=float(cfg["eta_regen"]["nominal"]),
        aux_power_w=float(cfg["aux_power_w"]["nominal"]),
        max_motor_torque_nm=40.0,
        power_limit_w=float(cfg["limits"]["power_target_w"]),
    )


def main() -> int:
    cfg = yaml.safe_load(PARAMS.read_text(encoding="utf-8"))
    trk = track_mod.load("nominal")
    base_veh = nominal_vehicle(cfg)
    base = simulate(base_veh, trk)

    rows = []
    for key, field, label, owner in SWEEP:
        lo, hi = float(cfg[key]["min"]), float(cfg[key]["max"])
        r_lo = simulate(replace(base_veh, **{field: lo}), trk)
        r_hi = simulate(replace(base_veh, **{field: hi}), trk)
        d_energy = max(abs(r_lo.energy_wh - base.energy_wh),
                       abs(r_hi.energy_wh - base.energy_wh))
        rows.append({
            "label": label, "owner": owner, "lo": lo, "hi": hi,
            "e_lo": r_lo.energy_wh, "e_hi": r_hi.energy_wh,
            "t_lo": r_lo.race_time_s, "t_hi": r_hi.race_time_s,
            "rank": d_energy,
        })
    rows.sort(key=lambda r: r["rank"], reverse=True)

    out: list[str] = []
    w = out.append
    w("<!-- OTOMATİK ÜRETİLDİ — sim/sensitivity.py. Elle düzenlemeyin. -->")
    w("# Duyarlılık Tablosu — Hangi Karar Neyi Ne Kadar Değiştiriyor")
    w("")
    w(f"Referans araç: nominal parametreler, nominal pist senaryosu, 40 Nm motor. "
      f"Bu araçta 3 tur **{base.energy_wh:.0f} Wh** ve "
      f"**{base.race_time_s / 60:.1f} dakika** sürüyor "
      f"(ortalama {kph(base.mean_speed_mps):.1f} km/h).")
    w("")
    w("Her satırda SADECE o parametre uç değerlerine çekilmiştir; "
      "diğerleri nominalde kalır. **Enerji etkisine göre sıralıdır** — "
      "yani üstteki satırlar, üzerinde çalışılmaya en çok değen kararlardır.")
    w("")
    w("| # | Parametre | Kimin kararı | Aralık | 3 tur enerji | Enerji farkı | 3 tur süre |")
    w("|--:|---|---|---|---|--:|---|")
    for i, r in enumerate(rows, 1):
        fmt = (lambda x: f"{x:.3f}") if r["hi"] < 2 else (lambda x: f"{x:.0f}")
        w(f"| {i} | {r['label']} | {r['owner']} | {fmt(r['lo'])} … {fmt(r['hi'])} | "
          f"{r['e_lo']:.0f} → {r['e_hi']:.0f} Wh | **{r['rank']:.0f} Wh** | "
          f"{r['t_lo'] / 60:.1f} → {r['t_hi'] / 60:.1f} dk |")
    w("")
    w("## Nasıl okunur")
    w("")
    w("- **Enerji farkı** sütunu, o parametrenin tek başına batarya boyutunu "
      "ne kadar değiştirebildiğidir. Batarya hücresi pahalı ve ağırdır; "
      "bu sütun doğrudan paraya ve kiloya çevrilir.")
    w("- **Süre** sütunu neredeyse hiç değişmiyorsa, o parametre yarış sırasını "
      "etkilemiyor demektir — çünkü 5 kW kuralı hızı zaten bağlıyor.")
    w("- Bir parametrenin aralığı dar görünüyorsa sebebi `params.yaml`'daki "
      "varsayımdır; ölçüm geldikçe aralık daralır ve bu tablo yeniden üretilir.")
    return OUT.write_text("\n".join(out) + "\n", encoding="utf-8") and 0 or (
        print(f"yazıldı: {OUT.relative_to(ROOT)}") or 0)


if __name__ == "__main__":
    sys.exit(main())
