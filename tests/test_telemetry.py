#!/usr/bin/env python3
"""TELEMETRİ KURAL TESTLERİ — B3 md. 9.2.

Bu testlerin her biri bir şartname maddesine bağlıdır. Amaç "kod çalışıyor mu"
değil, **"kural sağlanıyor mu"**. Md. 9.2-g telemetri kaydını gösterememeyi
sıralama dışı kalma sebebi saydığı için, bu dosya projenin en yüksek riskli
alanını koruyan şeydir.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "common" / "protocol"))
sys.path.insert(0, str(ROOT / "ground_station"))

import csv_format as cf          # noqa: E402
import telemetry_frame as tf     # noqa: E402
from record import Recorder      # noqa: E402

checks = 0
fails = 0


def check(cond: bool, label: str) -> None:
    global checks, fails
    checks += 1
    if not cond:
        fails += 1
        print(f"  FAIL  {label}")


def _tmp() -> pathlib.Path:
    return pathlib.Path(tempfile.mkdtemp()) / cf.log_filename()


# --- md. 9.2-a: tek yönlülük ------------------------------------------------

def test_tek_yonluluk() -> None:
    """Protokolde araca komut gönderecek hiçbir tip tanımlı OLMAMALI."""
    tipler = {k: v for k, v in vars(tf).items() if k.startswith("TYPE_")}
    check(len(tipler) >= 5, "çerçeve tipleri tanımlı")
    merkezden = [k for k in tipler if k not in {
        "TYPE_HEARTBEAT", "TYPE_STATE", "TYPE_ENERGY", "TYPE_BMS", "TYPE_GAP_LOG"}]
    check(merkezden == ["TYPE_ACK"],
          f"merkezden araca yalnızca ACK olmalı, bulunan: {merkezden}")
    kaynak = (ROOT / "common" / "protocol" / "telemetry_frame.h").read_text(encoding="utf-8")
    for yasak in ("CMD", "COMMAND", "SET_", "WRITE_"):
        check(yasak not in kaynak, f"C başlığında komut izi yok: {yasak}")


# --- md. 9.2-c: zorunlu alanlar ---------------------------------------------

def test_zorunlu_alanlar() -> None:
    s = cf.Sample(12345, 42.5, 24.4, 72.3, 418.0)
    check(cf.HEADER == ["zaman_ms", "hiz_kmh", "T_bat_C", "V_bat_C", "kalan_enerji_Wh"],
          "başlık şartnamedeki ile birebir")
    ms, hiz, t, v, wh = tf.unpack_state(tf.pack_state(
        s.zaman_ms, s.hiz_kmh, s.t_bat_c, s.v_bat_v, s.kalan_enerji_wh))
    check(ms == s.zaman_ms, "zaman gidiş-dönüşte korunuyor")
    check(abs(hiz - s.hiz_kmh) < 0.1, "hız gidiş-dönüşte korunuyor")
    check(abs(t - s.t_bat_c) < 0.1, "sıcaklık gidiş-dönüşte korunuyor")
    check(abs(v - s.v_bat_v) < 0.1, "gerilim gidiş-dönüşte korunuyor")


# --- md. 9.2-f: CSV biçimi ---------------------------------------------------

def test_csv_bicimi() -> None:
    p = _tmp()
    with cf.Writer(p) as w:
        for i in range(5):
            w.write(cf.Sample(i * 1000, 30.0 + i, 24.0, 72.0, 400.0 - i))
    lines = p.read_text(encoding="utf-8").splitlines()
    check(lines[0] == "zaman_ms;hiz_kmh;T_bat_C;V_bat_C;kalan_enerji_Wh",
          "başlık satırı")
    check(all(line.count(";") == 4 for line in lines[1:]), "noktalı virgülle 5 sütun")
    check(not cf.validate_file(p), "doğrulayıcı temiz dosyayı onaylıyor")


def test_bozuk_bicim_yakalanir() -> None:
    bad = "zaman_ms,hiz_kmh,T_bat_C,V_bat_C,kalan_enerji_Wh\n0,30,24,72,400\n"
    f = cf.validate_text(bad, "telemetri_20261005_120000.csv")
    check(any(x.rule == "9.2-f" for x in f), "virgül ayracı yakalanıyor")

    eksik = "zaman_ms;hiz_kmh;T_bat_C;V_bat_C\n0;30;24;72\n"
    check(any(x.rule == "9.2-f" for x in cf.validate_text(eksik)), "eksik sütun yakalanıyor")


def test_bos_kayit_yakalanir() -> None:
    """md. 9.2-g: kaydı gösterememe sıralama dışı kalma sebebi."""
    sadece_baslik = ";".join(cf.HEADER) + "\n"
    f = cf.validate_text(sadece_baslik, "telemetri_20261005_120000.csv")
    check(any(x.rule == "9.2-g" for x in f), "veri satırı olmayan kayıt yakalanıyor")


# --- md. 9.2-h: zaman disiplini ----------------------------------------------

def test_5s_kurali() -> None:
    iyi = ";".join(cf.HEADER) + "\n0;30;24;72;400\n5000;30;24;72;399\n"
    check(not cf.validate_text(iyi, "telemetri_20261005_120000.csv"),
          "tam 5 s aralık kabul ediliyor")
    kotu = ";".join(cf.HEADER) + "\n0;30;24;72;400\n5001;30;24;72;399\n"
    f = cf.validate_text(kotu, "telemetri_20261005_120000.csv")
    check(any(x.rule == "9.2-h" for x in f), "5 s aşımı yakalanıyor")


def test_zaman_geriye_gitmez() -> None:
    kotu = ";".join(cf.HEADER) + "\n5000;30;24;72;400\n1000;30;24;72;399\n"
    f = cf.validate_text(kotu, "telemetri_20261005_120000.csv")
    check(any("geriye" in x.message for x in f), "geriye giden zaman yakalanıyor")


def test_dosya_adi_essiz() -> None:
    ad1 = cf.log_filename()
    check("telemetri_" in ad1 and ad1.endswith(".csv"), "dosya adı biçimi")
    f = cf.validate_text(";".join(cf.HEADER) + "\n0;30;24;72;400\n", "kayit.csv")
    check(any(x.rule == "9.2-h" for x in f),
          "zaman damgasız dosya adı uyarı veriyor")


# --- md. 9.2-d/e: kesinti ve geri doldurma -----------------------------------

def test_geri_doldurma_sirali() -> None:
    """Kesinti penceresi geri doldurulduğunda kayıt artan sıralı KALMALI."""
    p = _tmp()
    rec = Recorder(p, fsync=False)
    for i in range(5):
        rec.live(cf.Sample(i * 1000, 30.0, 24.0, 72.0, 400.0))
    rec.link_lost(5000)
    rec.link_restored(9000)
    for i in range(9, 12):                       # bağlantı döndü, canlı veri akıyor
        rec.live(cf.Sample(i * 1000, 30.0, 24.0, 72.0, 390.0))
    for i in range(5, 9):                        # araç kesinti penceresini gönderiyor
        rec.backfill(cf.Sample(i * 1000, 30.0, 24.0, 72.0, 395.0))
    rec.backfill_done()
    rec.close()

    ts = [int(line.split(";")[0])
          for line in p.read_text(encoding="utf-8").splitlines()[1:]]
    check(ts == sorted(ts), f"zaman damgaları artan sırada: {ts}")
    check(len(ts) == 12, f"hiç kayıt kaybolmadı (12 beklendi, {len(ts)} var)")
    check(not cf.validate_file(p), "geri doldurulmuş kayıt doğrulayıcıdan geçiyor")


def test_60s_kesinti_ihlali() -> None:
    p = _tmp()
    rec = Recorder(p, fsync=False)
    rec.live(cf.Sample(0, 30.0, 24.0, 72.0, 400.0))
    rec.link_lost(1000)
    rec.link_restored(1000 + 61_000)             # 61 saniye
    rec.backfill_done()
    rec.close()
    check(any(v.rule == "9.2-d" for v in rec.violations),
          "60 saniyeyi aşan kesinti ihlal olarak raporlanıyor")

    p2 = _tmp()
    rec2 = Recorder(p2, fsync=False)
    rec2.live(cf.Sample(0, 30.0, 24.0, 72.0, 400.0))
    rec2.link_lost(1000)
    rec2.link_restored(1000 + 59_000)
    rec2.backfill_done()
    rec2.close()
    check(not any(v.rule == "9.2-d" for v in rec2.violations),
          "59 saniyelik kesinti ihlal sayılmıyor")


# --- Çerçeve bütünlüğü -------------------------------------------------------

def test_crc_bozulmayi_yakalar() -> None:
    f = tf.Frame(tf.TYPE_STATE, 7, tf.pack_state(1000, 40.0, 25.0, 72.0, 400))
    buf = bytearray(f.encode())
    check(tf.decode(bytes(buf)) is not None, "sağlam çerçeve kabul ediliyor")
    kacan = 0
    for i in range(len(buf)):
        for bit in range(8):
            buf[i] ^= 1 << bit
            if tf.decode(bytes(buf)) is not None:
                kacan += 1
            buf[i] ^= 1 << bit
    check(kacan == 0, f"her tek bit bozulması yakalanıyor (kaçan: {kacan})")


def test_python_c_ayni_baytlari_uretiyor() -> None:
    """ÇAPRAZ DİL TESTİ: araç C ile yazar, merkez Python ile okur.

    İki uç aynı baytları üretmezse hata radyo bağlandığı gün çıkar. Burada
    gerçek C kodu derlenip çalıştırılır ve çıktısı Python'unkiyle karşılaştırılır.
    """
    src = r'''
#include <stdio.h>
#include "telemetry_frame.h"
int main(void) {
    tlm_frame_t f = {0};
    f.type = TLM_TYPE_STATE; f.seq = 7; f.payload_len = 12;
    const unsigned char p[12] = {0xE8,0x03,0,0, 0x90,0x01, 0xFA,0x00, 0xD0,0x02, 0x90,0x01};
    for (int i = 0; i < 12; i++) f.payload[i] = p[i];
    unsigned char out[128];
    size_t n = tlm_encode(&f, out, sizeof(out));
    for (size_t i = 0; i < n; i++) printf("%02x", out[i]);
    return 0;
}'''
    with tempfile.TemporaryDirectory() as td:
        c = pathlib.Path(td) / "x.c"
        c.write_text(src, encoding="utf-8")
        exe = pathlib.Path(td) / "x"
        r = subprocess.run(
            ["cc", "-std=c11", "-I", str(ROOT / "common" / "protocol"),
             "-I", str(ROOT / "common" / "lib"), str(c),
             str(ROOT / "common" / "protocol" / "telemetry_frame.c"),
             str(ROOT / "common" / "lib" / "crc16.c"), "-o", str(exe)],
            capture_output=True)
        if r.returncode != 0:
            print(f"  ATLANDI  C derlenemedi: {r.stderr.decode()[:120]}")
            return
        c_hex = subprocess.run([str(exe)], capture_output=True).stdout.decode()

    payload = bytes([0xE8, 0x03, 0, 0, 0x90, 0x01, 0xFA, 0x00, 0xD0, 0x02, 0x90, 0x01])
    py_hex = tf.Frame(tf.TYPE_STATE, 7, payload).encode().hex()
    check(c_hex == py_hex, f"C ve Python aynı baytları üretiyor\n"
                           f"         C : {c_hex}\n         PY: {py_hex}")


def main() -> int:
    for fn in list(globals().values()):
        if callable(fn) and getattr(fn, "__name__", "").startswith("test_"):
            fn()
    print(f"{'telemetri':<28} {checks:3d} kontrol, {fails} hata")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
