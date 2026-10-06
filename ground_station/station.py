#!/usr/bin/env python3
"""İZLEME MERKEZİ — telemetri alıcısı, resmî kayıt tutucusu, kural gözcüsü.

B3 md. 9.2-f: resmî kayıt BURADA tutulur, araçta değil. Araç yalnızca kesinti
penceresini saklar (md. 9.2-e).

Üç iş yapar:
  1. Çerçeveleri alır, CRC'si tutmayanı sessizce atar (sayar).
  2. `ground_station/record.py` üzerinden kaydı şartname biçiminde yazar.
  3. Kuralları CANLI izler: kayıtlar arası 5 s, kesinti 60 s.

Terminalde yerinde güncellenen bir pano gösterir. Grafik arayüz yok; md. 9.2-j
arayüzü "tavsiye" ediyor, zorunlu kılmıyor ve terminal panosu yarış haftasına
kadar fazlasıyla yeterli. Çekirdek (record.py) ayrı olduğu için grafik arayüz
istendiğinde aynı çekirdeğin üstüne takılır, hiçbir şey çöpe gitmez.
"""
from __future__ import annotations

import argparse
import pathlib
import socket
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "common" / "protocol"))
sys.path.insert(0, str(ROOT / "ground_station"))

import telemetry_frame as tf          # noqa: E402
from csv_format import MAX_GAP_MS, MAX_OUTAGE_MS, Sample, log_filename  # noqa: E402
from record import Recorder           # noqa: E402

RESET, BOLD, DIM = "\033[0m", "\033[1m", "\033[2m"
GREEN, YELLOW, RED, CYAN = "\033[32m", "\033[33m", "\033[31m", "\033[36m"


def _bar(frac: float, width: int = 24) -> str:
    n = max(0, min(width, int(frac * width)))
    return "█" * n + "░" * (width - n)


def run(port: int = 9000, out_dir: pathlib.Path | None = None, mode: str = "units",
        quiet: bool = False, timeout_s: float = 2.0,
        stop_after_idle_s: float = 8.0) -> dict:
    out_dir = pathlib.Path(out_dir or (ROOT / "kayitlar"))
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / log_filename()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", port))
    sock.settimeout(0.3)

    stats = {"frames": 0, "bad_crc": 0, "backfilled": 0, "path": path}
    last_rx = time.monotonic()
    link_ok = True
    last_sample: Sample | None = None
    started = time.monotonic()

    if not quiet:
        print(f"{BOLD}izleme merkezi{RESET}  port {port}  →  {path.name}")
        print(f"{DIM}araç bekleniyor… (Ctrl-C ile bitir){RESET}\n")

    with Recorder(path, mode=mode) as rec:
        try:
            while True:
                now = time.monotonic()
                try:
                    data, _ = sock.recvfrom(256)
                except socket.timeout:
                    data = None

                if data:
                    frame = tf.decode(data)
                    if frame is None:
                        stats["bad_crc"] += 1
                    else:
                        stats["frames"] += 1
                        if not link_ok:
                            link_ok = True
                            rec.link_restored(int((now - started) * 1000))
                        last_rx = now

                        if frame.type == tf.TYPE_STATE:
                            s = Sample(*tf.unpack_state(frame.payload))
                            last_sample = s
                            rec.live(s)
                        elif frame.type == tf.TYPE_GAP_LOG:
                            if not frame.payload:
                                rec.backfill_done()      # pencere bitti
                            else:
                                rec.backfill(Sample(*tf.unpack_state(frame.payload)))
                                stats["backfilled"] += 1
                        elif frame.type == tf.TYPE_HEARTBEAT and frame.payload == b"BITTI":
                            break
                else:
                    if link_ok and (now - last_rx) > timeout_s:
                        link_ok = False
                        rec.link_lost(int((last_rx - started) * 1000))
                    if stats["frames"] and (now - last_rx) > stop_after_idle_s:
                        break

                if not quiet and stats["frames"]:
                    _draw(rec, stats, last_sample, link_ok, now - last_rx)
        except KeyboardInterrupt:
            if not quiet:
                print("\n\nkullanıcı durdurdu")

        stats["violations"] = list(rec.violations)
        stats["rows"] = rec.count
        stats["outages"] = rec.outage_count
        stats["longest_outage_ms"] = rec.longest_outage_ms

    if not quiet:
        _summary(stats, path)
    return stats


def _draw(rec: Recorder, stats: dict, s: Sample | None, link_ok: bool,
          since_rx: float) -> None:
    if s is None:
        return
    link = f"{GREEN}BAĞLI{RESET}" if link_ok else f"{RED}KOPUK {since_rx:4.1f}s{RESET}"
    gap_frac = min(since_rx * 1000 / MAX_GAP_MS, 1.0)
    col = GREEN if gap_frac < 0.5 else (YELLOW if gap_frac < 0.9 else RED)
    v = len(rec.violations)
    vtxt = f"{GREEN}0{RESET}" if v == 0 else f"{RED}{v}{RESET}"
    sys.stdout.write(
        f"\r  {link}  "
        f"t={s.zaman_ms / 1000:6.1f}s  "
        f"{CYAN}{s.hiz_kmh:5.1f}{RESET} km/h  "
        f"{s.t_bat_c:5.1f}°C  {s.v_bat_v:5.1f}V  {s.kalan_enerji_wh:5.0f}Wh   "
        f"kayıt {rec.count:4d}  ihlal {vtxt}   "
        f"5s {col}{_bar(gap_frac, 12)}{RESET}  ")
    sys.stdout.flush()


def _summary(stats: dict, path: pathlib.Path) -> None:
    print("\n")
    print(f"{BOLD}özet{RESET}")
    print(f"  kayıt dosyası      {path}")
    print(f"  satır              {stats['rows']}")
    print(f"  alınan çerçeve     {stats['frames']}  "
          f"(CRC hatalı {stats['bad_crc']}, geri doldurulan {stats['backfilled']})")
    print(f"  kesinti sayısı     {stats['outages']}  "
          f"(en uzun {stats['longest_outage_ms'] / 1000:.1f} s, "
          f"sınır {MAX_OUTAGE_MS / 1000:.0f} s)")
    vs = stats["violations"]
    if not vs:
        print(f"  kural ihlali       {GREEN}yok{RESET}")
    else:
        print(f"  kural ihlali       {RED}{len(vs)}{RESET}")
        for v in vs[:10]:
            print(f"    - md. {v.rule} @ {v.at_ms / 1000:.1f}s: {v.message}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Telemetri izleme merkezi")
    ap.add_argument("--port", type=int, default=9000)
    ap.add_argument("--dizin", default=None, help="kayıt dizini (varsayılan: kayitlar/)")
    ap.add_argument("--mod", default="units", choices=["units", "scaled"])
    ap.add_argument("--sessiz", action="store_true")
    args = ap.parse_args()
    stats = run(port=args.port, out_dir=args.dizin, mode=args.mod, quiet=args.sessiz)
    return 1 if stats.get("violations") else 0


if __name__ == "__main__":
    sys.exit(main())
