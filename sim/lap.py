"""Tur simülatörü — yarı-statik (quasi-steady-state) hız profili çözücüsü.

NE YAPAR: Pist boyunca "fizik ve kurallar izin verdiği ölçüde en hızlı" hız
profilini bulur, sonra o profili sürmenin ne kadar sürdüğünü ve ne kadar enerji
yediğini hesaplar.

NEDEN BÖYLE: Üç geçişli klasik yöntem, sürücü modeline ihtiyaç duymadan
tekrarlanabilir sonuç verir — aynı girdi her zaman aynı tur süresini verir.
Bu, parametre taraması ve CI regresyon testi için şart.

    1) TAVAN     : her noktada izin verilen hız (şartname + viraj + kasis)
    2) GERİ GEÇİŞ: viraja girmeden önce frenlemeye başla
    3) İLERİ GEÇİŞ: çıkışta mevcut tork/güç ne kadar izin veriyorsa o kadar hızlan

Sıralama süre bazlı olduğu için (B5 md. 3.1-c) hedef "en az enerji" değil,
"enerji yeterken en hızlı"dır. Bu çözücü tam olarak onu modeller.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from model.longitudinal import (
    VehicleParams, battery_power_w, max_tractive_force, motor_speed_rad_s,
    motor_torque_nm, resistive_force, wh,
)
from track.track import Track


@dataclass
class LapResult:
    lap_time_s: float
    race_time_s: float          # 3 tur
    energy_wh: float            # 3 tur, net (rejen düşülmüş)
    energy_per_lap_wh: float
    peak_batt_power_w: float
    mean_batt_power_w: float
    peak_motor_torque_nm: float
    peak_motor_speed_rad_s: float
    peak_speed_mps: float
    mean_speed_mps: float
    regen_wh: float
    v_profile: list[float]

    @property
    def peak_motor_rpm(self) -> float:
        return self.peak_motor_speed_rad_s * 60.0 / (2 * math.pi)


def solve_speed_profile(p: VehicleParams, track: Track) -> list[float]:
    """Pist boyunca ulaşılabilir en yüksek hız profilini döndürür (m/s)."""
    n = len(track.v_limit_mps)
    ds = track.ds
    v = list(track.v_limit_mps)

    # --- Geri geçiş: frenleme. Pist kapalı halka olduğu için iki tur dolaşılır.
    for _ in range(2):
        for k in range(n * 2):
            i = (n - 1 - (k % n)) % n
            j = (i + 1) % n
            slope = track.slope_rad[j]
            # Fren + hava/yuvarlanma direnci birlikte yavaşlatır; eğim yardım/engel.
            a_dec = p.brake_decel_mps2 + resistive_force(p, v[j], slope) / p.mass_kg
            a_dec = max(a_dec, 0.5)
            v_allowed = math.sqrt(max(0.0, v[j] ** 2 + 2.0 * a_dec * ds))
            if v_allowed < v[i]:
                v[i] = v_allowed

    # --- İleri geçiş: hızlanma. Mevcut tork/güç ne kadarına izin veriyorsa.
    #
    # DİKKAT: güç sınırı adımın BAŞINDAKİ hıza göre uygulanırsa, 5 m'lik adımda
    # hız epey arttığı için adım ORTASINDAKİ güç sınırı aşar. Bu, raporda
    # "tepe güç 6,5 kW" gibi kural dışı bir sonuç üretir. O yüzden ortalama hız
    # üzerinden sabit nokta yinelemesiyle çözülür (3 yineleme yeterli yakınsıyor).
    for _ in range(2):
        for k in range(n * 2):
            i = k % n
            j = (i + 1) % n
            slope = track.slope_rad[i]
            v_avg = max(v[i], 0.5)
            v_reach = v[i]
            for _ in range(3):
                f_trac = max_tractive_force(p, v_avg)
                f_net = f_trac - resistive_force(p, v_avg, slope)
                v_reach = math.sqrt(max(0.0, v[i] ** 2 + 2.0 * f_net / p.mass_kg * ds))
                v_avg = max(0.5 * (v[i] + v_reach), 0.5)
            if v_reach < v[j]:
                v[j] = v_reach
    return v


def simulate(p: VehicleParams, track: Track) -> LapResult:
    """Bir tur koş, 3 turluk yarış sonucunu da döndür."""
    v = solve_speed_profile(p, track)
    n = len(v)
    ds = track.ds

    t_total = 0.0
    e_total = 0.0
    e_regen = 0.0
    peak_p = 0.0
    peak_tq = 0.0
    peak_w = 0.0

    for i in range(n):
        j = (i + 1) % n
        v_mid = max(0.5 * (v[i] + v[j]), 0.5)
        dt = ds / v_mid
        t_total += dt

        a = (v[j] ** 2 - v[i] ** 2) / (2.0 * ds)
        f_req = p.mass_kg * a + resistive_force(p, v_mid, track.slope_rad[i])
        p_batt = battery_power_w(p, f_req, v_mid)

        e_total += p_batt * dt
        if p_batt < 0.0:
            e_regen -= p_batt * dt
        peak_p = max(peak_p, p_batt)
        peak_tq = max(peak_tq, motor_torque_nm(p, max(f_req, 0.0)))
        peak_w = max(peak_w, motor_speed_rad_s(p, v_mid))

    laps = track.laps
    return LapResult(
        lap_time_s=t_total,
        race_time_s=t_total * laps,
        energy_wh=wh(e_total) * laps,
        energy_per_lap_wh=wh(e_total),
        peak_batt_power_w=peak_p,
        mean_batt_power_w=e_total / t_total,
        peak_motor_torque_nm=peak_tq,
        peak_motor_speed_rad_s=peak_w,
        peak_speed_mps=max(v),
        mean_speed_mps=track.length_m / t_total,
        regen_wh=wh(e_regen) * laps,
        v_profile=v,
    )
