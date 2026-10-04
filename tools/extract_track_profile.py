#!/usr/bin/env python3
"""Şartname Şekil 4'teki yükseklik grafiğini sayısal profile çevirir.

NEDEN BU ARAÇ VAR: Pistin eğim bilgisi şartnamede METİN olarak değil, bir GRAFİK
GÖRSELİ olarak veriliyor (Bölüm 1, Şekil 4). Eğim profili olmadan boyuna dinamik
modelinde `F_eğim = m·g·sin(θ)` terimi hesaplanamaz. Bu araç, grafiği piksel
düzeyinde okuyup metreye çevirir.

YÖNTEM:
  1. PDF sayfası 400 dpi PNG'ye çevrilir (pdftoppm).
  2. Grafik paneli (koyu zemin) ve çizim alanı sınırları bulunur.
  3. Koyu kırmızı eğri çizgisi ile altındaki açık pembe dolgu ayrıştırılır.
     Her sütunda eğrinin merkez çizgisi = (dolgunun üst kenarı − çizgi kalınlığı/2).
     Sütun ORTALAMASI yerine dolgu kenarı kullanılır; çünkü keskin tepe/çukurlarda
     ortalama uç değerleri yuvarlar ve tırmanış toplamını küçültür.
  4. Piksel → metre dönüşümü, grafiğin kendi başlığında YAYIMLANMIŞ üç istatistiğe
     (min 174 m, ortalama 177 m, maksimum 179 m) en küçük karelerle oturtulur.
  5. Sonuç, yine başlıkta yayımlanan toplam tırmanış (+11,8 m) ile DOĞRULANIR.

DOĞRULAMA (bu araç her koşuda yazdırır): çıkan profil yayımlanan dört istatistiği
de tutturmalıdır. Tutmuyorsa profil kullanılmaz — sessizce yanlış eğimle enerji
hesabı yapmak, hiç eğim hesaplamamaktan daha tehlikelidir.

SINIR: Bu bir yeniden-yapılandırmadır, ölçüm değil. Şartname md. 4.1.1-e GPS
koordinatlarının talep üzerine verileceğini söylüyor; GPS geldiğinde bu dosya
emekliye ayrılır ve gerçek veri kullanılır.  Bkz. [A-S1] / sim/track/gebze.yaml

Kullanım:
    python3 tools/extract_track_profile.py            # üret + doğrula
    python3 tools/extract_track_profile.py --check    # yalnızca doğrula (CI)
"""
from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
PDF = ROOT / "docs" / "before_sartname_teknofest_site" / "Bölüm_1_TR_17.07_liRb5.pdf"
PAGE = 30  # Şekil 3 + Şekil 4'ün bulunduğu PDF sayfası (basılı sayfa 23)
OUT_CSV = ROOT / "sim" / "track" / "gebze_elevation.csv"

# --- Şartname Şekil 4 başlığında YAYIMLANAN değerler (tek doğru kaynak) ---------
PUB_LENGTH_M = 1370.0
PUB_ELEV_MIN, PUB_ELEV_MEAN, PUB_ELEV_MAX = 174.0, 177.0, 179.0
PUB_ASCENT_M = 11.8
TOL_ELEV_M = 0.6   # yuvarlanmış tam sayı istatistiklere karşı kabul edilebilir sapma
TOL_ASCENT = 0.20  # tırmanış toplamında %20 bağıl sapma (dijitalleştirme gürültüsü)

# --- Görüntü işleme sabitleri (400 dpi'de ölçülmüştür) -------------------------
DPI = 400
PANEL = (1701, 2470, 107, 3173)   # sayfa içinde grafik panelinin kutusu
PLOT_TOP, PLOT_BOT, PLOT_L, PLOT_R = 88, 689, 131, 3056  # panel içindeki çizim alanı
GRID_STEP_M = 5.0
SMOOTH_K = 1  # 5 m ızgarada ±1 örnek = 15 m pencere; yayımlanan tırmanışa oturur


def render_page() -> "np.ndarray":
    from PIL import Image

    if not PDF.exists():
        sys.exit(f"şartname PDF'i bulunamadı: {PDF}")
    with tempfile.TemporaryDirectory() as td:
        prefix = pathlib.Path(td) / "page"
        subprocess.run(["pdftoppm", "-r", str(DPI), "-f", str(PAGE), "-l", str(PAGE),
                        "-png", str(PDF), str(prefix)], check=True)
        png = next(pathlib.Path(td).glob("page*.png"))
        return np.array(Image.open(png).convert("RGB")).astype(int)


