#!/usr/bin/env python3
"""ELEKTROMOBİL — Yazılım Konsolu.

Tek komut: `./em`  (veya PATH'e eklenirse her yerden `em`)

NEDEN VAR: Depoda onlarca ayrı komut var — `make sim`, `make report`,
`python3 tools/csv_validator.py`, `python3 ground_station/station.py --port …`.
Bunları ezberlemek, özellikle yarış haftasında ve stres altında, hata kaynağıdır.
Konsol bunları kuralların etrafında gruplar: "60 saniye kuralını test et" gibi
bir madde seçilir, arkasındaki komut zinciri kendiliğinden koşar.

Bu dosya kendi konumundan depo kökünü bulur; hangi dizinden çağrılırsa çağrılsın
çalışır. Dışarıdan bağımlılığı yoktur (yalnızca standart kütüphane).
"""
from __future__ import annotations


import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
PY = sys.executable

R, B, D = "\033[0m", "\033[1m", "\033[2m"
GRN, YLW, RED, CYN, MAG = "\033[32m", "\033[33m", "\033[31m", "\033[36m", "\033[35m"


# --------------------------------------------------------------------------
#  Altyapı
# --------------------------------------------------------------------------

def clear() -> None:
    """ANSI ile temizle. `clear(1)` çağırmıyoruz: TERM tanımsızken
    (betikten, SSH'ta, CI'da) gürültülü hata basıyor."""
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()


def run(cmd: list[str], title: str | None = None, check: bool = False) -> int:
    if title:
        print(f"\n{D}$ {' '.join(cmd)}{R}\n")
    try:
        return subprocess.call(cmd, cwd=ROOT)
    except FileNotFoundError:
        print(f"{RED}komut bulunamadı: {cmd[0]}{R}")
        return 127
    except KeyboardInterrupt:
        print(f"\n{YLW}durduruldu{R}")
        return 130


def pause() -> None:
    try:
        input(f"\n{D}  [Enter] ile menüye dön {R}")
    except (EOFError, KeyboardInterrupt):
        pass


def ask(prompt: str, default: str = "") -> str:
    try:
        val = input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        return default
    return val or default


def header(subtitle: str = "") -> None:
    clear()
    w = 66
    print(f"{CYN}{'─' * w}{R}")
    print(f"  {B}ELEKTROMOBİL{R} · Yazılım Konsolu")
    print(f"  {D}TEKNOFEST Elektrikli Araç Yarışları · şartname öncesi dönem{R}")
    if subtitle:
        print(f"  {MAG}{subtitle}{R}")
    print(f"{CYN}{'─' * w}{R}")


def item(key: str, name: str, desc: str = "") -> None:
    print(f"   {B}{key}{R}  {name:<24} {D}{desc}{R}")


def submenu(fn):
    """Alt menü işaretçisi: dönüşünde '[Enter] ile devam' beklemesi yapılmaz —
    alt menü zaten kendi ekranını gösterip kapandı."""
    fn._is_menu = True
    return fn


def menu(subtitle: str, entries: list[tuple[str, str, str, object]]) -> None:
    """entries: (tuş, ad, açıklama, çağrılacak şey)."""
    while True:
        header(subtitle)
        print()
        for key, name, desc, _ in entries:
            item(key, name, desc)
        item("0", "Geri" if subtitle else "Çıkış", "")
        choice = ask(f"\n  {B}seçim →{R} ", "")
        # Boş Enter MENÜDEN ÇIKARMAZ, ekranı tazeler. Yalnızca 0/q çıkarır:
        # "tazeleyeyim" diye Enter'a basan biri menüden düşmemeli.
        if choice == "":
            continue
        if choice in ("0", "q", "Q"):
            return
        for key, _, _, action in entries:
            if choice == key:
                if callable(action):
                    try:
                        action()
                    except KeyboardInterrupt:
                        print(f"\n{YLW}durduruldu{R}")
                    if not getattr(action, "_is_menu", False):
                        pause()
                break
        else:
            print(f"  {RED}geçersiz seçim — rakam girin, 0 ile geri{R}")
            pause()


