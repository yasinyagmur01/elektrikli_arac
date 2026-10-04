#!/usr/bin/env python3
"""Bekçinin bekçisi: check_layers.py gerçekten ihlal yakalıyor mu?

Kuralı zorlayan araç sessizce bozulursa (desen hatası, yanlış katman haritası)
kimse fark etmez ve mimari erir. Bu dosya, bilinen ihlalleri geçici olarak
yazıp denetleyicinin KIRMIZIYA düştüğünü doğrular. CI'da her PR'da koşar.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHECKER = [sys.executable, str(ROOT / "tools" / "check_layers.py")]

CASES = [
    ("firmware/vcu/app/_selftest_vendor.c",
     '#include "stm32g4xx_hal.h"\nvoid f(void);\nvoid f(void) {}\n',
     "app katmanında satıcı başlığı"),
    ("firmware/vcu/app/_selftest_rtos.c",
     '#include "FreeRTOS.h"\nvoid g(void);\nvoid g(void) {}\n',
     "app katmanında RTOS başlığı"),
    ("firmware/vcu/app/_selftest_hal.c",
     '#include "hal_can.h"\nvoid h(void);\nvoid h(void) {}\n',
     "app katmanının HAL arayüzüne doğrudan erişimi"),
    ("common/lib/_selftest_upward.c",
     '#include "vcu_state.h"\nvoid i(void);\nvoid i(void) {}\n',
     "lib katmanından yukarı (app) doğru bağımlılık"),
    ("firmware/vcu/app/_selftest_alloc.c",
     "#include <stdlib.h>\nvoid *j(void);\nvoid *j(void) { return malloc(8); }\n",
     "dinamik tahsis"),
]


def run() -> int:
    # Önce temiz durumda YEŞİL olduğunu doğrula (yanlış pozitif yok).
    if subprocess.run(CHECKER, capture_output=True).returncode != 0:
        print("SELFTEST BAŞARISIZ: temiz depoda denetleyici kırmızı", file=sys.stderr)
        return 1

    failures = 0
    for rel, content, desc in CASES:
        path = ROOT / rel
        path.write_text(content, encoding="utf-8")
        try:
            rc = subprocess.run(CHECKER, capture_output=True).returncode
        finally:
            path.unlink()
        if rc == 0:
            print(f"  YAKALAMADI: {desc}  ({rel})", file=sys.stderr)
            failures += 1
        else:
            print(f"  yakalandı: {desc}")

    if failures:
        print(f"SELFTEST BAŞARISIZ: {failures} ihlal türü yakalanmadı", file=sys.stderr)
        return 1
    print(f"check_layers selftest: {len(CASES)} ihlal türünün hepsi yakalanıyor.")
    return 0


if __name__ == "__main__":
    sys.exit(run())
