"""Avatar personality loading and local interface rendering (no fastapi dependency).

Kept free of FastAPI so the personality contract and the rendered
interface can be unit-tested without a web framework installed.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from core.profile_schema import THEME_COLORS

#: Theme name -> (accent colour, glow colour) used by the avatar interface.
THEMES = THEME_COLORS

PERSONALITY_FILE = Path(
    os.environ.get(
        "NEXUS_PERSONALITY_FILE",
        "/etc/nexus-os/personality.json",
    )
)


def load_personality() -> dict[str, object]:
    try:
        profile = json.loads(PERSONALITY_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Cannot load avatar personality: {exc}") from exc
    if (
        not isinstance(profile, dict)
        or not isinstance(profile.get("name"), str)
        or not isinstance(profile.get("theme"), str)
        or profile.get("theme") not in THEMES
    ):
        raise RuntimeError("Avatar personality must contain a name and a supported theme.")
    return profile


def render_interface(profile: dict[str, object]) -> str:
    """Return the local avatar interface for *profile* (name is HTML-escaped)."""
    name = str(profile["name"]).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    accent, glow = THEMES[str(profile["theme"])]
    return f"""<!doctype html>
<html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{name} · NEXU-OS</title>
<style>
body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#07121d;color:#d9f6ff;
font:16px system-ui,sans-serif}}main{{text-align:center;max-width:34rem;padding:2rem}}
.orb{{width:8rem;height:8rem;margin:0 auto 1.5rem;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff,{accent} 18%,#1179a3 52%,#07121d 75%);
box-shadow:0 0 2rem {glow};animation:float 4s ease-in-out infinite}}
@keyframes float{{50%{{transform:translateY(-8px)}}}}@media(prefers-reduced-motion:reduce){{.orb{{animation:none}}}}
p{{color:#a9c8d5}}button{{background:#0e6079;color:white;border:0;border-radius:.5rem;padding:.7rem 1rem}}
input{{box-sizing:border-box;width:100%;margin:.5rem 0;padding:.7rem;border-radius:.5rem;border:1px solid #34778a;background:#0b1d2b;color:#fff}}
</style><main><div class="orb" aria-hidden="true"></div><h1>{name}</h1>
<p>Interface local do avatar. Mensagens são registradas neste dispositivo; não há modelo de linguagem incluído.</p>
<form id="message-form"><label for="message">Mensagem para registrar localmente</label>
<input id="message" maxlength="2000" required autocomplete="off">
<button type="submit">Enviar ao barramento local</button></form><p id="status" role="status" aria-live="polite"></p>
<script>
document.getElementById('message-form').addEventListener('submit', async (event) => {{
  event.preventDefault();
  const status = document.getElementById('status');
  status.textContent = 'Enviando…';
  try {{
    const response = await fetch('/api/message', {{
      method: 'POST',
      headers: {{'Content-Type': 'application/json'}},
      body: JSON.stringify({{text: document.getElementById('message').value}})
    }});
    if (!response.ok) throw new Error('Servidor local indisponível.');
    status.textContent = 'Mensagem armazenada no servidor local.';
  }} catch (error) {{
    status.textContent = error.message;
  }}
}});
</script>
</main></html>"""
