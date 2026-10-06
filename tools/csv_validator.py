#!/usr/bin/env python3
"""KAYIT DOĞRULAYICI — B3 md. 9.2-f/g/h.  `[R-A2]`

Her sürüşten sonra koşar. Çıkış kodu 0 değilse o kayıt teknik kontrolde
sorun çıkarır. Biçim tanımı `common/protocol/csv_format.py` içindedir;
bu dosya yalnızca komut satırı yüzüdür — iki yerde tanım olmaz.
"""
from __future__ import annotations

import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "common" / "protocol"))

from csv_format import HEADER, SEPARATOR, validate_file  # noqa: E402

GREEN, RED, BOLD, RESET = "\033[32m", "\033[31m", "\033[1m", "\033[0m"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dosyalar", nargs="*", help="boşsa kayitlar/ taranır")
    args = ap.parse_args()

    paths = [pathlib.Path(p) for p in args.dosyalar]
    if not paths:
        paths = sorted((ROOT / "kayitlar").glob("*.csv"))
    if not paths:
        print("doğrulanacak kayıt bulunamadı (kayitlar/ boş)")
        return 0

    total_bad = 0
    for p in paths:
        findings = validate_file(p)
        if not findings:
            rows = sum(1 for _ in p.open(encoding="utf-8")) - 1
            print(f"{GREEN}✓{RESET} {p.name}  ({rows} satır, biçim şartnameye uygun)")
        else:
            total_bad += 1
            print(f"{RED}✗{RESET} {BOLD}{p.name}{RESET}  {len(findings)} bulgu")
            for f in findings[:15]:
                loc = f"satır {f.line}" if f.line else "dosya"
                print(f"    md. {f.rule}  {loc}: {f.message}")
            if len(findings) > 15:
                print(f"    … {len(findings) - 15} bulgu daha")
    print(f"\nbeklenen başlık: {SEPARATOR.join(HEADER)}")
    return 1 if total_bad else 0


if __name__ == "__main__":
    sys.exit(main())
