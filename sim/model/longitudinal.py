"""Boyuna dinamik modeli — FİZİK ÇEKİRDEĞİ.

Mimari planı §7.1'in kodu. Tek bir denklemi çözer:

    m·(dv/dt) = F_tahrik − F_yuvarlanma − F_aero − F_eğim − F_fren

ALTIN KURAL (simülasyon tarafı): bu dosya SAATTEN BAĞIMSIZDIR.
`time.sleep()`, ekran, tuş okuma, rastgelelik yoktur. Aynı kod üç hızda koşar:
  * gerçek zamanlı  — sürücü döngüde simülatör
  * 1000x hızlı     — parametre taraması / strateji optimizasyonu
  * tek adım        — CI regresyon testi

Bu, firmware tarafındaki "uygulama katmanında satıcı başlığı geçmez" kuralının
simülasyon karşılığıdır: fizik, kendisini kimin çağırdığını bilmez.

Birimler: SI (m, s, kg, N, W, rad). Dışarıya km/h veya Wh çeviren yardımcılar var.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

G = 9.80665
RHO_AIR = 1.20  # kg/m^3, ~20 °C deniz seviyesi (pist 177 m, fark ihmal edilebilir)


@dataclass(frozen=True)
class VehicleParams:
    """Aracın fiziksel tanımı. Hiçbiri ölçülmüş değil — bkz. sim/model/params.yaml."""

    mass_kg: float = 250.0
    crr: float = 0.013
    cda_m2: float = 0.38
    wheel_radius_m: float = 0.26
    gear_ratio: float = 5.5
    eta_drivetrain: float = 0.93
    eta_motor: float = 0.88
    eta_regen: float = 0.55
    aux_power_w: float = 25.0
    max_motor_torque_nm: float = 30.0
    power_limit_w: float = 4500.0   # yazılım hedefi (kural 5000)
    brake_decel_mps2: float = 4.0   # mekanik frenin sağlayabildiği yavaşlama
    regen_enabled: bool = True


# --------------------------------------------------------------------------
#  Kuvvetler — hepsi saf fonksiyon: aynı girdi, her zaman aynı çıktı.
# --------------------------------------------------------------------------

def rolling_force(p: VehicleParams, slope_rad: float) -> float:
    """F_yuvarlanma = C_rr · m · g · cos(θ). Hızdan bağımsız, sabit 'vergi'."""
    return p.crr * p.mass_kg * G * math.cos(slope_rad)


def aero_force(p: VehicleParams, v: float) -> float:
    """F_aero = ½ · ρ · C_d·A · v². Hız iki katına çıkınca DÖRT katına çıkar."""
    return 0.5 * RHO_AIR * p.cda_m2 * v * v


def grade_force(p: VehicleParams, slope_rad: float) -> float:
    """F_eğim = m · g · sin(θ). Yokuş yukarı pozitif, aşağı NEGATİF (bedava hız)."""
    return p.mass_kg * G * math.sin(slope_rad)


def resistive_force(p: VehicleParams, v: float, slope_rad: float) -> float:
    """Araca karşı koyan toplam kuvvet (N). Tahrik bunu yenmek zorunda."""
    return rolling_force(p, slope_rad) + aero_force(p, v) + grade_force(p, slope_rad)


def max_tractive_force(p: VehicleParams, v: float) -> float:
    """Tekerlekte üretilebilen en büyük itiş kuvveti (N).

    İKİ sınır vardır ve hangisi küçükse o bağlar:
      * TORK sınırı  — düşük hızda bağlar (kalkış)
      * GÜÇ sınırı   — yüksek hızda bağlar (5 kW kuralı)
    Bu iki rejimin kesiştiği hız, dişli oranı seçiminin asıl konusudur.
    """
    f_torque = (p.max_motor_torque_nm * p.gear_ratio * p.eta_drivetrain
                / p.wheel_radius_m)
    if v < 0.1:
        return f_torque
    # Güç sınırı batarya tarafında tanımlıdır ve YARDIMCI TÜKETİMİ DE KAPSAR:
    # kural toplam elektriksel güce bakıyor, yalnızca tahrike değil. Far, fan ve
    # ekran açıkken tahrike kalan bütçe o kadar azalır. Sınırlayıcı bunu hesaba
    # katmazsa 5 kW kuralı tam gazda ~%1,5 aşılır — telemetride görünür, ceza gelir.
    traction_budget_w = max(0.0, p.power_limit_w - p.aux_power_w)
    f_power = traction_budget_w * p.eta_motor * p.eta_drivetrain / v
    return min(f_torque, f_power)


def battery_power_w(p: VehicleParams, f_traction: float, v: float) -> float:
    """Tekerlekteki kuvvet ve hızdan BATARYA gücünü (W) verir.

    5 kW kuralı bu sayıya bakar — tekerlekteki güce değil. Pozitif = deşarj.
    Negatif tahrik kuvveti (yavaşlama) rejen açıksa geri kazanım sağlar.
    """
    p_wheel = f_traction * v
    if p_wheel >= 0.0:
        return p_wheel / (p.eta_motor * p.eta_drivetrain) + p.aux_power_w
    if not p.regen_enabled:
        return p.aux_power_w
    return p_wheel * p.eta_regen * p.eta_drivetrain + p.aux_power_w


def motor_torque_nm(p: VehicleParams, f_traction: float) -> float:
    """Tekerlek kuvvetinden motor miline düşen tork (Nm) — motor seçiminin girdisi."""
    return f_traction * p.wheel_radius_m / (p.gear_ratio * p.eta_drivetrain)


def motor_speed_rad_s(p: VehicleParams, v: float) -> float:
    """Araç hızından motor açısal hızı (rad/s) — devir aralığının girdisi."""
    return v / p.wheel_radius_m * p.gear_ratio


# --------------------------------------------------------------------------
#  Zaman adımlı model — sürücü-döngüde ve HIL için.
# --------------------------------------------------------------------------

@dataclass
class PlantState:
    v: float = 0.0        # m/s
    s: float = 0.0        # m, pist üzerinde kat edilen yol
    energy_j: float = 0.0  # J, bataryadan NET çekilen (rejen düşülmüş)
    t: float = 0.0        # s


class LongitudinalPlant:
    """Zaman adımlı araç modeli.

    `step(dt, ...)` tek giriş noktasıdır. dt'yi kim verirse versin — gerçek
    zamanlı döngü, hızlandırılmış optimizasyon, ya da tek adımlık test — model
    aynı davranır.
    """

    def __init__(self, params: VehicleParams, state: PlantState | None = None):
        self.p = params
        self.state = state or PlantState()

    def step(self, dt: float, throttle: float, brake: float,
             slope_rad: float = 0.0) -> dict:
        """Bir adım ilerlet. throttle/brake 0..1 arası."""
        p, st = self.p, self.state
        throttle = min(max(throttle, 0.0), 1.0)
        brake = min(max(brake, 0.0), 1.0)

        f_drive = throttle * max_tractive_force(p, st.v)
        f_brake = brake * p.brake_decel_mps2 * p.mass_kg
        f_res = resistive_force(p, st.v, slope_rad)

        f_net = f_drive - f_brake - f_res
        a = f_net / p.mass_kg

        v_new = max(0.0, st.v + a * dt)
        st.s += 0.5 * (st.v + v_new) * dt
        st.v = v_new
        st.t += dt

        p_batt = battery_power_w(p, f_drive, st.v)
        st.energy_j += p_batt * dt

        return {
            "t": st.t, "s": st.s, "v": st.v, "a": a,
            "f_drive": f_drive, "f_res": f_res,
            "p_batt_w": p_batt,
            "motor_torque_nm": motor_torque_nm(p, f_drive),
            "motor_speed_rad_s": motor_speed_rad_s(p, st.v),
        }


def kph(v_mps: float) -> float:
    return v_mps * 3.6


def mps(v_kph: float) -> float:
    return v_kph / 3.6


def wh(energy_j: float) -> float:
    return energy_j / 3600.0