# --------------------------------------------------------------------------
#  1 · Araç başlangıcı
# --------------------------------------------------------------------------

SENARYOLAR = [
    ("normal", "Normal açılış (INIT→STANDBY→PRECHARGE→READY→DRIVE)"),
    ("estop", "Sürüş sırasında acil durdurma  [R-A18]"),
    ("precharge", "Preşarj tamamlanmıyor — kontaktör yapışması şüphesi"),
    ("sarj", "Şarj fişi takılı — sürüş kilitli  [R-A10]"),
    ("apps", "Pedal makullük hatası  [R-C3]"),
    ("hareketli-fis", "Hareket hâlindeyken şarj fişi algılandı"),
]


def _trace_build() -> pathlib.Path | None:
    exe = ROOT / "build" / "vcu_trace"
    print(f"{D}  izleyici derleniyor…{R}")
    if run(["make", "build/vcu_trace"]) != 0 or not exe.exists():
        print(f"{RED}  derlenemedi — 'make build/vcu_trace' çıktısına bakın{R}")
        return None
    return exe


def arac_baslangici() -> None:
    header("Araç başlangıcı")
    print(f"""
  AKS durum makinesini adım adım izler. Taklit değil: burada
  {B}firmware/vcu/app/vcu_state.c{R} dosyasının kendisi derlenip koşturulur.
  Ekranda gördüğünüz davranış, karta yüklenecek davranışın aynısıdır.

  Sütunlar: S1/S2 kontaktör talebi · PRE preşarj · TORK tork yetkisi · BUZ buzzer
""")
    for i, (_, desc) in enumerate(SENARYOLAR, 1):
        item(str(i), desc.split("(")[0].split("—")[0].strip()[:22], desc)
    item("a", "Hepsi", "tüm senaryoları sırayla koştur")
    sec = ask(f"\n  {B}senaryo →{R} ", "a")

    exe = _trace_build()
    if exe is None:
        return
    print()
    if sec == "a":
        run([str(exe)])
    elif sec.isdigit() and 1 <= int(sec) <= len(SENARYOLAR):
        run([str(exe), SENARYOLAR[int(sec) - 1][0]])
    else:
        print(f"  {RED}geçersiz{R}")


# --------------------------------------------------------------------------
#  2 · Telemetri
# --------------------------------------------------------------------------

def _telemetri_kos(kesinti: float, kesinti_an: float, tur: int, hz: float,
                   hizlandir: float) -> None:
    """Sahte aracı arka planda, izleme merkezini ön planda çalıştırır."""
    sim = [PY, str(ROOT / "tools" / "can_simulator.py"),
           "--tur", str(tur), "--hz", str(hz), "--hizlandir", str(hizlandir)]
    if kesinti > 0:
        sim += ["--kesinti", str(kesinti), "--kesinti-an", str(kesinti_an)]

    print(f"{D}  izleme merkezi açılıyor, sahte araç 1 sn sonra yayına başlıyor…{R}\n")
    arac = subprocess.Popen(
        ["sh", "-c", f"sleep 1 && exec {' '.join(sim)} >/dev/null 2>&1"], cwd=ROOT)
    try:
        run([PY, str(ROOT / "ground_station" / "station.py")])
    finally:
        if arac.poll() is None:
            arac.terminate()


