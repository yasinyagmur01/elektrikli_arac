"""ŞARTNAME KAYIT BİÇİMİ — TEK TANIM NOKTASI.

B3 md. 9.2-f/g/h'nin kodu. Bu dosya dışında HİÇBİR YERDEN kayıt dosyasına
yazılmaz; doğrulayıcı da aynı tanımı kullanır. Sebebi md. 9.2-g:

    "Kayıtlarını gösteremeyen takımlar, yarışa veya sıralamaya katılamazlar."

Yani biçim hatası, aracın ne kadar iyi olduğundan bağımsız olarak sıralama dışı
kalmak demektir. Biçimin iki yerde tanımlanıp birbirinden kayması, bu projede
alınabilecek en pahalı hatalardan biridir.

--- BAŞLIK SATIRI NEDEN BİREBİR KOPYALANDI -------------------------------------
Şartnamedeki örnek başlık şudur:

    zaman_ms;hiz_kmh;T_bat_C;V_bat_C;kalan_enerji_Wh

Dördüncü sütunun adı `V_bat_C`; gerilim sütununda "C" birim harfi var, büyük
olasılıkla yazım hatası (V olmalı). Yine de BİREBİR kopyalanıyor: teknik kontrol
başlığı metinle karşılaştırırsa, şartnamede yazandan sapmak daha büyük risktir.
Düzeltme organizasyondan teyit gelmeden yapılmaz.  [A-T1]

--- DEĞERLERİN ÖLÇEĞİ: ÇÖZÜLMÜŞ BELİRSİZLİK ------------------------------------
Şartnamenin örnek satırı:   10000;30;24400;100;10000
`T_bat_C` sütununda 24400 yazıyor; Celsius olarak okunamaz. İki okuma mümkün:
  (a) değerler ölçekli tam sayı (24400 = 24,400 °C),
  (b) örnek satırlar özensiz, başlıktaki birimler geçerli.

Kural metni (b)'yi destekliyor: md. 9.2-f "ilk satır değerleri BİRİMLERİ İLE
belirtecek biçimde bir başlık satırına sahip olmalıdır" diyor. Başlık birimi
belirtiyorsa değer o birimdedir.

KARAR: Varsayılan mod (b) — değerler başlıktaki birimde, ondalıklı yazılır.
(a) modu `scaled` adıyla korunur ve tek bayrakla açılır; teknik kontrolde aksi
istenirse saniyeler içinde geçilebilir. İki mod da aynı doğrulayıcıdan geçer.
"""
from __future__ import annotations

import csv
import dataclasses
import datetime as _dt
import io
import pathlib
import re

# --- Şartnameden birebir -----------------------------------------------------
SEPARATOR = ";"
HEADER = ["zaman_ms", "hiz_kmh", "T_bat_C", "V_bat_C", "kalan_enerji_Wh"]
MAX_GAP_MS = 5_000        # md. 9.2-h: "Kayıtlar arasında en fazla 5 saniye fark"
MAX_OUTAGE_MS = 60_000    # md. 9.2-d/e: kesinti ve araç tarafı tampon sınırı

#: Varsayılan: başlıktaki birimde ondalıklı. `scaled`: şartname örneğindeki gibi
#: tam sayı (sıcaklık 1/1000 °C). Ayrıntı için dosya başlığına bakınız.
MODES = ("units", "scaled")
_SCALE = {"units": (1, 1, 1), "scaled": (1000, 1, 1)}  # (T, V, Wh) çarpanı


@dataclasses.dataclass(frozen=True)
class Sample:
    """Tek bir kayıt satırı. Alan sırası şartnamedeki sütun sırasıdır."""

    zaman_ms: int          # araç çalıştığı andan itibaren (md. 9.2-h)
    hiz_kmh: float
    t_bat_c: float         # paketin EN YÜKSEK hücre sıcaklığı (md. 9.2-c-ii)
    v_bat_v: float         # toplam paket gerilimi (md. 9.2-c-iv)
    kalan_enerji_wh: float


def log_filename(start: _dt.datetime | None = None, prefix: str = "telemetri") -> str:
    """md. 9.2-h: "kayıt dosyası araç her başlatıldığında EŞSİZ bir isim ile
    yeniden oluşturulmalıdır" — üzerine yazma riskini ortadan kaldırmak için."""
    start = start or _dt.datetime.now()
    return f"{prefix}_{start:%Y%m%d_%H%M%S}.csv"


def format_row(s: Sample, mode: str = "units") -> str:
    if mode not in MODES:
        raise ValueError(f"bilinmeyen mod: {mode}")
    kt, kv, kw = _SCALE[mode]
    if mode == "scaled":
        vals = [s.zaman_ms, round(s.hiz_kmh), round(s.t_bat_c * kt),
                round(s.v_bat_v * kv), round(s.kalan_enerji_wh * kw)]
    else:
        vals = [s.zaman_ms, f"{s.hiz_kmh:.1f}", f"{s.t_bat_c:.1f}",
                f"{s.v_bat_v:.1f}", f"{s.kalan_enerji_wh:.1f}"]
    return SEPARATOR.join(str(v) for v in vals)


