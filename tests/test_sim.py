#!/usr/bin/env python3
"""Simülasyon regresyon testleri — mimari planı §6.7'deki `sim` CI işi.

Model bir kez doğru çalışıp sonra sessizce bozulursa, yanlış motor sipariş
edilir. Bu testler modeli üç şekilde bağlar:

  1. FİZİK  — elle hesaplanabilir bir durumda model elle hesabı tutturmalı.
  2. KURAL  — çözülen hız profili 5 kW sınırını hiçbir noktada aşmamalı.
  3. YÖN    — ağır araç hafiften çok enerji yemeli (işaret testleri).
  4. ÇAPA   — tur süresi ve enerji, bilinen bantta kalmalı (regresyon).
"""
from __future__ import annotations

import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "sim"))

from dataclasses import replace  # noqa: E402

from lap import simulate, solve_speed_profile  # noqa: E402
from model.longitudinal import (  # noqa: E402
    RHO_AIR, G, LongitudinalPlant, VehicleParams, aero_force, battery_power_w,
    kph, mps, resistive_force, rolling_force,
)
from track import track as track_mod  # noqa: E402

checks = 0
fails = 0


def check(cond: bool, label: str) -> None:
    global checks, fails
    checks += 1
    if not cond:
        fails += 1
        print(f"  FAIL  {label}")


def near(a: float, b: float, rel: float = 0.02) -> bool:
    return abs(a - b) <= rel * max(abs(b), 1e-9)


def test_forces_match_hand_calculation() -> None:
    """Elle hesap: m=250, C_rr=0,015, C_d·A=0,35, v=40 km/h, düz zemin."""
    p = VehicleParams(mass_kg=250.0, crr=0.015, cda_m2=0.35)
    v = mps(40.0)

    check(near(rolling_force(p, 0.0), 0.015 * 250 * G), "yuvarlanma kuvveti")
    check(near(aero_force(p, v), 0.5 * RHO_AIR * 0.35 * v * v), "aerodinamik kuvvet")
    check(near(resistive_force(p, v, 0.0), 36.8 + 25.9, rel=0.03),
          "toplam direnç ~62,7 N")

    # Sabit hızda tahrik = direnç; tekerlekteki güç = F·v
    f = resistive_force(p, v, 0.0)
    check(near(f * v, 696.0, rel=0.03), "tekerlekteki güç ~696 W")


def test_grade_force_sign() -> None:
    """Yokuş aşağı eğim kuvveti NEGATİF olmalı — bedava hız."""
    p = VehicleParams()
    up = resistive_force(p, 10.0, math.radians(3))
    flat = resistive_force(p, 10.0, 0.0)
    down = resistive_force(p, 10.0, math.radians(-3))
    check(up > flat > down, "eğim işareti: yukarı > düz > aşağı")
    check(down < 0.0 or down < flat, "yokuş aşağı direnç azalıyor")


def test_power_limit_never_exceeded() -> None:
    """Kural: hiçbir noktada batarya gücü 5 kW'ı aşamaz.  [R-A7]"""
    trk = track_mod.load("nominal")
    p = VehicleParams(max_motor_torque_nm=60.0, power_limit_w=4500.0, aux_power_w=65.0)
    v = solve_speed_profile(p, trk)
    worst = 0.0
    for i in range(len(v)):
        j = (i + 1) % len(v)
        v_mid = max(0.5 * (v[i] + v[j]), 0.5)
        a = (v[j] ** 2 - v[i] ** 2) / (2.0 * trk.ds)
        f = p.mass_kg * a + resistive_force(p, v_mid, trk.slope_rad[i])
        worst = max(worst, battery_power_w(p, f, v_mid))
    check(worst <= 5000.0, f"tepe güç 5 kW altında (ölçülen {worst:.0f} W)")
    check(worst <= 4600.0, f"tepe güç hedefin ~%2 yakınında (ölçülen {worst:.0f} W)")


def test_speed_limit_respected() -> None:
    trk = track_mod.load("nominal")
    p = VehicleParams(max_motor_torque_nm=60.0)
    v = solve_speed_profile(p, trk)
    check(max(v) <= trk.speed_limit_mps + 1e-6,
          f"50 km/h tavanı aşılmıyor (ölçülen {kph(max(v)):.1f} km/h)")


