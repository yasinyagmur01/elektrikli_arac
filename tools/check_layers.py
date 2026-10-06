#!/usr/bin/env python3
"""KATMAN SINIRI DOĞRULAYICISI — mimari planı §6.1'in "altın kuralı"nı zorlar.

    "Uygulama katmanında #include "stm32f4xx_hal.h" GEÇMEZ."

Kural metinde kalırsa üç ay sonra ihlal edilir; burada kod olduğu için
ihlal eden PR kırmızıya düşer. Bu dosya, mimarinin bekçisidir.

Kullanım:
    python3 tools/check_layers.py          # denetle (ihlal varsa çıkış kodu 1)
    python3 tools/check_layers.py --list   # hangi dosya hangi katmanda
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- katman haritası
# Sıra önemli: ilk eşleşen desen kazanır.
LAYER_PATTERNS: list[tuple[str, str]] = [
    ("firmware/*/app/*",              "app"),
    ("firmware/*/service/*",          "service"),
    ("firmware/*/comm/*",             "comm"),
    ("firmware/*/generated/*",        "generated"),
    ("firmware/*/main/*",             "port"),
    ("firmware/common_hal/include/*", "hal_api"),
    ("firmware/common_hal/mock/*",    "hal_impl"),
    ("firmware/common_hal/port/*",    "hal_impl"),
    ("common/lib/*",                  "lib"),
    ("common/protocol/*",             "lib"),
    ("tests/*",                       "test"),
    ("tools/*",                       "test"),  # geliştirici araçları: her katmana erişebilir
]

# Bir katmanın dâhil edebileceği katmanlar. Burada OLMAYAN her şey yasaktır.
ALLOWED: dict[str, set[str]] = {
    # Uygulama katmanı: donanım yok, RTOS yok, CAN yok. Sadece saf mantık.
    "app":       {"app", "service", "lib", "generated"},
    "service":   {"service", "lib", "generated", "hal_api"},
    "comm":      {"comm", "service", "lib", "generated", "hal_api"},
    "generated": {"generated", "lib"},
    "hal_api":   {"hal_api", "lib"},
    "hal_impl":  {"hal_api", "hal_impl", "lib"},
    "lib":       {"lib"},
    # port = başlatma/glue. Tek "her şeye izinli" firmware katmanı, bu yüzden ince tutulur.
    "port":      {"app", "service", "comm", "generated", "hal_api", "hal_impl", "lib", "port"},
    "test":      {"app", "service", "comm", "generated", "hal_api", "hal_impl", "lib", "test"},
}

# Satıcı / RTOS / kart başlıkları. Yalnızca hal_impl ve port katmanlarında geçebilir.
VENDOR_RE = re.compile(
    r"^(stm32|nrf|nrfx|esp_|esp32|driverlib|msp430|avr/|Arduino\.h|cmsis|core_cm|"
    r"system_|samd|xmc|pico/|hardware/|zephyr/|FreeRTOS\.h|task\.h|queue\.h|semphr\.h|"
    r"timers\.h|event_groups\.h)", re.IGNORECASE)
VENDOR_OK = {"hal_impl", "port"}

# Dinamik tahsis yasağı (mimari plan §6.3). Firmware'in tamamında geçerli.
ALLOC_RE = re.compile(r"\b(malloc|calloc|realloc|free)\s*\(")
ALLOC_SCAN_DIRS = ("firmware", "common")

STDLIB_OK = {
    "stdint.h", "stdbool.h", "stddef.h", "string.h", "stdio.h", "stdlib.h",
    "limits.h", "math.h", "assert.h", "inttypes.h",
}
INCLUDE_RE = re.compile(r'^\s*#\s*include\s*([<"])([^">]+)[">]')


def layer_of(rel: pathlib.PurePath) -> str | None:
    """Dosya yolundan katman adını bulur. Desendeki sondaki '/*' "altındaki her şey"
    anlamına gelir; aradaki '*' tek bir dizin adıdır."""
    s = rel.as_posix()
    for pattern, layer in LAYER_PATTERNS:
        prefix = pattern[:-1] if pattern.endswith("/*") else pattern
        regex = "^" + re.escape(prefix).replace(r"\*", "[^/]+")
        if re.match(regex, s):
            return layer
    return None


def sources() -> list[pathlib.Path]:
    out: list[pathlib.Path] = []
    for d in ("firmware", "common", "tests", "tools"):
        base = ROOT / d
        if base.is_dir():
            out += [p for p in base.rglob("*") if p.suffix in (".c", ".h")]
    return sorted(out)


def main() -> int:
    files = sources()
    # Başlık adı -> katman dizini (dâhil edilen dosyanın katmanını çözmek için)
    header_layer: dict[str, list[tuple[str, str]]] = {}
    for p in files:
        rel = p.relative_to(ROOT)
        lay = layer_of(rel)
        if p.suffix == ".h" and lay:
            header_layer.setdefault(p.name, []).append((lay, rel.as_posix()))

    if "--list" in sys.argv:
        for p in files:
            rel = p.relative_to(ROOT)
            print(f"{(layer_of(rel) or '-'):10s} {rel}")
        return 0

    violations: list[str] = []
    unknown: list[str] = []

    for p in files:
        rel = p.relative_to(ROOT)
        src_layer = layer_of(rel)
        if src_layer is None:
            unknown.append(rel.as_posix())
            continue

        text = p.read_text(encoding="utf-8", errors="replace")

        for lineno, line in enumerate(text.splitlines(), 1):
            m = INCLUDE_RE.match(line)
            if not m:
                continue
            bracket, inc = m.group(1), m.group(2)
            base = inc.split("/")[-1]
            where = f"{rel}:{lineno}"

            if VENDOR_RE.match(inc) or VENDOR_RE.match(base):
                if src_layer not in VENDOR_OK:
                    violations.append(
                        f"{where}  ALTIN KURAL İHLALİ: '{src_layer}' katmanı satıcı/RTOS "
                        f"başlığı dâhil ediyor: <{inc}>  "
                        f"(izinli katmanlar: {', '.join(sorted(VENDOR_OK))})")
                continue

            if bracket == "<":
                if base not in STDLIB_OK:
                    violations.append(
                        f"{where}  tanınmayan sistem başlığı <{inc}> — "
                        f"gerekliyse tools/check_layers.py içindeki STDLIB_OK'a ekleyin")
                continue

            cands = header_layer.get(base)
            if not cands:
                if base in STDLIB_OK:
                    continue
                violations.append(f'{where}  çözülemeyen include "{inc}" '
                                  f"(depoda böyle bir başlık yok)")
                continue

            tgt_layers = {lay for lay, _ in cands}
            if not (tgt_layers & ALLOWED[src_layer]):
                tgt = ", ".join(f"{lay} ({path})" for lay, path in cands)
                violations.append(
                    f'{where}  KATMAN İHLALİ: "{src_layer}" -> {tgt}; '
                    f"'{src_layer}' yalnızca şunları dâhil edebilir: "
                    f"{', '.join(sorted(ALLOWED[src_layer]))}")

    # Dinamik tahsis taraması
    for d in ALLOC_SCAN_DIRS:
        for p in (ROOT / d).rglob("*"):
            if p.suffix not in (".c", ".h"):
                continue
            for lineno, line in enumerate(
                    p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if line.lstrip().startswith(("*", "//", "/*")):
                    continue
                if ALLOC_RE.search(line):
                    violations.append(
                        f"{p.relative_to(ROOT)}:{lineno}  dinamik tahsis yasak "
                        f"(§6.3): {line.strip()[:70]}")

    if unknown:
        print("UYARI — katmanı tanımsız dosyalar (LAYER_PATTERNS'a ekleyin):")
        for u in unknown:
            print("  ? " + u)

    if violations:
        print(f"\n{len(violations)} ihlal bulundu:\n")
        for v in violations:
            print("  " + v)
        print("\nKatman sözleşmesi: tools/check_layers.py / ALLOWED")
        return 1

    print(f"katman sınırı: {len(files)} dosya denetlendi, ihlal yok.")
    return 0 if not unknown else 0


if __name__ == "__main__":
    sys.exit(main())
