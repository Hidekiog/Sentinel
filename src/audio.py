"""Captura do microfone via winmm (waveIn) → WAV 16-bit mono. Só ctypes."""

import ctypes
import os
import struct
import time
from ctypes import wintypes

from .util import log

winmm = ctypes.windll.winmm

WAVE_MAPPER = 0xFFFFFFFF
CALLBACK_NULL = 0
WHDR_DONE = 0x00000001
WAVE_FORMAT_PCM = 1


class WAVEFORMATEX(ctypes.Structure):
    _fields_ = [
        ("wFormatTag", wintypes.WORD),
        ("nChannels", wintypes.WORD),
        ("nSamplesPerSec", wintypes.DWORD),
        ("nAvgBytesPerSec", wintypes.DWORD),
        ("nBlockAlign", wintypes.WORD),
        ("wBitsPerSample", wintypes.WORD),
        ("cbSize", wintypes.WORD),
    ]


class WAVEHDR(ctypes.Structure):
    _fields_ = [
        ("lpData", ctypes.c_void_p),
        ("dwBufferLength", wintypes.DWORD),
        ("dwBytesRecorded", wintypes.DWORD),
        ("dwUser", ctypes.c_size_t),
        ("dwFlags", wintypes.DWORD),
        ("dwLoops", wintypes.DWORD),
        ("lpNext", ctypes.c_void_p),
        ("reserved", ctypes.c_size_t),
    ]


class WAVEINCAPSW(ctypes.Structure):
    _fields_ = [
        ("wMid", wintypes.WORD),
        ("wPid", wintypes.WORD),
        ("vDriverVersion", wintypes.UINT),
        ("szPname", wintypes.WCHAR * 64),
        ("dwFormats", wintypes.DWORD),
        ("wChannels", wintypes.WORD),
        ("wReserved1", wintypes.WORD),
    ]


def devices():
    out = []
    try:
        total = winmm.waveInGetNumDevs()
    except Exception:
        return out
    for i in range(total):
        caps = WAVEINCAPSW()
        if winmm.waveInGetDevCapsW(i, ctypes.byref(caps), ctypes.sizeof(caps)) == 0:
            out.append((i, caps.szPname))
    return out


def record(path: str, seconds: int = 10, rate: int = 16000, device=None) -> int:
    fmt = WAVEFORMATEX(WAVE_FORMAT_PCM, 1, rate, rate * 2, 2, 16, 0)
    handle = ctypes.c_void_p()
    dev = WAVE_MAPPER if device is None else int(device)
    rc = winmm.waveInOpen(ctypes.byref(handle), dev, ctypes.byref(fmt), 0, 0, CALLBACK_NULL)
    if rc != 0:
        raise OSError(f"waveInOpen rc={rc}")

    size = rate * 2 * max(1, int(seconds))
    buf = ctypes.create_string_buffer(size)
    hdr = WAVEHDR(ctypes.cast(buf, ctypes.c_void_p), size, 0, 0, 0, 0, None, 0)
    try:
        winmm.waveInPrepareHeader(handle, ctypes.byref(hdr), ctypes.sizeof(hdr))
        winmm.waveInAddBuffer(handle, ctypes.byref(hdr), ctypes.sizeof(hdr))
        winmm.waveInStart(handle)
        deadline = time.time() + seconds
        while time.time() < deadline and not (hdr.dwFlags & WHDR_DONE):
            time.sleep(0.05)
        winmm.waveInReset(handle)
        time.sleep(0.05)
    finally:
        winmm.waveInUnprepareHeader(handle, ctypes.byref(hdr), ctypes.sizeof(hdr))
        winmm.waveInClose(handle)

    data = ctypes.string_at(buf, min(hdr.dwBytesRecorded, size))
    if not data:
        raise OSError("nenhum byte gravado (microfone mudo ou ocupado)")

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt ")
        f.write(struct.pack("<IHHIIHH", 16, WAVE_FORMAT_PCM, 1, rate, rate * 2, 2, 16))
        f.write(b"data" + struct.pack("<I", len(data)) + data)
    return len(data)


def grab(out: str, seconds: int = 10, device=None) -> None:
    os.makedirs(out, exist_ok=True)
    found = devices()
    if found:
        with open(os.path.join(out, "devices.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(f"{i}\t{n}" for i, n in found))
    try:
        n = record(os.path.join(out, "mic.wav"), seconds, device=device)
        log(f"+ áudio: {n} bytes capturados")
    except Exception as e:
        log(f"! áudio: {e}")