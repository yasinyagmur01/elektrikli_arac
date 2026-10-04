#!/usr/bin/env python3
"""vehicle.dbc denetleyicisi — cantools olmadan çalışan asgari sürüm.

Denetlenenler (mimari plan §4.3.2 tasarım kuralları):
  * CAN ID çakışması
  * aynı mesaj adının iki kez tanımlanması
  * sinyalin 8 baytlık çerçeveyi taşması
  * aynı mesaj içinde bit çakışması
  * signals.yaml ile ÖLÇEK TUTARLILIĞI  <-- entegrasyon haftasının en pahalı hatası
  * ID'nin öncelik sırasına uygunluğu (güvenlik < kontrol < durum < teşhis)

cantools kurulduğunda bu dosya ona devredilir; sözleşme aynı kalır.
"""
from __future__ import annotations

import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
DBC = ROOT / "common" / "vehicle.dbc"
SIGNALS = ROOT / "common" / "signals.yaml"

BO_RE = re.compile(r"^BO_\s+(\d+)\s+(\w+)\s*:\s*(\d+)\s+(\w+)")
SG_RE = re.compile(r"^\s*SG_\s+(\w+)\s*:\s*(\d+)\|(\d+)@(\d)([-+])\s*\(([^,]+),([^)]+)\)")


def main() -> int:
    errors: list[str] = []
    msgs: dict[int, str] = {}
    names: set[str] = set()
    dbc_scales: dict[str, float] = {}
    dbc_signal_names: list[str] = []
    cur: tuple[int, str, int] | None = None

    for lineno, line in enumerate(DBC.read_text(encoding="utf-8").splitlines(), 1):
        mb = BO_RE.match(line)
        if mb:
            can_id, name, dlc = int(mb.group(1)), mb.group(2), int(mb.group(3))
            if can_id in msgs:
                errors.append(f"satır {lineno}: CAN ID {can_id} (0x{can_id:X}) çakışıyor: "
                              f"{msgs[can_id]} ve {name}")
            if name in names:
                errors.append(f"satır {lineno}: mesaj adı iki kez tanımlı: {name}")
            msgs[can_id] = name
            names.add(name)
            cur = (can_id, name, dlc)
            occupied: list[tuple[int, int, str]] = []
            continue

        ms = SG_RE.match(line)
        if ms and cur is not None:
            sname, start, length = ms.group(1), int(ms.group(2)), int(ms.group(3))
            scale = float(ms.group(6))
            _, mname, dlc = cur
            if start + length > dlc * 8:
                errors.append(f"satır {lineno}: {mname}.{sname} çerçeveyi taşıyor "
                              f"(bit {start}+{length} > {dlc * 8})")
            for s0, l0, n0 in occupied:
                if start < s0 + l0 and s0 < start + length:
                    errors.append(f"satır {lineno}: {mname}.{sname} ile {n0} "
                                  f"bit çakışması var")
            occupied.append((start, length, sname))
            dbc_scales[sname] = scale
            dbc_signal_names.append(sname)

    # --- signals.yaml ile çapraz doğrulama -----------------------------------
    doc = yaml.safe_load(SIGNALS.read_text(encoding="utf-8"))
    for s in doc.get("signals") or []:
        if not s.get("can"):
            continue          # yalnızca yerel sinyal; CAN'de karşılığı olmamalı
        name, want = s["name"], float(s["scale"])
        if name not in dbc_scales:
            errors.append(f"signals.yaml'da '{name}' var ama vehicle.dbc'de yok "
                          f"(CAN mesajı: {s.get('can', '?')})")
        elif abs(dbc_scales[name] - want) > 1e-9:
            errors.append(f"ÖLÇEK TUTARSIZLIĞI '{name}': signals.yaml {want}, "
                          f"vehicle.dbc {dbc_scales[name]}")

    # --- öncelik düzeni -------------------------------------------------------
    for can_id, name in msgs.items():
        if name.startswith("SYS_") and can_id >= 0x100:
            errors.append(f"{name}: güvenlik mesajı 0x100'ün altında olmalı (ID = öncelik)")
        if name.endswith("Heartbeat") and can_id < 0x700:
            errors.append(f"{name}: kalp atışı en düşük önceliktedir, ID ≥ 0x700 olmalı")

    # Sinyal adı tüm veri yolunda benzersiz olmalı: aynı ad iki mesajda geçerse
    # "hangi mesajdaki" sorusu doğar ve üretilen kod sessizce birini seçer.
    if len(dbc_scales) != len(dbc_signal_names):
        from collections import Counter
        for nm, cnt in Counter(dbc_signal_names).items():
            if cnt > 1:
                errors.append(f"sinyal adı '{nm}' {cnt} mesajda geçiyor — ad benzersiz olmalı")

    if errors:
        print("DBC denetim hataları:", file=sys.stderr)
        for e in errors:
            print("  - " + e, file=sys.stderr)
        return 1

    print(f"dbc: {len(msgs)} mesaj, {len(dbc_scales)} sinyal; "
          f"signals.yaml ile ölçekler tutarlı.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
