"""İZLEME MERKEZİ KAYIT ÇEKİRDEĞİ — soket yok, saf mantık.

Mimari planın "uygulama katmanı donanım bilmez" kuralının yer istasyonu
karşılığı: bu dosya ağ, ekran, dosya yolu bilmez; sadece gelen örnekleri
kurallara göre sıraya sokar ve kayda yazar. Böylece 60 saniyelik kesinti
senaryosu gerçek radyo olmadan, saniyeler içinde test edilebilir.

Çözdüğü asıl problem — KESİNTİ GERİ DOLDURMA:
B3 md. 9.2-e kesinti sırasında aktarılamayan paketlerin araçta tutulmasını ve
bağlantı gelince merkezin kaydı SÜRDÜRMESİNİ istiyor. Araç geri doldurma
paketlerini gönderdiğinde bunların zaman damgaları, o sırada akan canlı
verininkinden ESKİDİR. Doğrudan dosyaya yazılırsa zaman geriye gider ve
md. 9.2-h ihlal edilir (doğrulayıcımız da bunu yakalar).

Çözüm: bağlantı geri geldiğinde kayıt "geri doldurma" durumuna girer, canlı
örnekler bekletilir, eksik pencere yazılır, sonra bekleyenler sırayla akıtılır.
Dosya her zaman artan zaman damgalıdır.
"""
from __future__ import annotations

import dataclasses
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "common" / "protocol"))

from csv_format import MAX_GAP_MS, MAX_OUTAGE_MS, Sample, Writer  # noqa: E402


@dataclasses.dataclass
class Violation:
    """Kural ihlali. Teknik kontrolde tartışmayı bitiren şey madde numarasıdır."""

    rule: str
    message: str
    at_ms: int


class Recorder:
    """Örnekleri alır, sıraya sokar, kayda yazar, kural ihlallerini sayar."""

    def __init__(self, path: pathlib.Path, mode: str = "units", fsync: bool = True):
        self.writer = Writer(path, mode=mode, fsync=fsync)
        self.violations: list[Violation] = []
        self.backfilling = False
        self._held: list[Sample] = []      # geri doldurma sırasında bekletilen canlı veri
        self._last_written_ms: int | None = None
        self.outage_count = 0
        self.longest_outage_ms = 0
        self._outage_start_ms: int | None = None

    # --- bağlantı olayları ---------------------------------------------------

    def link_lost(self, at_ms: int) -> None:
        if self._outage_start_ms is None:
            self._outage_start_ms = at_ms
            self.outage_count += 1

    def link_restored(self, at_ms: int) -> None:
        """Bağlantı geri geldi: geri doldurma başlar, canlı veri bekletilir."""
        if self._outage_start_ms is not None:
            dur = at_ms - self._outage_start_ms
            self.longest_outage_ms = max(self.longest_outage_ms, dur)
            if dur > MAX_OUTAGE_MS:
                self.violations.append(Violation(
                    "9.2-d",
                    f"kesinti {dur / 1000:.1f} s — sınır {MAX_OUTAGE_MS / 1000:.0f} s, "
                    f"sistem 'stabil çalışmıyor' sayılır", at_ms))
            self._outage_start_ms = None
        self.backfilling = True

    def backfill_done(self) -> None:
        """Araç kesinti penceresini gönderip bitirdi: bekletilenler akıtılır."""
        self.backfilling = False
        held, self._held = sorted(self._held, key=lambda s: s.zaman_ms), []
        for s in held:
            self._emit(s)

    # --- veri ---------------------------------------------------------------

    def live(self, s: Sample) -> None:
        if self.backfilling:
            self._held.append(s)
        else:
            self._emit(s)

    def backfill(self, s: Sample) -> None:
        """Kesinti penceresinden gelen eski kayıt."""
        self._emit(s)

    def _emit(self, s: Sample) -> None:
        if self._last_written_ms is not None:
            delta = s.zaman_ms - self._last_written_ms
            if delta < 0:
                self.violations.append(Violation(
                    "9.2-h", f"zaman geriye gitti: {self._last_written_ms} -> "
                             f"{s.zaman_ms}", s.zaman_ms))
                return  # bozuk kaydı dosyaya YAZMA
            if delta > MAX_GAP_MS:
                self.violations.append(Violation(
                    "9.2-h", f"kayıtlar arası {delta / 1000:.1f} s — "
                             f"sınır {MAX_GAP_MS / 1000:.0f} s", s.zaman_ms))
        self.writer.write(s)
        self._last_written_ms = s.zaman_ms

    # --- kapanış -------------------------------------------------------------

    @property
    def count(self) -> int:
        return self.writer.count

    def close(self) -> None:
        if self._held:
            self.backfill_done()
        self.writer.close()

    def __enter__(self) -> "Recorder":
        return self

    def __exit__(self, *exc) -> None:
        self.close()
