#!/usr/bin/env python3
"""common/signals.yaml -> üretilmiş C başlığı + ICD tablosu.

Mimari plan §6.4'ün sinyal tarafındaki karşılığı: tanım tek yerde durur, kod ve
doküman ondan üretilir. "Ben 0,1 V ölçekle gönderiyordum, sen 1 V bekliyordun"
sınıfı hatalar bu dosya sayesinde imkânsızlaşır.

Kullanım:
    python3 tools/gen_signals.py              # üret
    python3 tools/gen_signals.py --check      # üretilmiş dosyalar taze mi (CI)
"""
from __future__ import annotations

import argparse
import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "common" / "signals.yaml"
OUT_H = ROOT / "firmware" / "vcu" / "generated" / "signals_gen.h"
OUT_C = ROOT / "firmware" / "vcu" / "generated" / "signals_gen.c"
OUT_MD = ROOT / "docs" / "generated" / "icd_sinyal_tablosu.md"

REQUIRED = ("name", "unit", "type", "scale", "min", "max", "source", "dest",
            "acquisition", "period_ms", "timeout_ms", "safety")
ACQUISITION = ("local_analog", "local_digital", "local_pwm", "isospi",
               "uart", "spi", "can", "internal")
SAFETY = ("none", "warn", "critical")
TYPES = ("i32", "u32", "bool")
BANNER = "/* OTOMATİK ÜRETİLDİ — common/signals.yaml'ı düzenleyin, bu dosyayı DEĞİL. */"


def load_doc() -> dict:
    return yaml.safe_load(SRC.read_text(encoding="utf-8"))


def load(doc: dict | None = None) -> list[dict]:
    doc = doc if doc is not None else load_doc()
    sigs = doc.get("signals") or []
    errors: list[str] = []
    seen: set[str] = set()

    for s in sigs:
        n = s.get("name", "<isimsiz>")
        for f in REQUIRED:
            if f not in s:
                errors.append(f"{n}: '{f}' alanı eksik")
        if n in seen:
            errors.append(f"{n}: sinyal adı iki kez tanımlı")
        seen.add(n)
        if s.get("safety") not in SAFETY:
            errors.append(f"{n}: safety '{s.get('safety')}' geçersiz, {SAFETY} olmalı")
        if s.get("type") not in TYPES:
            errors.append(f"{n}: type '{s.get('type')}' geçersiz, {TYPES} olmalı")
        if s.get("acquisition") not in ACQUISITION:
            errors.append(f"{n}: acquisition '{s.get('acquisition')}' geçersiz, "
                          f"{ACQUISITION} olmalı")
        # Sahiplik kuralı: sinyali üreten düğüm tek olmalı; source listeye dönerse
        # "iki yerden de yazılıyor" demektir ve entegrasyonda çakışma çıkar.
        if isinstance(s.get("source"), list):
            errors.append(f"{n}: source tek bir düğüm olmalı, liste değil")
        if s.get("min") is not None and s.get("max") is not None and s["min"] >= s["max"]:
            errors.append(f"{n}: min >= max")
        p, t = s.get("period_ms"), s.get("timeout_ms")
        if isinstance(p, int) and isinstance(t, int) and p > 0:
            # Kural: zaman aşımı en az 2, en çok 5 periyot. 3 periyot önerilen.
            if not (2 * p <= t <= 5 * p):
                errors.append(f"{n}: timeout_ms={t}, period_ms={p} ile tutarsız "
                              f"(2-5 periyot arası olmalı, önerilen {3 * p})")
        if s.get("safety") == "critical" and not (isinstance(t, int) and t > 0):
            errors.append(f"{n}: critical sinyalin timeout_ms'i 0'dan büyük olmalı")

    if errors:
        print("signals.yaml doğrulama hataları:", file=sys.stderr)
        for e in errors:
            print("  - " + e, file=sys.stderr)
        sys.exit(1)
    return sigs


def gen_header(sigs: list[dict]) -> str:
    lines = [BANNER, "#ifndef SIGNALS_GEN_H", "#define SIGNALS_GEN_H", "",
             "#include <stdint.h>", "", "typedef enum {"]
    for s in sigs:
        lines.append(f"    SIG_{s['name'].upper()}, /**< {s['unit']} "
                     f"(ölçek {s['scale']}), {s['source']} -> "
                     f"{','.join(s['dest'])}, {s['safety']} */")
    lines += ["    SIG_COUNT", "} sig_id_t;", "",
              "/** Sinyalin geçerlilik süresi (ms). 0 = zaman aşımı uygulanmaz. */",
              "uint32_t sig_timeout_ms(sig_id_t id);", "",
              "/** Sinyal adı — teşhis ve kayıt başlıkları için. */",
              "const char *sig_name(sig_id_t id);", "",
              "/** Güvenlik sınıfı: 0=none 1=warn 2=critical. */",
              "uint8_t sig_safety(sig_id_t id);", "",
              "#endif /* SIGNALS_GEN_H */", ""]
    return "\n".join(lines)


