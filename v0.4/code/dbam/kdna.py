"""الحمض النووي المعرفي K-DNA: ترميز غير فاقد + بصمة سلامة + معلومات فك الترميز.

البنية الثنائية:  MAGIC(4) | ver(1) | codec(1) | len(4) | sha256(32) | payload
codec 0 = خام، 1 = zlib، 2 = zlib بقاموس مشترك للبلوك (يزيل التكرار البنيوي).
"""
import hashlib
import struct
import zlib

from .knowledge import Knowledge

MAGIC = b"KDNA"
VERSION = 1
HDR = struct.Struct(">4sBBI32s")


class IntegrityError(Exception):
    """البصمة لا تطابق المحتوى: تلف في الذاكرة الخاملة."""


def _compress(raw: bytes, zdict: bytes | None):
    if zdict:
        c = zlib.compressobj(9, zlib.DEFLATED, 15, 9, zlib.Z_DEFAULT_STRATEGY, zdict)
        return 2, c.compress(raw) + c.flush()
    z = zlib.compress(raw, 9)
    return (1, z) if len(z) < len(raw) else (0, raw)


def encode(k: Knowledge, zdict: bytes | None = None) -> bytes:
    raw = k.to_canonical()
    codec, payload = _compress(raw, zdict)
    return HDR.pack(MAGIC, VERSION, codec, len(raw), hashlib.sha256(raw).digest()) + payload


def fingerprint(blob: bytes) -> bytes:
    return HDR.unpack_from(blob)[4]


def decode(blob: bytes, zdict: bytes | None = None) -> Knowledge:
    magic, ver, codec, n, digest = HDR.unpack_from(blob)
    if magic != MAGIC or ver != VERSION:
        raise IntegrityError("ترويسة K-DNA غير صالحة")
    body = blob[HDR.size:]
    try:
        if codec == 0:
            raw = body
        elif codec == 1:
            raw = zlib.decompress(body)
        else:
            d = zlib.decompressobj(15, zdict)
            raw = d.decompress(body) + d.flush()
    except zlib.error as e:
        raise IntegrityError(f"فك الضغط فشل: {e}") from e
    if len(raw) != n or hashlib.sha256(raw).digest() != digest:
        raise IntegrityError("بصمة SHA-256 لا تطابق")
    return Knowledge.from_canonical(raw)
