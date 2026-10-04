#!/usr/bin/env python3
"""BOYUTLANDIRMA RAPORU — "ne alınmalı" sorusunun sayısal cevabı.

Bu dosya, deponun mekanik ve elektrik-elektronik ekiplerine GÖTÜRECEĞİ çıktıyı
üretir. Girdisi iki dosya:
    sim/model/params.yaml   — ölçülmemiş araç parametreleri, ARALIK olarak
    sim/track/gebze.yaml    — pist, şartnameden bilinen + varsayılan kısımlarıyla

Yöntem: tek bir "doğru" sayı üretmez. Parametre aralıklarını ve pist
senaryolarını tarar, her kombinasyon için turu simüle eder ve şunu sorar:

    "Hangi motor/batarya/sigorta, EN KÖTÜ makul dünyada bile yeter?"

Satın alma kararı bu sütuna bakılarak verilir. Tek nokta tahmini yerine
aralık vermek, elde veri yokken yapılabilecek en dürüst şeydir.

Kullanım:
    python3 sim/sizing.py             # raporu üret
    python3 sim/sizing.py --print     # ekrana bas, dosyaya yazma
"""
from __future__ import annotations

import argparse
import pathlib
import sys

import yaml
from dataclasses import replace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from lap import simulate                      # noqa: E402
from model.longitudinal import VehicleParams, kph  # noqa: E402
from track import track as track_mod          # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "generated" / "boyutlandirma_raporu.md"
PARAMS = ROOT / "sim" / "model" / "params.yaml"

GEAR_CANDIDATES = [3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0]
TORQUE_CANDIDATES = list(range(5, 61, 5))  # eşit aralık: 5..60 Nm
SCENARIOS = ["iyimser", "nominal", "kotumser"]
WEIGHT_CASES = {"hafif": "min", "nominal": "nominal", "agir": "max"}
ENERGY_MARGIN = 1.30  # %30 marj (mimari plan §7.1)


def load_params() -> dict:
    return yaml.safe_load(PARAMS.read_text(encoding="utf-8"))


def build_vehicle(cfg: dict, weight_key: str, gear: float, torque: float,
                  pessimistic: bool) -> VehicleParams:
    """Araç parametre kümesi kur.

    `pessimistic=True` ise her parametrenin ENERJİ/GÜÇ AÇISINDAN KÖTÜ ucu alınır:
    yüksek direnç, düşük verim, yüksek yardımcı tüketim. Boyutlandırma bu
    köşeye göre yapılır — aksi hâlde sahada "model tutmadı" denir.
    """
    def pick(name: str, bad: str, good: str) -> float:
        return float(cfg[name][bad if pessimistic else good])

    return VehicleParams(
        mass_kg=float(cfg["mass_kg"][weight_key]),
        crr=pick("crr", "max", "nominal"),
        cda_m2=pick("cda_m2", "max", "nominal"),
        wheel_radius_m=float(cfg["wheel_radius_m"]["nominal"]),
        gear_ratio=gear,
        eta_drivetrain=pick("eta_drivetrain", "min", "nominal"),
        eta_motor=pick("eta_motor", "min", "nominal"),
        eta_regen=pick("eta_regen", "min", "nominal"),
        aux_power_w=pick("aux_power_w", "max", "nominal"),
        max_motor_torque_nm=torque,
        power_limit_w=float(cfg["limits"]["power_target_w"]),
    )


def find_knee(times: list[tuple[float, float]], threshold_s_per_nm: float = 0.15) -> float:
    """Tur süresi–tork eğrisindeki 'diz' noktası.

    Daha büyük motor her zaman biraz daha hızlıdır, ama 5 kW kuralı yüzünden
    kazanç hızla sıfıra yaklaşır. Diz noktası, 'bundan sonrası boşa para'
    sınırıdır. Mühendislik tavsiyesi bu sayıdır — en büyük motor değil.
    """
    for (tq, t), (tq_next, t_next) in zip(times, times[1:]):
        gain_per_nm = (t - t_next) / (tq_next - tq)
        if gain_per_nm < threshold_s_per_nm:
            return tq
    return times[-1][0]