def telemetri_canli() -> None:
    header("Telemetri · canlı akış")
    print(f"""
  Sahte araç gerçek bir tur simülasyonundan beslenir (uydurma sayı değil),
  telemetri çerçevelerini UDP üzerinden gönderir; izleme merkezi alır,
  şartname biçiminde {B}kayıt dosyası{R} yazar ve kuralları canlı izler.
""")
    tur = int(ask(f"  tur sayısı {D}[1]{R}: ", "1") or 1)
    hz = float(ask(f"  telemetri hızı Hz {D}[2]{R}: ", "2") or 2)
    hizlandir = float(ask(f"  hızlandırma {D}[30 = 30x hızlı, 1 = gerçek zaman]{R}: ",
                          "30") or 30)
    _telemetri_kos(0, 0, tur, hz, hizlandir)


def telemetri_kesinti() -> None:
    header("Telemetri · 60 saniye kuralı testi")
    print(f"""
  {B}B3 md. 9.2-d:{R} bağlantı kesintisi en fazla 60 saniye kabul edilir.
  {B}B3 md. 9.2-e:{R} kesinti penceresi araçta tutulur, bağlantı gelince
  merkez kaydı sürdürür.

  Bu test bağlantıyı bilerek keser. İzleme merkezi kesintiyi ölçer, araç
  pencereyi geri doldurur ve kayıt dosyası {B}kesintisiz ve artan sıralı{R}
  kalır. 60 saniyeyi aşan kesinti kural ihlali olarak raporlanır.
""")
    kesinti = float(ask(f"  kesinti süresi (araç saniyesi) {D}[8]{R}: ", "8") or 8)
    an = float(ask(f"  kaçıncı saniyede başlasın {D}[20]{R}: ", "20") or 20)
    _telemetri_kos(kesinti, an, 1, 2.0, 30.0)
    print(f"\n{D}  kaydı doğrulamak için menüde 3 numarayı seçin{R}")


def kayit_dogrula() -> None:
    header("Telemetri · kayıt doğrulama")
    print(f"\n  {D}B3 md. 9.2-f/g/h — biçim, zaman disiplini, dosya adı{R}")
    rc = run([PY, str(ROOT / "tools" / "csv_validator.py")], title=True)
    if rc == 0:
        print(f"\n  {GRN}tüm kayıtlar şartnameye uygun{R}")
    else:
        print(f"\n  {RED}en az bir kayıtta bulgu var — yukarıdaki maddelere bakın{R}")


def telemetri_karar() -> None:
    header("Telemetri · radyo ve kayıt kararı")
    run([PY, str(ROOT / "tools" / "link_budget.py")], title=True)
    rapor = ROOT / "docs" / "generated" / "telemetri_karar_raporu.md"
    if rapor.exists() and ask(f"\n  raporu ekranda göster? {D}[e/H]{R} ", "h").lower() == "e":
        pager = shutil.which("less") or shutil.which("more")
        run([pager, str(rapor)] if pager else ["cat", str(rapor)])


@submenu
def telemetri_menu() -> None:
    menu("Telemetri", [
        ("1", "Canlı akış", "sahte araç + izleme merkezi", telemetri_canli),
        ("2", "60 saniye kuralı", "kesinti + geri doldurma", telemetri_kesinti),
        ("3", "Kayıtları doğrula", "B3 md. 9.2-f/g/h", kayit_dogrula),
        ("4", "Radyo/kayıt kararı", "[K-RADYO] [K-KAYIT]", telemetri_karar),
    ])


# --------------------------------------------------------------------------
#  3 · Simülasyon
# --------------------------------------------------------------------------

def tur_kos() -> None:
    header("Simülasyon · tur")
    sen = ask(f"  senaryo {D}[iyimser/nominal/kotumser, varsayılan nominal]{R}: ",
              "nominal")
    kod = f"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path('{ROOT}') / 'sim'))
from lap import simulate
from model.longitudinal import VehicleParams, kph
from track import track as T
trk = T.load('{sen}')
veh = VehicleParams(max_motor_torque_nm=40.0, gear_ratio=4.0)
r = simulate(veh, trk)
print()
print(f"  senaryo            {sen}")
print(f"  pist               {{trk.length_m:.0f}} m, {{trk.laps}} tur, "
      f"tur başına +{{trk.ascent_per_lap_m:.1f}} m tırmanış")
