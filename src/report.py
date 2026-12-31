"""Gera um relatório HTML autocontido do pacote coletado."""

import html
import os
from datetime import datetime, timezone

from .util import log

CSS = """
:root{--bg:#0b0f14;--panel:#131a23;--line:#1f2a37;--fg:#e6edf3;--muted:#8b949e;
--accent:#2f81f7;--ok:#3fb950;--warn:#d29922;--mono:ui-monospace,Consolas,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);
font:14px/1.6 "Segoe UI",system-ui,-apple-system,sans-serif}
header{padding:28px 32px;border-bottom:1px solid var(--line);background:var(--panel)}
h1{margin:0;font-size:22px;letter-spacing:.5px}
h1 span{color:var(--accent)}
.sub{color:var(--muted);font-size:12px;margin-top:6px;font-family:var(--mono)}
main{padding:24px 32px;max-width:1180px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:28px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px}
.card .n{font-size:26px;font-weight:700;font-family:var(--mono)}
.card .l{font-size:11px;text-transform:uppercase;letter-spacing:1px;color:var(--muted)}
.card.a{border-color:var(--accent)}.card.a .n{color:var(--accent)}
.card.g .n{color:var(--ok)}.card.w .n{color:var(--warn)}
section{background:var(--panel);border:1px solid var(--line);border-radius:10px;
margin-bottom:18px;overflow:hidden}
section>h2{margin:0;padding:12px 18px;font-size:13px;text-transform:uppercase;
letter-spacing:1px;color:var(--muted);border-bottom:1px solid var(--line);background:#0f151d}
pre{margin:0;padding:16px 18px;font-family:var(--mono);font-size:12px;line-height:1.55;
white-space:pre-wrap;word-break:break-word;max-height:520px;overflow:auto;color:#c9d5e1}
table{width:100%;border-collapse:collapse;font-size:12px;font-family:var(--mono)}
th{text-align:left;padding:8px 14px;color:var(--muted);font-weight:600;
border-bottom:1px solid var(--line);text-transform:uppercase;font-size:10px;letter-spacing:1px}
td{padding:6px 14px;border-bottom:1px solid #161d27;word-break:break-all}
tr:hover td{background:#0f151d}
.empty{padding:14px 18px;color:var(--muted);font-style:italic;font-size:12px}
footer{padding:20px 32px;color:var(--muted);font-size:11px;font-family:var(--mono);
border-top:1px solid var(--line)}
"""


def _esc(v) -> str:
    return html.escape(str(v if v is not None else ""), quote=True)


def _read(path: str, limit: int = 400_000) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read(limit)
    except Exception:
        return ""


def _block(title: str, body: str, empty: str = "sem dados") -> str:
    if not body.strip():
        return f'<section><h2>{_esc(title)}</h2><p class="empty">{_esc(empty)}</p></section>'
    return f'<section><h2>{_esc(title)}</h2><pre>{_esc(body)}</pre></section>'


def _processes(path: str) -> str:
    text = _read(path, 900_000)
    if not text.strip():
        return '<section><h2>processos</h2><p class="empty">sem dados</p></section>'
    rows = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 5:
            continue
        pid, ppid, thr, exe, full = parts[:5]
        rows.append(
            f"<tr><td>{_esc(pid)}</td><td>{_esc(ppid)}</td><td>{_esc(thr)}</td>"
            f"<td>{_esc(exe)}</td><td>{_esc(full)}</td></tr>"
        )
    table = ("<table><thead><tr><th>pid</th><th>ppid</th><th>threads</th>"
             "<th>exe</th><th>caminho</th></tr></thead><tbody>"
             + "".join(rows) + "</tbody></table>")
    return f'<section><h2>processos ({len(rows)})</h2>{table}</section>'


def _inventory(work: str):
    total, by_area = 0, {}
    for root, _, files in os.walk(work):
        rel = os.path.relpath(root, work)
        area = rel.split(os.sep)[0] if rel != "." else "raiz"
        if files:
            by_area[area] = by_area.get(area, 0) + len(files)
            total += len(files)
    return total, by_area


def build(work: str) -> str:
    total, by_area = _inventory(work)
    summary = _read(os.path.join(work, "summary.txt"))
    keylog = _read(os.path.join(work, "Keylog", "keylog.txt"), 600_000)
    host = os.environ.get("COMPUTERNAME", "?")
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    areas = "".join(
        f'<div class="card"><div class="n">{v}</div><div class="l">{_esc(k)}</div></div>'
        for k, v in sorted(by_area.items(), key=lambda kv: -kv[1])
    )
    key_lines = len([l for l in keylog.splitlines() if l.strip()])
    proc_count = len([l for l in _read(os.path.join(work, "processes.txt")).splitlines()
                      if l.strip() and not l.startswith("#")])
    audio = "presente" if os.path.isfile(os.path.join(work, "Audio", "mic.wav")) else "ausente"

    doc = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SENTINEL — {_esc(host)}</title><style>{CSS}</style></head>
<body>
<header>
  <h1>SENTINEL <span>/</span> relatório de coleta</h1>
  <div class="sub">{_esc(host)} · {_esc(os.environ.get("USERNAME", "?"))} · {_esc(stamp)}</div>
</header>
<main>
  <div class="grid">
    <div class="card a"><div class="n">{total}</div><div class="l">arquivos</div></div>
    <div class="card g"><div class="n">{proc_count}</div><div class="l">processos</div></div>
    <div class="card"><div class="n">{key_lines}</div><div class="l">linhas keylog</div></div>
    <div class="card w"><div class="n">{_esc(audio)}</div><div class="l">áudio</div></div>
    <div class="card"><div class="n">{len(by_area)}</div><div class="l">áreas</div></div>
  </div>
  <div class="grid">{areas}</div>
  {_block("sistema / clipboard / wi-fi", summary)}
  {_processes(os.path.join(work, "processes.txt"))}
  {_block("keylogger", keylog)}
  {_block("áudio", _read(os.path.join(work, "Audio", "devices.txt")), "microfone não capturado")}
</main>
<footer>gerado por SENTINEL · {_esc(stamp)}</footer>
</body></html>"""

    path = os.path.join(work, "report.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
    log(f"+ relatório: {os.path.getsize(path)} bytes")
    return path