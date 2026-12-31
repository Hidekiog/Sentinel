"""AES-128/192/256 (ECB/CBC/GCM) + DPAPI, tudo em stdlib."""

import ctypes
from ctypes import wintypes

# ------------------------------------------------------------------ AES core
_SBOX = bytes.fromhex(
    "637c777bf26b6fc53001672bfed7ab76ca82c97dfa5947f0add4a2af9ca472c0"
    "b7fd9326363ff7cc34a5e5f171d8311504c723c31896059a071280e2eb27b275"
    "09832c1a1b6e5aa0523bd6b329e32f8453d100ed20fcb15b6acbbe394a4c58cf"
    "d0efaafb434d338545f9027f503c9fa851a3408f929d38f5bcb6da2110fff3d2"
    "cd0c13ec5f974417c4a77e3d645d197360814fdc222a908846eeb814de5e0bdb"
    "e0323a0a4906245cc2d3ac629195e479e7c8376d8dd54ea96c56f4ea657aae08"
    "ba78252e1ca6b4c6e8dd741f4bbd8b8a703eb5664803f60e613557b986c11d9e"
    "e1f8981169d98e949b1e87e9ce5528df8ca1890dbfe6426841992d0fb054bb16"
)
_INV = bytearray(256)
for _i, _b in enumerate(_SBOX):
    _INV[_b] = _i
_INV_SBOX = bytes(_INV)
_RCON = (0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36, 0x6C, 0xD8, 0xAB, 0x4D, 0x9A)


def _xtime(a: int) -> int:
    a <<= 1
    return (a ^ 0x11B) & 0xFF if a & 0x100 else a


def _mul(a: int, b: int) -> int:
    r = 0
    while b:
        if b & 1:
            r ^= a
        a = _xtime(a)
        b >>= 1
    return r


def _shift(s):
    return [s[4 * ((c + r) % 4) + r] for c in range(4) for r in range(4)]


def _inv_shift(s):
    return [s[4 * ((c - r) % 4) + r] for c in range(4) for r in range(4)]


