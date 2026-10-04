"""Pist modeli — mimari planı §7.2.

Pisti, modelin tüketebileceği iki fonksiyona indirger:
    slope_rad_at(s)   -> o noktadaki eğim (radyan)
    v_limit_at(s)     -> o noktada izin verilen en yüksek hız (m/s)

Hız tavanı üç kaynaktan gelir ve EN KÜÇÜĞÜ geçerlidir:
    * şartname sınırı (50 km/h)
    * viraj sınırı: v = sqrt(µ · g · R)   — enine ivme tutunmayı aşamaz
    * kasis sınırı
"""
from __future__ import annotations

import csv
import math
import pathlib
from dataclasses import dataclass, field

import yaml

HERE = pathlib.Path(__file__).resolve().parent
G = 9.80665


@dataclass
class Track:
    name: str
    length_m: float
    laps: int
    speed_limit_mps: float
    s_grid: list[float]
    elevation_m: list[float]
    slope_rad: list[float] = field(default_factory=list)
    v_limit_mps: list[float] = field(default_factory=list)

    @property
    def ds(self) -> float:
        return self.s_grid[1] - self.s_grid[0]

    def slope_rad_at(self, s: float) -> float:
        i = int((s % self.length_m) / self.ds) % len(self.slope_rad)
        return self.slope_rad[i]

    def v_limit_at(self, s: float) -> float:
        i = int((s % self.length_m) / self.ds) % len(self.v_limit_mps)
        return self.v_limit_mps[i]

    @property
    def ascent_per_lap_m(self) -> float:
        d = [self.elevation_m[i + 1] - self.elevation_m[i]
             for i in range(len(self.elevation_m) - 1)]
        return sum(x for x in d if x > 0)


def load(scenario: str = "nominal", yaml_path: pathlib.Path | None = None) -> Track:
    """Pisti yükle ve verilen senaryoya göre hız tavanı profilini kur."""
    yaml_path = yaml_path or (HERE / "gebze.yaml")
    cfg = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    sc = cfg["scenarios"][scenario]

    rows = []
    with (HERE / cfg["elevation"]["profile_csv"]).open(encoding="utf-8") as fh:
        for row in csv.reader(r for r in fh if not r.startswith("#")):
            if row and row[0] != "mesafe_m":
                rows.append((float(row[0]), float(row[1])))
    s_grid = [r[0] for r in rows]
    elev = [r[1] for r in rows]
    length = float(cfg["length_m"]["value"])
    ds = s_grid[1] - s_grid[0]

    # Eğim: merkezî fark, pist kapalı halka olduğu için dairesel.
    n = len(elev)
    slope = []
    for i in range(n):
        de = elev[(i + 1) % n] - elev[(i - 1) % n]
        slope.append(math.atan2(de, 2 * ds))

    v_cap = float(cfg["speed_limit_kph"]["value"]) / 3.6
    v_limit = [v_cap] * n

    mu = float(sc["grip_mu"])
    rscale = float(sc["corner_radius_scale"])
    for c in cfg["corners"]["list"]:
        radius = float(c["radius_m"]) * rscale
        v_corner = math.sqrt(mu * G * radius)
        # Viraj, yarıçapıyla orantılı bir yay boyunca etkilidir (kaba model).
        half = max(ds, radius * 0.9)
        i0 = int(((c["s_m"] - half) % length) / ds)
        i1 = int(((c["s_m"] + half) % length) / ds)
        idx = range(i0, i1 + 1) if i0 <= i1 else list(range(i0, n)) + list(range(i1 + 1))
        for i in idx:
            v_limit[i % n] = min(v_limit[i % n], v_corner)

    bump_speed = float(cfg["bumps"]["pass_speed_kph"]) / 3.6
    bumps = cfg["bumps"]["list"][: int(sc["bump_count"])]
    for b in bumps:
        i0 = int(((b["s_m"] - 6.0) % length) / ds)
        i1 = int(((b["s_m"] + 6.0) % length) / ds)
        for i in range(i0, i1 + 1):
            v_limit[i % n] = min(v_limit[i % n], bump_speed)

    return Track(
        name=cfg["name"], length_m=length, laps=int(cfg["laps_required"]["value"]),
        speed_limit_mps=v_cap, s_grid=s_grid, elevation_m=elev,
        slope_rad=slope, v_limit_mps=v_limit,
    )