class Writer:
    """Kayıt dosyası yazıcısı. Dosyaya yazan TEK sınıf budur.

    Her satırdan sonra flush+fsync yapar: md. 9.2-g kaydı gösterememeyi
    sıralama dışı kalma sebebi saydığı için, acil durdurma ya da güç kesintisi
    anında son satırın diskte olmaması kabul edilebilir bir risk değildir.
    """

    def __init__(self, path: pathlib.Path, mode: str = "units", fsync: bool = True):
        self.path = pathlib.Path(path)
        self.mode = mode
        self.fsync = fsync
        self.count = 0
        self._last_ms: int | None = None
        self._fh = self.path.open("w", encoding="utf-8", newline="\n")
        self._fh.write(SEPARATOR.join(HEADER) + "\n")
        self._flush()

    def _flush(self) -> None:
        self._fh.flush()
        if self.fsync:
            import os
            os.fsync(self._fh.fileno())

    def write(self, s: Sample) -> None:
        self._fh.write(format_row(s, self.mode) + "\n")
        self._flush()
        self.count += 1
        self._last_ms = s.zaman_ms

    @property
    def last_ms(self) -> int | None:
        return self._last_ms

    def close(self) -> None:
        if not self._fh.closed:
            self._flush()
            self._fh.close()

    def __enter__(self) -> "Writer":
        return self

    def __exit__(self, *exc) -> None:
        self.close()


# --- Doğrulama ---------------------------------------------------------------

@dataclasses.dataclass
class Finding:
    line: int
    rule: str      # şartname maddesi
    message: str


def validate_text(text: str, filename: str | None = None) -> list[Finding]:
    """Kayıt metnini şartname kurallarına göre denetler.

    Her bulgu, ihlal edilen MADDEYE bağlıdır; "şuna benzemiyor" demez,
    "md. 9.2-h'yi ihlal ediyor" der. Teknik kontrolde tartışma böyle biter.
    """
    out: list[Finding] = []
    rows = list(csv.reader(io.StringIO(text), delimiter=SEPARATOR))
    if not rows:
        return [Finding(0, "9.2-f", "dosya boş")]

    if rows[0] != HEADER:
        out.append(Finding(1, "9.2-f",
                           f"başlık satırı birebir eşleşmiyor.\n"
                           f"       beklenen: {SEPARATOR.join(HEADER)}\n"
                           f"       bulunan : {SEPARATOR.join(rows[0])}"))

    prev_ms: int | None = None
    data_rows = 0
    for i, row in enumerate(rows[1:], start=2):
        if not row or (len(row) == 1 and row[0] == ""):
            continue
        data_rows += 1
        if len(row) != len(HEADER):
            out.append(Finding(i, "9.2-f",
                               f"{len(HEADER)} sütun bekleniyor, {len(row)} bulundu"))
            continue
        for col, val in zip(HEADER, row):
            if not re.fullmatch(r"-?\d+(\.\d+)?", val.strip()):
                out.append(Finding(i, "9.2-f",
                                   f"'{col}' sütununda sayı olmayan değer: {val!r}"))
        try:
            ms = int(row[0])
        except ValueError:
            out.append(Finding(i, "9.2-h", f"zaman_ms tam sayı değil: {row[0]!r}"))
            continue
        if ms < 0:
            out.append(Finding(i, "9.2-h", "zaman_ms negatif (araç başlangıcı referans)"))
        if prev_ms is not None:
            if ms < prev_ms:
                out.append(Finding(i, "9.2-h",
                                   f"zaman geriye gitti: {prev_ms} -> {ms}"))
            elif (ms - prev_ms) > MAX_GAP_MS:
                out.append(Finding(i, "9.2-h",
                                   f"kayıtlar arası {(ms - prev_ms) / 1000:.1f} s "
                                   f"(sınır {MAX_GAP_MS / 1000:.0f} s)"))
        prev_ms = ms

    if data_rows == 0:
        out.append(Finding(0, "9.2-g", "hiç veri satırı yok — kayıt gösterilemez"))

    if filename is not None:
        stem = pathlib.Path(filename).stem
        if not re.search(r"\d{8}[_-]?\d{6}", stem):
            out.append(Finding(0, "9.2-h",
                               f"dosya adı eşsizlik güvencesi taşımıyor: {filename!r} "
                               f"(zaman damgası bekleniyor)"))
    return out


def validate_file(path: pathlib.Path) -> list[Finding]:
    p = pathlib.Path(path)
    return validate_text(p.read_text(encoding="utf-8"), filename=p.name)