class AES:
    def __init__(self, key: bytes):
        if len(key) not in (16, 24, 32):
            raise ValueError("key must be 16/24/32 bytes")
        self.nk = len(key) // 4
        self.nr = self.nk + 6
        self.w = self._expand(key)

    def _expand(self, key: bytes):
        nk, nr = self.nk, self.nr
        w = [list(key[4 * i:4 * i + 4]) for i in range(nk)]
        for i in range(nk, 4 * (nr + 1)):
            t = w[i - 1][:]
            if i % nk == 0:
                t = [_SBOX[b] for b in t[1:] + t[:1]]
                t[0] ^= _RCON[i // nk - 1]
            elif nk > 6 and i % nk == 4:
                t = [_SBOX[b] for b in t]
            w.append([w[i - nk][j] ^ t[j] for j in range(4)])
        return w

    def _ark(self, s, rnd: int):
        for c in range(4):
            k = self.w[rnd * 4 + c]
            for r in range(4):
                s[4 * c + r] ^= k[r]

    def _mix(self, s):
        for c in range(4):
            a0, a1, a2, a3 = s[4 * c:4 * c + 4]
            s[4 * c] = _mul(a0, 2) ^ _mul(a1, 3) ^ a2 ^ a3
            s[4 * c + 1] = a0 ^ _mul(a1, 2) ^ _mul(a2, 3) ^ a3
            s[4 * c + 2] = a0 ^ a1 ^ _mul(a2, 2) ^ _mul(a3, 3)
            s[4 * c + 3] = _mul(a0, 3) ^ a1 ^ a2 ^ _mul(a3, 2)

    def _inv_mix(self, s):
        for c in range(4):
            a0, a1, a2, a3 = s[4 * c:4 * c + 4]
            s[4 * c] = _mul(a0, 14) ^ _mul(a1, 11) ^ _mul(a2, 13) ^ _mul(a3, 9)
            s[4 * c + 1] = _mul(a0, 9) ^ _mul(a1, 14) ^ _mul(a2, 11) ^ _mul(a3, 13)
            s[4 * c + 2] = _mul(a0, 13) ^ _mul(a1, 9) ^ _mul(a2, 14) ^ _mul(a3, 11)
            s[4 * c + 3] = _mul(a0, 11) ^ _mul(a1, 13) ^ _mul(a2, 9) ^ _mul(a3, 14)

    def encrypt_block(self, block: bytes) -> bytes:
        s = list(block)
        self._ark(s, 0)
        for rnd in range(1, self.nr):
            s = [_SBOX[b] for b in _shift(s)]
            self._mix(s)
            self._ark(s, rnd)
        s = [_SBOX[b] for b in _shift(s)]
        self._ark(s, self.nr)
        return bytes(s)

    def decrypt_block(self, block: bytes) -> bytes:
        s = list(block)
        self._ark(s, self.nr)
        for rnd in range(self.nr - 1, 0, -1):
            s = [_INV_SBOX[b] for b in _inv_shift(s)]
            self._ark(s, rnd)
            self._inv_mix(s)
        s = [_INV_SBOX[b] for b in _inv_shift(s)]
        self._ark(s, 0)
        return bytes(s)


# ------------------------------------------------------------------ GCM
def _gf_mul(x: int, y: int) -> int:
    z, v = 0, y
    for i in range(128):
        if (x >> (127 - i)) & 1:
            z ^= v
        v = (v >> 1) ^ (0xE1 << 120) if v & 1 else v >> 1
    return z


def _ghash(h: int, data: bytes) -> int:
    y = 0
    for i in range(0, len(data), 16):
        y ^= int.from_bytes(data[i:i + 16].ljust(16, b"\0"), "big")
        y = _gf_mul(y, h)
    return y


def aes_gcm_decrypt(key: bytes, nonce: bytes, blob: bytes) -> bytes:
    aes = AES(key)
    h = int.from_bytes(aes.encrypt_block(b"\0" * 16), "big")
    ct, tag = blob[:-16], blob[-16:]
    j0 = nonce + b"\0\0\0\1"
    pad = lambda b: b + b"\0" * (-len(b) % 16)
    stream = _ghash(h, pad(b"") + pad(ct) + (0).to_bytes(8, "big") + (len(ct) * 8).to_bytes(8, "big"))
    if int.from_bytes(aes.encrypt_block(j0), "big") ^ stream != int.from_bytes(tag, "big"):
        raise ValueError("GCM tag inválido")
    out, ctr = bytearray(), 2
    for i in range(0, len(ct), 16):
        ks = aes.encrypt_block(nonce + ctr.to_bytes(4, "big"))
        out += bytes(a ^ b for a, b in zip(ct[i:i + 16], ks))
        ctr += 1
    return bytes(out)


# ------------------------------------------------------------------ CBC
def aes_cbc_decrypt(key: bytes, iv: bytes, data: bytes) -> bytes:
    aes = AES(key)
    out, prev = bytearray(), iv
    for i in range(0, len(data) - len(data) % 16, 16):
        blk = data[i:i + 16]
        out += bytes(a ^ b for a, b in zip(aes.decrypt_block(blk), prev))
        prev = blk
    return bytes(out)


def unpad(data: bytes) -> bytes:
    if not data:
        return data
    n = data[-1]
    return data[:-n] if 1 <= n <= 16 and data.endswith(bytes([n]) * n) else data


# ------------------------------------------------------------------ DPAPI
class _BLOB(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]


def dpapi_decrypt(data: bytes) -> bytes:
    buf = ctypes.create_string_buffer(data, len(data))
    src = _BLOB(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    out = _BLOB()
    ok = ctypes.windll.crypt32.CryptUnprotectData(
        ctypes.byref(src), None, None, None, None, 0, ctypes.byref(out)
    )
    if not ok:
        raise ctypes.WinError()
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(out.pbData)