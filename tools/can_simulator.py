#!/usr/bin/env python3
"""SAHTE ARAÇ — gerçek donanım olmadan telemetri hattını sürer.

Mimari planın "ilk günden sahte CAN yayıncısı" maddesinin karşılığı `[R-D3]`.
Uydurma sayı üretmez: `sim/lap.py` ile gerçek bir tur simüle edilir ve o turun
hız/sıcaklık/gerilim/enerji profili telemetri çerçevelerine dönüştürülür.
Böylece yer istasyonu, fizik olarak tutarlı veriyle test edilir.

Kesinti senaryosu (B3 md. 9.2-e) da buradan sürülür: `--kesinti` ile bağlantı
belirtilen saniyede kesilir, araç o pencereyi dairesel tamponunda tutar ve
bağlantı gelince geri doldurma paketleri olarak gönderir.
"""
from __future__ import annotations

import argparse
import pathlib
import socket
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "common" / "protocol"))
sys.path.insert(0, str(ROOT / "sim"))

import telemetry_frame as tf  # noqa: E402


def lap_profile(scenario: str = "nominal", laps: int = 3) -> list[tuple[float, float]]:
    """(süre_s, hız_mps) listesi — gerçek tur çözümünden."""
    from lap import simulate                      # noqa: E402
    from model.longitudinal import VehicleParams  # noqa: E402
    from track import track as track_mod          # noqa: E402

    trk = track_mod.load(scenario)
    veh = VehicleParams(max_motor_torque_nm=40.0, gear_ratio=4.0)
    res = simulate(veh, trk)
    v = res.v_profile
    out, t = [], 0.0
    for _ in range(laps):
        for i in range(len(v)):
            j = (i + 1) % len(v)
            v_mid = max(0.5 * (v[i] + v[j]), 0.5)
            t += trk.ds / v_mid
            out.append((t, v_mid))
    return out


def vehicle_state(t_s: float, v_mps: float, total_s: float,
                  energy_total_wh: float = 250.0) -> tuple[float, float, float, float]:
    """Hız, batarya sıcaklığı, paket gerilimi, kalan enerji.

    Sıcaklık ve gerilim basit modellerdir — amaç telemetri hattını sürmek,
    batarya fiziğini çözmek değil. Gerçek BYS geldiğinde bu fonksiyon silinir.
    """
    hiz_kmh = v_mps * 3.6
    frac = t_s / max(total_s, 1e-6)
    t_bat = 24.0 + 18.0 * frac + 1.5 * (v_mps / 14.0)      # ısınma + yüke bağlı dalga
    kalan = energy_total_wh * (1.0 - frac)
    v_bat = 76.0 - 6.0 * frac - 0.08 * v_mps               # SoC düşüşü + iç direnç
    return hiz_kmh, t_bat, v_bat, kalan


def main() -> int:
    ap = argparse.ArgumentParser(description="Sahte araç telemetri yayıncısı")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=9000)
    ap.add_argument("--senaryo", default="nominal",
                    choices=["iyimser", "nominal", "kotumser"])
    ap.add_argument("--tur", type=int, default=3)
    ap.add_argument("--hz", type=float, default=1.0, help="telemetri gönderim hızı")
    ap.add_argument("--hizlandir", type=float, default=20.0,
                    help="gerçek zamana göre hızlandırma katsayısı (1 = gerçek zaman)")
    ap.add_argument("--kesinti", type=float, default=0.0,
                    help="kaç saniyelik bağlantı kesintisi uygulansın (0 = yok)")
    ap.add_argument("--kesinti-an", type=float, default=30.0,
                    help="kesinti araç zamanının kaçıncı saniyesinde başlasın")
    args = ap.parse_args()

    prof = lap_profile(args.senaryo, args.tur)
    total_s = prof[-1][0]
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    addr = (args.host, args.port)

    print(f"sahte araç: {args.senaryo} senaryo, {args.tur} tur, "
          f"{total_s:.0f} s araç zamanı, {args.hz:g} Hz telemetri")
    if args.kesinti > 0:
        print(f"  kesinti senaryosu: {args.kesinti_an:.0f}. saniyeden itibaren "
              f"{args.kesinti:.0f} s bağlantı yok")

    dt = 1.0 / args.hz
    seq = 0
    gap_buffer: list[bytes] = []
    sent = buffered = 0
    t = 0.0
    idx = 0
    t0 = time.monotonic()

    while t <= total_s:
        while idx + 1 < len(prof) and prof[idx][0] < t:
            idx += 1
        hiz, tbat, vbat, kalan = vehicle_state(t, prof[idx][1], total_s)
        payload = tf.pack_state(int(t * 1000), hiz, tbat, vbat, kalan)

        kesik = (args.kesinti > 0
                 and args.kesinti_an <= t < args.kesinti_an + args.kesinti)
        if kesik:
            # md. 9.2-e: yalnızca kesinti aralığı, en fazla 60 s araçta tutulur
            gap_buffer.append(payload)
            if len(gap_buffer) > int(60 * args.hz):
                gap_buffer.pop(0)
            buffered += 1
        else:
            if gap_buffer:
                print(f"  bağlantı geri geldi, {len(gap_buffer)} kayıt geri dolduruluyor")
                for p in gap_buffer:
                    sock.sendto(tf.Frame(tf.TYPE_GAP_LOG, seq, p).encode(), addr)
                    seq = (seq + 1) & 0xFFFF
                    time.sleep(0.002)
                sock.sendto(tf.Frame(tf.TYPE_GAP_LOG, seq, b"").encode(), addr)  # bitti
                seq = (seq + 1) & 0xFFFF
                gap_buffer.clear()
            sock.sendto(tf.Frame(tf.TYPE_STATE, seq, payload).encode(), addr)
            seq = (seq + 1) & 0xFFFF
            sent += 1

        t += dt
        if args.hizlandir > 0:
            hedef = t0 + t / args.hizlandir
            kalan_uyku = hedef - time.monotonic()
            if kalan_uyku > 0:
                time.sleep(kalan_uyku)

    sock.sendto(tf.Frame(tf.TYPE_HEARTBEAT, seq, b"BITTI").encode(), addr)
    print(f"bitti: {sent} canlı çerçeve, {buffered} kesinti kaydı")
    return 0


if __name__ == "__main__":
    sys.exit(main())