def gen_source(sigs: list[dict]) -> str:
    sev = {"none": 0, "warn": 1, "critical": 2}
    lines = [BANNER, '#include "signals_gen.h"', "",
             "static const uint32_t s_timeout_ms[SIG_COUNT] = {"]
    lines += [f"    {s['timeout_ms']}u, /* {s['name']} */" for s in sigs]
    lines += ["};", "", "static const char *const s_names[SIG_COUNT] = {"]
    lines += [f'    "{s["name"]}",' for s in sigs]
    lines += ["};", "", "static const uint8_t s_safety[SIG_COUNT] = {"]
    lines += [f"    {sev[s['safety']]}u, /* {s['name']} */" for s in sigs]
    lines += ["};", "",
              "uint32_t sig_timeout_ms(sig_id_t id) {",
              "    return (id < SIG_COUNT) ? s_timeout_ms[id] : 0u;", "}", "",
              "const char *sig_name(sig_id_t id) {",
              '    return (id < SIG_COUNT) ? s_names[id] : "?";', "}", "",
              "uint8_t sig_safety(sig_id_t id) {",
              "    return (id < SIG_COUNT) ? s_safety[id] : 0u;", "}", ""]
    return "\n".join(lines)


def gen_md(sigs: list[dict], doc: dict) -> str:
    n_can = sum(1 for s in sigs if s.get("can"))
    n_crit = sum(1 for s in sigs if s["safety"] == "critical")
    out = ["<!-- OTOMATİK ÜRETİLDİ — common/signals.yaml'ı düzenleyin. -->",
           "# Sinyal Tablosu (ICD eki)", "",
           f"Kaynak: `common/signals.yaml` v{doc.get('version', '?')} · "
           f"**{len(sigs)} sinyal** ({n_can} tanesi CAN üzerinde, "
           f"{n_crit} tanesi güvenlik kritiği)", "",
           "| Sinyal | Birim | Ölçek | Aralık | Kaynak → Hedef | Alınış | Periyot | "
           "Z.aşımı | Güvenlik | CAN |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for s in sigs:
        can = f"`{s['can']}`" if s.get("can") else "— (yerel)"
        out.append(f"| `{s['name']}` | {s['unit']} | {s['scale']} | "
                   f"{s['min']}…{s['max']} | {s['source']} → {', '.join(s['dest'])} | "
                   f"{s['acquisition']} | {s['period_ms']} ms | {s['timeout_ms']} ms | "
                   f"{s['safety']} | {can} |")

    fb = [s for s in sigs if s.get("fallback")]
    if fb:
        out += ["", "## Zaman aşımında güvenli varsayımlar", "",
                "Bir sinyal zaman aşımına uğradığında SIFIR değil, aşağıdaki değer "
                "varsayılır. \"Eski veri = yok veri\" kuralının uygulanmış hâli.", "",
                "| Sinyal | Güvenli varsayım |", "|---|---|"]
        out += [f"| `{s['name']}` | {s['fallback']} |" for s in fb]

    ns = doc.get("non_signals") or []
    if ns:
        out += ["", "## Bilerek sinyal OLMAYANLAR", "",
                "Bunlar yazılımın dokunmadığı unsurlardır; listede olmalarının sebebi "
                "ileride yanlışlıkla yazılıma bağlanmalarını engellemektir.", "",
                "| Unsur | Neden yazılım yok |", "|---|---|"]
        out += [f"| {x['what']} | {x['why']} |" for x in ns]

    notes = [s for s in sigs if s.get("note")]
    if notes:
        out += ["", "## Notlar", ""]
        out += [f"- **`{s['name']}`** — {s['note']}" for s in notes]
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="üretmek yerine, diskteki dosyalar taze mi diye bak")
    args = ap.parse_args()

    doc = load_doc()
    sigs = load(doc)
    targets = {OUT_H: gen_header(sigs), OUT_C: gen_source(sigs),
               OUT_MD: gen_md(sigs, doc)}

    if args.check:
        stale = [p for p, text in targets.items()
                 if (not p.exists()) or p.read_text(encoding="utf-8") != text]
        if stale:
            print("Üretilmiş dosyalar güncel değil:", file=sys.stderr)
            for p in stale:
                print("  - " + str(p.relative_to(ROOT)), file=sys.stderr)
            print("Çözüm: make generate (ve çıktıyı commit'leyin)", file=sys.stderr)
            return 1
        print(f"signals: {len(sigs)} sinyal, üretilmiş dosyalar güncel.")
        return 0

    for p, text in targets.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        print("yazıldı: " + str(p.relative_to(ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
