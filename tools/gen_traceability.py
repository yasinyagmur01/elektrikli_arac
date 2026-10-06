#!/usr/bin/env python3
"""Kural izlenebilirlik matrisini üretir.  [R-A16]

`docs/kural_izlenebilirlik.yaml` -> `docs/generated/izlenebilirlik_matrisi.md`

Mimari plan §6.5 bu dokümanı vaat etmiş ama hiç yazılmamıştı. Elle tutulan bir
matris kaçınılmaz olarak bayatlar; üretilen matris, kaynağı tek dosya olduğu
için bayatlamaz.
"""
from __future__ import annotations

import argparse
import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "kural_izlenebilirlik.yaml"
OUT = ROOT / "docs" / "generated" / "izlenebilirlik_matrisi.md"

ISARET = {"uygulandi": "uygulandı", "kismi": "**kısmi**", "planlandi": "*planlandı*"}


def build() -> str:
    doc = yaml.safe_load(SRC.read_text(encoding="utf-8"))
    rows = doc["maddeler"]
    sayac = {k: sum(1 for r in rows if r["durum"] == k) for k in ISARET}

    o = ["<!-- OTOMATİK ÜRETİLDİ — docs/kural_izlenebilirlik.yaml'ı düzenleyin. -->",
         "# Kural İzlenebilirlik Matrisi", "",
         f"{len(rows)} madde · {sayac['uygulandi']} uygulandı · "
         f"{sayac['kismi']} kısmi · {sayac['planlandi']} planlandı", "",
         "Her satır üç soruya cevap verir: **nerede uyguladık**, "
         "**nasıl kanıtlıyoruz**, **durum ne**. Teknik kontrolde "
         "\"bu kuralı nasıl sağlıyorsunuz\" sorusuna hafızadan değil "
         "buradan cevap verilir.", "",
         "| Madde | Kural | Uygulama | Kanıt | Durum |",
         "|---|---|---|---|---|"]
    for r in rows:
        o.append(f"| `{r['madde']}` | {r['kural']} | `{r['uygulama']}` | "
                 f"`{r['kanit']}` | {ISARET[r['durum']]} |")

    notlar = [r for r in rows if r.get("not")]
    if notlar:
        o += ["", "## Notlar", ""]
        o += [f"- **`{r['madde']}`** — {r['not']}" for r in notlar]

    riskli = [r for r in rows if r.get("risk")]
    if riskli:
        o += ["", "## Risk eşlemesi", "",
              "| Madde | Risk kodu |", "|---|---|"]
        o += [f"| `{r['madde']}` | `[{r['risk']}]` |" for r in riskli]
    return "\n".join(o) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = build()
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("izlenebilirlik_matrisi.md güncel değil — "
                  "python3 tools/gen_traceability.py", file=sys.stderr)
            return 1
        print("izlenebilirlik: matris güncel.")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"yazıldı: {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