print(f"  tur süresi         {{r.lap_time_s:.1f}} s")
print(f"  3 tur              {{r.race_time_s/60:.2f}} dk   (sınır 20 dk)")
print(f"  ortalama hız       {{kph(r.mean_speed_mps):.1f}} km/h")
print(f"  tepe hız           {{kph(r.peak_speed_mps):.1f}} km/h")
print(f"  enerji (3 tur)     {{r.energy_wh:.0f}} Wh")
print(f"  tepe batarya gücü  {{r.peak_batt_power_w:.0f}} W   (kural 5000 W)")
print(f"  gereken tepe tork  {{r.peak_motor_torque_nm:.1f}} Nm")
print(f"  motor devri        {{r.peak_motor_rpm:.0f}} rpm")
"""
    run([PY, "-c", kod])


@submenu
def simulasyon_menu() -> None:
    menu("Simülasyon", [
        ("1", "Tur koş", "senaryo seç, sonucu gör", tur_kos),
        ("2", "Boyutlandırma raporu", "ne alınmalı",
         lambda: run([PY, str(ROOT / "sim" / "sizing.py")], title=True)),
        ("3", "Duyarlılık", "hangi karar neyi değiştiriyor",
         lambda: run([PY, str(ROOT / "sim" / "sensitivity.py")], title=True)),
        ("4", "Bilgi değeri", "hangi ölçüm ne kazandırır (~1 dk)",
         lambda: run([PY, str(ROOT / "sim" / "veri_degeri.py")], title=True)),
        ("5", "Pist profili", "şartname Şekil 4'ten yeniden üret",
         lambda: run([PY, str(ROOT / "tools" / "extract_track_profile.py")], title=True)),
    ])


# --------------------------------------------------------------------------
#  4 · Kural panosu
# --------------------------------------------------------------------------

def kural_panosu() -> None:
    header("Kural panosu")
    run([PY, str(ROOT / "tools" / "gen_traceability.py")])
    path = ROOT / "docs" / "generated" / "izlenebilirlik_matrisi.md"
    if not path.exists():
        return
    print()
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("|") and "---" not in line:
            parts = [p.strip() for p in line.strip("|").split("|")]
            if len(parts) >= 5:
                durum = parts[4]
                renk = (GRN if "uygulandı" in durum else
                        YLW if "kısmi" in durum else D)
                print(f"  {B}{parts[0][:12]:<12}{R} {parts[1][:46]:<46} "
                      f"{renk}{durum.replace('**', '').replace('*', ''):<10}{R}")
        elif line.startswith("17 madde") or "madde ·" in line:
            print(f"\n  {line}\n")


# --------------------------------------------------------------------------
#  5 · Proje durumu
# --------------------------------------------------------------------------

def proje_durumu() -> None:
    header("Proje durumu")
    import yaml

    def say(path: pathlib.Path, key: str) -> int:
        try:
            return len(yaml.safe_load(path.read_text(encoding="utf-8"))[key])
        except Exception:
            return 0

    sig = say(ROOT / "common" / "signals.yaml", "signals")
    kural = say(ROOT / "docs" / "kural_izlenebilirlik.yaml", "maddeler")
    c_tests = len(list((ROOT / "tests").glob("test_*.c")))
    py_tests = len(list((ROOT / "tests").glob("test_*.py")))

    print(f"""
  {B}Yapılanlar{R}
    sinyal sözlüğü            {sig} sinyal (tek doğru kaynak)
    kural izlenebilirliği     {kural} madde
    birim test dosyası        {c_tests} C + {py_tests} Python
    katman sınırı denetimi    aktif (CI'da zorunlu)
    pist eğim profili         şartname Şekil 4'ten, doğrulanmış
    telemetri hattı           uçtan uca çalışıyor (sahte araç ile)

  {B}Kapatılan kararlar{R}
    {GRN}[K-RADYO]{R}   LoRa 433 MHz SF7 — link bütçesi hesabıyla
    {GRN}[K-KAYIT]{R}   SD kart gerekmez, iç SRAM yeter (60 s = 1,3 KiB)
    {GRN}[A-T1]{R}      CSV ölçeği: başlıktaki birim esas, 'scaled' modu yedek

  {B}Bekleyen kararlar{R}
    {YLW}[K-17]{R}      MCU seçimi — girdi hazır (56 sinyal)
    {YLW}[K-14]{R}      Motor/sürücü — girdi hazır (≥40 Nm, rejen şart)
    {YLW}[K-BATARYA]{R} Paket gerilimi — girdi hazır (48/72/96 V tablosu)
    {YLW}[K-AKTARMA]{R} Redüksiyon — motor seçimini bekliyor

  {B}Eksikler{R}""")
    eksik = [
        ("docs/yazilim_risk_analizi.pdf", "34 risk kodunun kaynak belgesi"),
        ("docs/icd_arayuz_kontrol.md", "EE↔YZ↔MEK arayüz sözleşmesi"),
        ("tools/sartname_diff.py", "2027 şartnamesi fark analizi  [R-D1]"),
        ("firmware/telemetry/app", "araç tarafı telemetri firmware'i"),
    ]
    for p, aciklama in eksik:
        var = (ROOT / p).exists()
        isaret = f"{GRN}var{R}" if var else f"{RED}yok{R}"
        print(f"    {isaret:<16} {p:<34} {D}{aciklama}{R}")

    print(f"""
  {B}Dönem notu{R}
    {D}2026 kitapçıklarıyla çalışıyoruz. 2027 şartnamesi çıktığında
    sartname_diff.py ile fark alınacak; 5 kW sınırı, 150 V tavanı ve
    pist tanımı öncelikle yeniden doğrulanmalı.{R}""")


# --------------------------------------------------------------------------
#  6 · Testler
# --------------------------------------------------------------------------

@submenu
def testler_menu() -> None:
    menu("Testler ve denetimler", [
        ("1", "Hepsi", "katman + birim + simülasyon",
         lambda: run(["make", "all"], title=True)),
        ("2", "Katman sınırı", "altın kural denetimi",
         lambda: (run([PY, str(ROOT / "tools" / "check_layers.py")], title=True),
                  run([PY, str(ROOT / "tools" / "selftest_check_layers.py")]))),
        ("3", "Birim testler", "C tarafı",
         lambda: run(["make", "test"], title=True)),
        ("4", "Simülasyon testleri", "fizik + kural + regresyon",
         lambda: run(["make", "sim"], title=True)),
        ("5", "Sinyal/DBC denetimi", "ölçek tutarlılığı",
         lambda: (run([PY, str(ROOT / "tools" / "gen_signals.py"), "--check"], title=True),
                  run([PY, str(ROOT / "tools" / "dbc_lint.py")]))),
    ])


# --------------------------------------------------------------------------

def main() -> int:
    if not (ROOT / "Makefile").exists():
        print(f"{RED}depo kökü bulunamadı: {ROOT}{R}")
        return 1
    menu("", [
        ("1", "Araç başlangıcı", "AKS durum makinesi — gerçek firmware",
         arac_baslangici),
        ("2", "Telemetri", "canlı akış, kayıt, 60 s kuralı", telemetri_menu),
        ("3", "Simülasyon", "tur, boyutlandırma, duyarlılık", simulasyon_menu),
        ("4", "Kural panosu", "şartname maddesi ↔ bizdeki karşılığı", kural_panosu),
        ("5", "Proje durumu", "neredeyiz, ne eksik, ne bekliyor", proje_durumu),
        ("6", "Testler", "katman, birim, simülasyon", testler_menu),
    ])
    print(f"\n  {D}görüşürüz{R}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
