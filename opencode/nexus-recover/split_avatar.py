"""One-shot: split avatar_core.py into ai/personality.py + a thin avatar_core.py.

Extracts every moved block byte-for-byte from the original file so the pt-BR
HTML cannot be corrupted by transcription.
"""

from pathlib import Path

ROOT = Path(r"D:\submission.zip\NEXUS\nexus-os")
AVATAR = ROOT / "ai" / "avatar_core.py"

raw = AVATAR.read_bytes().decode("utf-8")
NL = "\r\n" if "\r\n" in raw else "\n"


def between(text: str, start: str, end: str) -> str:
    i = text.index(start)
    j = text.index(end, i)
    return text[i:j]


def join_lines(lines: list[str]) -> str:
    return NL.join(lines)


# --- extract verbatim blocks ----------------------------------------------
personality_file = between(raw, "PERSONALITY_FILE = Path(", "LOCAL_SERVER_URL").rstrip()
load_fn = between(raw, "def load_personality() -> dict[str, object]:", '@app.get("/", response_class').rstrip()

html_start = raw.index('    return f"""<!doctype html>')
html_end = raw.index('</main></html>"""') + len('</main></html>"""')
html_block = raw[html_start:html_end]

name_lines = between(raw, '    name = str(profile["name"])', '    return f"""').rstrip()

# --- assemble ai/personality.py -------------------------------------------
header = join_lines(
    [
        '"""Avatar personality loading and local interface rendering (no fastapi dependency).',
        "",
        "Kept free of FastAPI so the personality contract and the rendered",
        "interface can be unit-tested without a web framework installed.",
        '"""',
        "",
        "from __future__ import annotations",
        "",
        "import json",
        "import os",
        "from pathlib import Path",
        "",
        "from core.profile_schema import THEME_COLORS",
        "",
        "#: Theme name -> (accent colour, glow colour) used by the avatar interface.",
        "THEMES = THEME_COLORS",
        "",
        "",
    ]
)

render_fn = join_lines(
    [
        "def render_interface(profile: dict[str, object]) -> str:",
        '    """Return the local avatar interface for *profile* (name is HTML-escaped)."""',
    ]
    + [""]  # placeholder, fixed below
)

# render_interface: signature, then verbatim name/accent lines, then the f-string
render_lines = [
    "def render_interface(profile: dict[str, object]) -> str:",
    '    """Return the local avatar interface for *profile* (name is HTML-escaped)."""',
]
render_fn = join_lines(render_lines + [""]) + name_lines + NL + html_block + NL

personality_py = header + personality_file + NL + NL + NL + load_fn + NL + NL + NL + render_fn

# ensure trailing newline
if not personality_py.endswith(NL):
    personality_py += NL

(ROOT / "ai" / "personality.py").write_bytes(personality_py.encode("utf-8"))

# --- rewrite avatar_core.py -------------------------------------------------
avatar_core = join_lines(
    [
        '"""Local avatar interface; no cloud model or remote telemetry is used."""',
        "",
        "from __future__ import annotations",
        "",
        "import json",
        "import os",
        "from urllib.error import URLError",
        "from urllib.request import Request, urlopen",
        "",
        "from fastapi import FastAPI, HTTPException",
        "from fastapi.responses import HTMLResponse",
        "from pydantic import BaseModel, Field",
        "",
        "from ai.personality import load_personality, render_interface",
        "",
        'LOCAL_SERVER_URL = os.environ.get("NEXUS_LOCAL_SERVER_URL", "http://127.0.0.1:8765")',
        "",
        'app = FastAPI(title="NEXU-OS Avatar", version="1.0.0")',
        "",
        "",
        "class Message(BaseModel):",
        "    text: str = Field(min_length=1, max_length=2000)",
        "",
        "",
        '@app.get("/", response_class=HTMLResponse)',
        "def interface() -> str:",
        "    return render_interface(load_personality())",
        "",
        "",
        '@app.get("/health")',
        "def health() -> dict[str, object]:",
        "    try:",
        "        profile = load_personality()",
        "    except RuntimeError as exc:",
        "        raise HTTPException(status_code=503, detail=str(exc)) from exc",
        '    return {"status": "ok", "avatar": profile["name"], "mode": "local"}',
        "",
        "",
        '@app.post("/api/message", status_code=202)',
        "def submit_message(message: Message) -> dict[str, object]:",
        "    payload = json.dumps(",
        '        {"event_type": "avatar.message", "payload": {"text": message.text}},',
        "        ensure_ascii=True,",
        '    ).encode("utf-8")',
        "    request = Request(",
        '        f"{LOCAL_SERVER_URL}/api/events",',
        "        data=payload,",
        '        headers={"Content-Type": "application/json"},',
        '        method="POST",',
        "    )",
        "    try:",
        "        with urlopen(request, timeout=3) as response:",
        '            result = json.loads(response.read().decode("utf-8"))',
        "    except (OSError, URLError, json.JSONDecodeError) as exc:",
        '        raise HTTPException(status_code=503, detail="Local event server unavailable.") from exc',
        '    return {"accepted": True, "event_id": result["id"]}',
        "",
        "",
        'if __name__ == "__main__":',
        "    import uvicorn",
        "",
        '    uvicorn.run("ai.avatar_core:app", host="127.0.0.1", port=8766, access_log=False)',
        "",
    ]
)
AVATAR.write_bytes(avatar_core.encode("utf-8"))

# --- verify the moved HTML is byte-identical -------------------------------
orig = (Path(__import__("os").environ["TEMP"]) / "opencode" / "nexus-recover" / "avatar_core.orig.py")
orig_raw = orig.read_bytes().decode("utf-8")
orig_html = orig_raw[orig_raw.index('    return f"""<!doctype html>') : orig_raw.index('</main></html>"""') + len('</main></html>"""')]
new_personality = (ROOT / "ai" / "personality.py").read_bytes().decode("utf-8")
new_html = new_personality[new_personality.index('    return f"""<!doctype html>') : new_personality.index('</main></html>"""') + len('</main></html>"""')]

print(f"HTML byte-identical: {orig_html == new_html}")
print(f"personality.py bytes: {(ROOT / 'ai' / 'personality.py').stat().st_size}")
print(f"avatar_core.py bytes: {AVATAR.stat().st_size}")

# compile-check both (avatar_core imports fastapi -> syntax only via compile)
compile(personality_py, "personality.py", "exec")
compile(avatar_core, "avatar_core.py", "exec")
print("syntax OK")