def test_heavier_uses_more_energy() -> None:
    trk = track_mod.load("nominal")
    base = VehicleParams(max_motor_torque_nm=40.0)
    light = simulate(replace(base, mass_kg=180.0), trk)
    heavy = simulate(replace(base, mass_kg=320.0), trk)
    check(heavy.energy_wh > light.energy_wh, "ağır araç daha çok enerji yiyor")
    check(heavy.race_time_s >= light.race_time_s, "ağır araç daha yavaş")


def test_worse_aero_uses_more_energy() -> None:
    trk = track_mod.load("nominal")
    base = VehicleParams(max_motor_torque_nm=40.0)
    slick = simulate(replace(base, cda_m2=0.25), trk)
    brick = simulate(replace(base, cda_m2=0.55), trk)
    check(brick.energy_wh > slick.energy_wh, "kötü aerodinamik daha çok enerji")


def test_regen_saves_energy() -> None:
    trk = track_mod.load("kotumser")
    base = VehicleParams(max_motor_torque_nm=40.0)
    off = simulate(replace(base, regen_enabled=False), trk)
    on = simulate(replace(base, regen_enabled=True, eta_regen=0.55), trk)
    check(on.energy_wh < off.energy_wh, "rejen enerji kazandırıyor")
    check(on.regen_wh > 0.0, "rejen enerjisi sıfırdan büyük")


def test_plant_is_clock_independent() -> None:
    """ALTIN KURAL: aynı fizik, farklı dt ile aynı sonucu vermeli."""
    p = VehicleParams(max_motor_torque_nm=40.0)
    out = {}
    for dt in (0.01, 0.001):
        plant = LongitudinalPlant(p)
        steps = int(10.0 / dt)
        for _ in range(steps):
            plant.step(dt, throttle=1.0, brake=0.0)
        out[dt] = (plant.state.v, plant.state.s)
    check(near(out[0.01][0], out[0.001][0], rel=0.01), "10 s sonra hız dt'den bağımsız")
    check(near(out[0.01][1], out[0.001][1], rel=0.01), "10 s sonra yol dt'den bağımsız")


def test_track_matches_published_stats() -> None:
    """Pist profili, şartname Şekil 4'te yayımlanan istatistikleri tutturmalı."""
    trk = track_mod.load("nominal")
    check(near(trk.length_m, 1370.0), "pist uzunluğu 1370 m")
    check(trk.laps == 3, "3 tur")
    check(min(trk.elevation_m) > 173.4 and min(trk.elevation_m) < 174.6,
          f"minimum irtifa ~174 m (ölçülen {min(trk.elevation_m):.1f})")
    check(max(trk.elevation_m) > 178.4 and max(trk.elevation_m) < 179.6,
          f"maksimum irtifa ~179 m (ölçülen {max(trk.elevation_m):.1f})")
    check(abs(trk.ascent_per_lap_m - 11.8) / 11.8 < 0.20,
          f"tur başına tırmanış ~11,8 m (ölçülen {trk.ascent_per_lap_m:.1f})")


def test_lap_time_regression_anchor() -> None:
    """ÇAPA: nominal senaryo/nominal araçta sonuç bilinen bantta kalmalı.

    Bant bilerek geniş — amaç ondalık kovalamak değil, modelin sessizce
    bambaşka bir cevaba kaymasını yakalamak.
    """
    trk = track_mod.load("nominal")
    p = VehicleParams(mass_kg=250.0, max_motor_torque_nm=35.0, gear_ratio=4.0,
                      aux_power_w=65.0, crr=0.018, cda_m2=0.55,
                      eta_motor=0.80, eta_drivetrain=0.88, regen_enabled=False)
    r = simulate(p, trk)
    check(100.0 < r.lap_time_s < 140.0, f"tur süresi 100-140 s (ölçülen {r.lap_time_s:.0f})")
    check(180.0 < r.energy_wh < 330.0, f"3 tur enerji 180-330 Wh (ölçülen {r.energy_wh:.0f})")
    check(r.race_time_s < 1200.0, "3 tur 20 dakika sınırının altında")
    check(30.0 < kph(r.mean_speed_mps) < 50.0,
          f"ortalama hız 30-50 km/h (ölçülen {kph(r.mean_speed_mps):.1f})")


def main() -> int:
    for fn in list(globals().values()):
        if callable(fn) and getattr(fn, "__name__", "").startswith("test_"):
            fn()
    print(f"{'sim':<28} {checks:3d} kontrol, {fails} hata")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
