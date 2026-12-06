#!/usr/bin/env python3
"""Adiciona atalhos do módulo 3D e o painel ao vivo ao dashboard do NEXUS OS."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

TARGET = Path("/opt/nexus-os/index.html")
BACKUP = TARGET.with_suffix(".html.bak-avatar")

CSS = """
/* NEXUS 3D — atalhos locais */
.navbtn.navlink{display:grid;place-items:center;color:inherit;text-decoration:none}
.navbtn.navlink:hover{color:var(--mint);background:#192a35}
.side-link{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid #ffffff0b;color:#cfe4e2;text-decoration:none;font-size:10px}
.side-link:last-of-type{border-bottom:0}
.side-link:hover{color:var(--mint)}
.side-link span{color:var(--mint);font-size:12px}
"""

RAIL = """<a class="navbtn navlink" href="http://127.0.0.1:8766/" target="_blank" rel="noopener" aria-label="Avatar NEXUS 3D" title="Avatar NEXUS 3D (nova aba)"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3.2"/><ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(-24 12 12)"/><path d="M19.5 5.5 21 4"/></svg></a><a class="navbtn navlink" href="http://127.0.0.1:3001/" target="_blank" rel="noopener" aria-label="God's Eye View 3D" title="God's Eye View 3D (nova aba)"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.7 3.8 9S14.5 18.4 12 21c-2.5-2.6-3.8-5.7-3.8-9S9.5 5.6 12 3Z"/></svg></a>"""

SIDE = """<article class="sidecard"><div class="card-head" style="margin-bottom:8px"><h3>NEXUS 3D</h3><span class="label">LOCAL</span></div><a class="side-link" href="http://127.0.0.1:8766/" target="_blank" rel="noopener">Avatar 3D + IA<span>&#8599;</span></a><a class="side-link" href="http://127.0.0.1:8766/dashboard" target="_blank" rel="noopener">Dashboard ao vivo<span>&#8599;</span></a><a class="side-link" href="http://127.0.0.1:3001/" target="_blank" rel="noopener">God's Eye View<span>&#8599;</span></a><p style="color:var(--muted);font-size:9px;margin:8px 0 0">Abra um app 3D por vez para manter a fluidez.</p></article>"""

SIDE_OLD = """<article class="sidecard"><div class="card-head" style="margin-bottom:8px"><h3>NEXUS 3D</h3><span class="label">LOCAL</span></div><a class="side-link" href="http://127.0.0.1:8766/" target="_blank" rel="noopener">Avatar 3D + IA<span>&#8599;</span></a><a class="side-link" href="http://127.0.0.1:3001/" target="_blank" rel="noopener">God's Eye View<span>&#8599;</span></a><p style="color:var(--muted);font-size:9px;margin:8px 0 0">Abra um app 3D por vez para manter a fluidez.</p></article>"""

SCRIPT = '<script src="/js/dashboard.js" defer></script>'


def main() -> int:
    if not TARGET.exists():
        print(f"dashboard não encontrado: {TARGET}", file=sys.stderr)
        return 1
    html = TARGET.read_text(encoding="utf-8")
    if (
        "http://127.0.0.1:8766/" in html
        and "NEXUS 3D" in html
        and "Dashboard ao vivo" in html
        and SCRIPT in html
    ):
        print("dashboard já contém os atalhos e o painel ao vivo; nada a fazer")
        return 0
    if "</style>" not in html:
        print("dashboard sem </style>; abortando", file=sys.stderr)
        return 1
    if '<button class="navbtn railbottom"' not in html:
        print("dashboard sem botão de configurações; abortando", file=sys.stderr)
        return 1
    anchor = (
        '<article class="sidecard"><div class="card-head" style="margin-bottom:4px">'
        "<h3>Recursos do sistema</h3>"
    )
    if anchor not in html:
        print("dashboard sem cartão de recursos; abortando", file=sys.stderr)
        return 1

    if not BACKUP.exists():
        shutil.copy2(TARGET, BACKUP)

    if "/* NEXUS 3D — atalhos locais */" not in html:
        html = html.replace("</style>", f"{CSS}</style>", 1)
    if 'class="navbtn navlink"' not in html:
        html = html.replace(
            '<button class="navbtn railbottom"',
            f'{RAIL}<button class="navbtn railbottom"',
            1,
        )
    if SIDE_OLD in html:
        html = html.replace(SIDE_OLD, SIDE, 1)
    elif 'href="http://127.0.0.1:8766/dashboard"' not in html:
        html = html.replace(anchor, f"{SIDE}{anchor}", 1)
    if SCRIPT not in html:
        if "</body>" in html:
            html = html.replace("</body>", f"{SCRIPT}</body>", 1)
        else:
            html += SCRIPT

    TARGET.write_text(html, encoding="utf-8")
    print(f"dashboard atualizado: {TARGET} (backup: {BACKUP})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
