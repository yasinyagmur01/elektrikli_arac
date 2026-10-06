"""Telemetri çerçevesinin Python karşılığı — `telemetry_frame.h` ile BİREBİR.

Araç tarafı C ile yazılır, yer istasyonu Python ile. İki uç aynı baytları
üretmezse hata sahada, radyo bağlandığı gün çıkar. O yüzden bu dosya C
sürümünün birebir aynadır ve `tests/test_telemetry.py` içindeki çapraz test
gerçek C kodunu derleyip çıktısını buradakiyle karşılaştırır.

Tek yönlülük (B3 md. 9.2-a) burada da korunur: araçtan merkeze veri, merkezden
araca yalnızca ACK. Bu dosyada bilerek hiçbir komut tipi tanımlı değildir.
"""
from __future__ import annotations

import dataclasses
import struct

MAGIC = 0x5445          # "TE"
VERSION = 1
MAX_PAYLOAD = 64
HEADER_BYTES = 8
CRC_BYTES = 2
CRC_INIT = 0xFFFF

TYPE_HEARTBEAT = 0x01
TYPE_STATE = 0x02
TYPE_ENERGY = 0x03
TYPE_BMS = 0x04
TYPE_GAP_LOG = 0x05
TYPE_ACK = 0x7F         # merkez -> araç; yalnızca link_state'i günceller

#: Zorunlu dört alanın (md. 9.2-c) tel üzerindeki yerleşimi.
#: zaman_ms(u32) | hiz(0,1 km/h, u16) | T_bat(0,1 °C, i16) | V_bat(0,1 V, u16)
#: | kalan_enerji(Wh, u16)
STATE_STRUCT = struct.Struct("<IHhHH")


def crc16(data: bytes, crc: int = CRC_INIT) -> int:
    """CRC-16/CCITT-FALSE — C'deki crc16_update ile aynı algoritma."""
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


@dataclasses.dataclass
class Frame:
    type: int
    seq: int
    payload: bytes = b""
    flags: int = 0

    def encode(self) -> bytes:
        if len(self.payload) > MAX_PAYLOAD:
            raise ValueError("yük çok uzun")
        head = struct.pack("<HBBHBB", MAGIC, VERSION, self.type, self.seq,
                           len(self.payload), self.flags)
        body = head + self.payload
        return body + struct.pack("<H", crc16(body))


def decode(buf: bytes) -> Frame | None:
    """Geçersizse None döner — bozuk çerçeve sessizce kabul edilmez."""
    if len(buf) < HEADER_BYTES + CRC_BYTES:
        return None
    magic, version, ftype, seq, plen, flags = struct.unpack("<HBBHBB", buf[:HEADER_BYTES])
    if magic != MAGIC or version != VERSION or plen > MAX_PAYLOAD:
        return None
    total = HEADER_BYTES + plen + CRC_BYTES
    if len(buf) < total:
        return None
    want = crc16(buf[: total - CRC_BYTES])
    got = struct.unpack("<H", buf[total - CRC_BYTES: total])[0]
    if want != got:
        return None
    return Frame(ftype, seq, buf[HEADER_BYTES: HEADER_BYTES + plen], flags)


def pack_state(zaman_ms: int, hiz_kmh: float, t_bat_c: float,
               v_bat_v: float, kalan_wh: float) -> bytes:
    """Zorunlu dört alanı (+zaman) 12 bayta sığdırır."""
    return STATE_STRUCT.pack(zaman_ms & 0xFFFFFFFF, round(hiz_kmh * 10),
                             round(t_bat_c * 10), round(v_bat_v * 10), round(kalan_wh))


def unpack_state(payload: bytes) -> tuple[int, float, float, float, float]:
    ms, hiz, tbat, vbat, wh = STATE_STRUCT.unpack(payload[:STATE_STRUCT.size])
    return ms, hiz / 10.0, tbat / 10.0, vbat / 10.0, float(wh)