def analyse(cfg: dict, scenario: str, weight_label: str, weight_key: str) -> dict:
    trk = track_mod.load(scenario)

    # 1) En iyi dişli oranı: büyük bir motorla hangi oran en hızlıysa o.
    best_gear, best_time = GEAR_CANDIDATES[0], float("inf")
    for gear in GEAR_CANDIDATES:
        veh = build_vehicle(cfg, weight_key, gear, max(TORQUE_CANDIDATES), True)
        res = simulate(veh, trk)
        if res.race_time_s < best_time:
            best_gear, best_time = gear, res.race_time_s

    # 2) O oranda tork–süre eğrisi ve diz noktası.
    curve = []
    results = {}
    for tq in TORQUE_CANDIDATES:
        veh = build_vehicle(cfg, weight_key, best_gear, tq, True)
        res = simulate(veh, trk)
        curve.append((float(tq), res.race_time_s))
        results[tq] = res
    knee_tq = find_knee(curve)
    chosen = results[int(knee_tq)]

    return {
        "scenario": scenario,
        "weight": weight_label,
        "mass_kg": float(cfg["mass_kg"][weight_key]),
        "gear": best_gear,
        "torque_nm": knee_tq,
        "result": chosen,
        "curve": curve,
    }


def report(cfg: dict, rows: list[dict]) -> str:
    lim = cfg["limits"]
    worst = max(rows, key=lambda r: r["result"].energy_wh)
    worst_tq = max(rows, key=lambda r: r["torque_nm"])
    worst_pw = max(rows, key=lambda r: r["result"].peak_batt_power_w)
    slowest = max(rows, key=lambda r: r["result"].race_time_s)

    out: list[str] = []
    w = out.append
    w("<!-- OTOMATİK ÜRETİLDİ — sim/sizing.py. Elle düzenlemeyin. -->")
    w("# Boyutlandırma Raporu — Ne Alınmalı")
    w("")
    w("Kaynak: `sim/model/params.yaml` (araç parametre aralıkları) + "
      "`sim/track/gebze.yaml` (pist) + `sim/track/gebze_elevation.csv` "
      "(şartname Şekil 4'ten sayısallaştırılmış eğim profili).")
    w("")
    w("> **Bu rapor ölçüm değildir.** Hiçbir araç parametresi henüz ölçülmedi; "
      "hepsi aralık olarak tarandı. Amaç kesin sayı vermek değil, **sipariş "
      "verilebilecek alt sınırları** göstermektir. Parametreler kesinleştikçe "
      "`params.yaml` daraltılır ve bu rapor yeniden üretilir.")
    w("")
    w("## 1. Karar özeti — en kötü makul dünyaya göre")
    w("")
    w("| Bileşen | Gereken | Nereden çıktı |")
    w("|---|---|---|")
    w(f"| **Motor tepe torku** | **≥ {worst_tq['torque_nm']:.0f} Nm** (mil üzerinde) | "
      f"{worst_tq['scenario']} senaryo, {worst_tq['weight']} araç; bu değerin "
      f"üstünde her +1 Nm, 3 turda 0,15 s'den az kazandırıyor |")
    w(f"| **Motor tepe gücü** | **≥ {worst_pw['result'].peak_batt_power_w:.0f} W** "
      f"(batarya tarafı) | kural sınırı {lim['power_w']} W, yazılım hedefi "
      f"{lim['power_target_w']} W |")
    w(f"| **Motor devir aralığı** | **0 … {worst_tq['result'].peak_motor_rpm:.0f} rpm** | "
      f"{lim['speed_kph']} km/h tavanında, {worst_tq['gear']:.0f}:1 redüksiyonla |")
    w(f"| **Redüksiyon oranı** | **{min(r['gear'] for r in rows):.0f}:1 … "
      f"{max(r['gear'] for r in rows):.0f}:1** | senaryoya göre en iyi oran "
      f"aralığı; tasarım değişkeni |")
    w(f"| **Batarya enerjisi** | **≥ {worst['result'].energy_wh * ENERGY_MARGIN:.0f} Wh** "
      f"kullanılabilir | 3 tur {worst['result'].energy_wh:.0f} Wh + %30 marj |")
    w(f"| **Süreğen güç** | ~{worst['result'].mean_batt_power_w:.0f} W | "
      f"3 tur boyunca ortalama batarya gücü |")
    w("")
    w(f"En yavaş senaryoda 3 tur **{slowest['result'].race_time_s / 60:.1f} dakika** "
      f"sürüyor; sınır {lim['lap_time_budget_s'] / 60:.0f} dakika. "
      f"Zaman bütçesi {'RAHAT' if slowest['result'].race_time_s < lim['lap_time_budget_s'] else 'SIKIŞIK'} "
      f"— yani kısıt süre değil, **güç sınırı ve enerji**.")
    w("")

    w("## 2. Senaryo × araç ağırlığı taraması")
    w("")
    w("| Senaryo | Araç | Kütle | En iyi oran | Gereken tork | Tur süresi | 3 tur | "
      "Enerji (3 tur) | Tepe güç | Ort. hız | Rejen |")
    w("|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for r in rows:
        res = r["result"]
        w(f"| {r['scenario']} | {r['weight']} | {r['mass_kg']:.0f} kg | "
          f"{r['gear']:.0f}:1 | {r['torque_nm']:.0f} Nm | "
          f"{res.lap_time_s:.0f} s | {res.race_time_s / 60:.1f} dk | "
          f"{res.energy_wh:.0f} Wh | {res.peak_batt_power_w:.0f} W | "
          f"{kph(res.mean_speed_mps):.1f} km/h | {res.regen_wh:.0f} Wh |")
    w("")

    w("## 3. Elektrik tarafı — akım, sigorta, kablo")
    w("")
    w("Şartname B2 md. 4-g,k: taşınan RMS akım ≤ 5 × kesit(mm²), "
      "sigorta ≤ 7 × kesit(mm²). Ayrıca `V × I_sigorta ≤ 5 kW` olmalı (B2).")
    w("")
    w("| Nominal paket gerilimi | Tepe akım | Süreğen akım | "
      "Azami sigorta (5 kW kuralı) | Gereken kablo kesiti |")
    w("|--:|--:|--:|--:|--:|")
    pw_peak = worst_pw["result"].peak_batt_power_w
    pw_mean = worst["result"].mean_batt_power_w
    for v_nom in (float(cfg["pack_voltage_v"]["min"]),
                  float(cfg["pack_voltage_v"]["nominal"]),
                  float(cfg["pack_voltage_v"]["max"])):
        i_peak = pw_peak / v_nom
        i_mean = pw_mean / v_nom
        i_fuse_max = lim["power_w"] / v_nom
        mm2 = max(i_peak / 5.0, i_fuse_max / 7.0)
        w(f"| {v_nom:.0f} V | {i_peak:.1f} A | {i_mean:.1f} A | "
          f"{i_fuse_max:.1f} A | ≥ {mm2:.1f} mm² |")
    w("")
    w("> Yüksek gerilim seçmek akımı ve dolayısıyla kablo kesitini, sigortayı, "
      "kontaktör boyunu ve I²R ısısını düşürür. Ama 150 V alarm sınırı (B3 md. 9) "
      "ve izolasyon gereksinimleri yukarı doğru baskı yapar. Karar `[K-BATARYA]`.")
    w("")

    w("## 4. Tork–tur süresi eğrisi (nominal senaryo, nominal araç)")
    w("")
    w("Daha büyük motor her zaman biraz daha hızlıdır — ama 5 kW kuralı yüzünden "
      "kazanç hızla biter. **Diz noktasından sonrası boşa harcanan paradır.**")
    w("")
    w("| Motor tepe torku | 3 tur süresi | Bir öncekine göre kazanç |")
    w("|--:|--:|--:|")
    nom = next(r for r in rows if r["scenario"] == "nominal" and r["weight"] == "nominal")
    prev = None
    for tq, t in nom["curve"]:
        gain = "—" if prev is None else f"{prev - t:.1f} s"
        mark = "  ← **diz**" if tq == nom["torque_nm"] else ""
        w(f"| {tq:.0f} Nm{mark} | {t:.1f} s | {gain} |")
        prev = t
    w("")

    w("## 5. Rejeneratif frenleme ne kazandırır?")
    w("")
    w("Yukarıdaki tablo rejen YOK varsayımıyla (en kötü dünya) hesaplandı. "
      "Rejen açıldığında batarya ihtiyacı ne kadar düşüyor:  `[R-C4]`")
    w("")
    w("| Senaryo | Rejen yok | Rejen var | Kazanç |")
    w("|---|--:|--:|--:|")
    for sc in SCENARIOS:
        base = next(r for r in rows if r["scenario"] == sc and r["weight"] == "nominal")
        veh_regen = build_vehicle(cfg, "nominal", base["gear"], base["torque_nm"], True)
        veh_regen = replace(veh_regen, eta_regen=float(cfg["eta_regen"]["nominal"]),
                            regen_enabled=True)
        res = simulate(veh_regen, track_mod.load(sc))
        saved = base["result"].energy_wh - res.energy_wh
        pct = saved / base["result"].energy_wh * 100.0
        w(f"| {sc} | {base['result'].energy_wh:.0f} Wh | {res.energy_wh:.0f} Wh | "
          f"{saved:.0f} Wh (%{pct:.0f}) |")
    w("")
    w("> Rejen, batarya kapasitesini küçültmenin en ucuz yoludur; ama motor "
      "sürücüsünün rejen desteği `[K-14]`'e ve BYS'nin şarj akımı limitine (CCL) "
      "bağlıdır. Sıfır kabul edip boyutlandırmak güvenli taraftır.")
    w("")
    w("## 6. Bu raporun güvenilmediği yerler")
    w("")
    w("| Belirsizlik | Etkisi | Nasıl kapanır |")
    w("|---|---|---|")
    w("| Viraj yarıçapları ve konumları varsayım | tur süresi ve tepe tork | "
      "**GPS koordinatlarını talep et** (B1 md. 4.1.1-e) `[A-S1]` |")
    w("| Kasis sayısı/konumu organizasyonca belirleniyor | tur süresi, rejen | "
      "yarış haftası öncesi teyit; senaryo taraması bunu zaten kapsıyor |")
    w("| Eğim profili grafikten sayısallaştırıldı | eğim enerjisi (±%3) | "
      "GPS yükseklik verisi gelince `extract_track_profile.py` emekliye ayrılır |")
    w("| Motor verim haritası yok, sabit verim varsayıldı | enerji ±%10 | "
      "motor seçildikten sonra gerçek harita girilir `[K-14]` |")
    w("| Lastik C_rr ve kabuk C_d·A ölçülmedi | enerji, tepe güç | "
      "lastik seçimi + CFD/rüzgâr tüneli ya da yuvarlanma testi |")
    w("| Rejen stratejisi basit modellendi | geri kazanım ±%50 | "
      "motor sürücüsü seçildikten sonra ölçülür `[R-C4]` |")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--print", action="store_true", dest="to_stdout")
    args = ap.parse_args()

    cfg = load_params()
    rows = [analyse(cfg, sc, label, key)
            for sc in SCENARIOS
            for label, key in WEIGHT_CASES.items()]
    text = report(cfg, rows)

    if args.to_stdout:
        print(text)
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(text, encoding="utf-8")
        print(f"yazıldı: {OUT.relative_to(ROOT)}")
        worst = max(rows, key=lambda r: r["result"].energy_wh)
        tq = max(r["torque_nm"] for r in rows)
        print(f"  en kötü dünya: {worst['result'].energy_wh:.0f} Wh / 3 tur, "
              f"gereken tepe tork {tq:.0f} Nm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
