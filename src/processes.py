"""Enumeração de processos via Toolhelp32 + caminho completo via QueryFullProcessImageName."""

import ctypes
import os
from ctypes import wintypes

from .util import log

kernel32 = ctypes.windll.kernel32

TH32CS_SNAPPROCESS = 0x00000002
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
MAX_PATH = 260

kernel32.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
kernel32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
kernel32.OpenProcess.restype = ctypes.c_void_p
kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.CloseHandle.argtypes = [ctypes.c_void_p]


class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("cntUsage", wintypes.DWORD),
        ("th32ProcessID", wintypes.DWORD),
        ("th32DefaultHeapID", ctypes.c_size_t),
        ("th32ModuleID", wintypes.DWORD),
        ("cntThreads", wintypes.DWORD),
        ("th32ParentProcessID", wintypes.DWORD),
        ("pcPriClassBase", wintypes.LONG),
        ("dwFlags", wintypes.DWORD),
        ("szExeFile", wintypes.WCHAR * MAX_PATH),
    ]


def _image(pid: int) -> str:
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        size = wintypes.DWORD(1024)
        if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
            return buf.value
        return ""
    finally:
        kernel32.CloseHandle(handle)


def collect(limit: int = 800):
    rows = []
    snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if not snap or snap == ctypes.c_void_p(-1).value:
        return rows
    entry = PROCESSENTRY32W()
    entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
    try:
        ok = kernel32.Process32FirstW(snap, ctypes.byref(entry))
        while ok and len(rows) < limit:
            rows.append({
                "pid": entry.th32ProcessID,
                "ppid": entry.th32ParentProcessID,
                "threads": entry.cntThreads,
                "exe": entry.szExeFile,
                "path": _image(entry.th32ProcessID),
            })
            ok = kernel32.Process32NextW(snap, ctypes.byref(entry))
    finally:
        kernel32.CloseHandle(snap)
    rows.sort(key=lambda r: r["exe"].lower())
    return rows


def grab(out: str) -> None:
    rows = collect()
    if not rows:
        log("! processos: snapshot vazio")
        return
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "processes.txt")
    with open(path, "w", encoding="utf-8", errors="replace") as f:
        f.write(f"# {len(rows)} processos\n")
        f.write("# pid\tppid\tthreads\texe\tcaminho\n")
        for r in rows:
            f.write(f"{r['pid']}\t{r['ppid']}\t{r['threads']}\t{r['exe']}\t{r['path']}\n")
    log(f"+ processos: {len(rows)}")