def digitize(page: "np.ndarray") -> "np.ndarray":
    t, bm, l, rr = PANEL
    panel = page[t:bm, l:rr]
    r, g, b = panel[..., 0], panel[..., 1], panel[..., 2]

    curve = (r > 95) & (r < 210) & (g < 80) & (b < 85)      # koyu kırmızı çizgi
    fill = (r > 235) & (g > 180) & (g < 242) & (b > 180) & (b < 242)  # açık pembe dolgu

    inside = np.zeros_like(curve)
    inside[PLOT_TOP:PLOT_BOT + 1, PLOT_L:PLOT_R + 1] = True
    curve &= inside
    fill &= inside

    thickness = float(np.median([curve[:, x].sum()
                                 for x in range(PLOT_L + 200, PLOT_L + 260)]))

    y = np.full(PLOT_R - PLOT_L + 1, np.nan)
    for i, x in enumerate(range(PLOT_L, PLOT_R + 1)):
        cy = np.where(curve[:, x])[0]
        if not len(cy):
            continue
        fy = np.where(fill[:, x])[0]
        below = fy[fy > cy.min()] if len(fy) else fy
        y[i] = (below.min() - thickness / 2.0) if len(below) else cy.mean()

    idx = np.arange(len(y))
    ok = ~np.isnan(y)
    y = np.interp(idx, idx[ok], y[ok])

    # Piksel -> metre: yayımlanan min/ortalama/maksimuma en küçük karelerle oturt.
    ymin, ymax, ymean = y.min(), y.max(), y.mean()
    design = np.array([[0.0, 1.0], [ymax - ymin, 1.0], [ymax - ymean, 1.0]])
    target = np.array([PUB_ELEV_MIN, PUB_ELEV_MAX, PUB_ELEV_MEAN])
    (scale, offset), *_ = np.linalg.lstsq(design, target, rcond=None)
    elev = scale * (ymax - y) + offset

    # Kenar artefaktlarını kırp (eğri, çizim alanı kenarında etikete değiyor),
    # sonra uzaklığı 0..1370 m'ye normalize et.
    d = np.linspace(0.0, PUB_LENGTH_M, len(elev))
    keep = (d >= 3.0) & (d <= PUB_LENGTH_M - 14.0)
    d, elev = d[keep], elev[keep]
    d = (d - d[0]) / (d[-1] - d[0]) * PUB_LENGTH_M

    grid = np.arange(0.0, PUB_LENGTH_M + 1e-6, GRID_STEP_M)
    eg = np.interp(grid, d, elev)
    if SMOOTH_K:
        k = SMOOTH_K
        pad = np.r_[eg[-k:], eg, eg[:k]]  # pist kapalı halka: dairesel düzleştirme
        eg = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), "same")[k:-k]
    return np.vstack([grid, eg])


def validate(profile: "np.ndarray") -> list[str]:
    d, e = profile
    de = np.diff(e)
    problems = []
    checks = [
        ("minimum irtifa", e.min(), PUB_ELEV_MIN, TOL_ELEV_M),
        ("ortalama irtifa", e.mean(), PUB_ELEV_MEAN, TOL_ELEV_M),
        ("maksimum irtifa", e.max(), PUB_ELEV_MAX, TOL_ELEV_M),
    ]
    for label, got, want, tol in checks:
        flag = "ok" if abs(got - want) <= tol else "SAPMA"
        print(f"  {label:18s} {got:7.2f} m   (yayımlanan {want:.0f} m)  {flag}")
        if flag != "ok":
            problems.append(f"{label}: {got:.2f} m, beklenen {want:.0f} ±{tol}")

    ascent = de[de > 0].sum()
    rel = abs(ascent - PUB_ASCENT_M) / PUB_ASCENT_M
    flag = "ok" if rel <= TOL_ASCENT else "SAPMA"
    print(f"  {'toplam tırmanış':18s} {ascent:+7.2f} m   "
          f"(yayımlanan {PUB_ASCENT_M:+.1f} m)  {flag}  [%{rel * 100:.1f} fark]")
    if flag != "ok":
        problems.append(f"tırmanış: {ascent:.1f} m, beklenen {PUB_ASCENT_M} ±%20")

    close = e[-1] - e[0]
    print(f"  {'halka kapanışı':18s} {close:+7.2f} m   (kapalı pist: 0'a yakın olmalı)")
    if abs(close) > 1.5:
        problems.append(f"halka kapanmıyor: {close:+.2f} m")
    return problems


def write_csv(profile: "np.ndarray") -> str:
    d, e = profile
    lines = [
        "# OTOMATİK ÜRETİLDİ — tools/extract_track_profile.py",
        "# Kaynak: şartname Bölüm 1, Şekil 4 (Yarış Pisti Eğim Bilgisi) — grafikten"
        " sayısallaştırılmıştır, GPS ölçümü DEĞİLDİR.",
        f"# Yayımlanan: uzunluk {PUB_LENGTH_M:.0f} m, irtifa min/ort/maks "
        f"{PUB_ELEV_MIN:.0f}/{PUB_ELEV_MEAN:.0f}/{PUB_ELEV_MAX:.0f} m, "
        f"tırmanış {PUB_ASCENT_M:+.1f} m",
        "mesafe_m,irtifa_m",
    ]
    lines += [f"{dd:.1f},{ee:.3f}" for dd, ee in zip(d, e)]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="diskteki CSV'yi yeniden üretip karşılaştır (CI)")
    args = ap.parse_args()

    print(f"Şekil 4 sayısallaştırılıyor ({PDF.name}, sayfa {PAGE}, {DPI} dpi)...")
    profile = digitize(render_page())
    print("Doğrulama — şartnamede yayımlanan istatistiklere karşı:")
    problems = validate(profile)
    if problems:
        print("\nPROFİL KABUL EDİLMEDİ:", file=sys.stderr)
        for p in problems:
            print("  - " + p, file=sys.stderr)
        return 1

    text = write_csv(profile)
    if args.check:
        if not OUT_CSV.exists() or OUT_CSV.read_text(encoding="utf-8") != text:
            print("gebze_elevation.csv güncel değil — "
                  "python3 tools/extract_track_profile.py", file=sys.stderr)
            return 1
        print(f"\n{len(profile[0])} nokta; diskteki CSV güncel.")
        return 0

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    OUT_CSV.write_text(text, encoding="utf-8")
    print(f"\nyazıldı: {OUT_CSV.relative_to(ROOT)} ({len(profile[0])} nokta)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
