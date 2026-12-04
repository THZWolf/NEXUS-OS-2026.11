"""Local avatar interface; no cloud model or remote telemetry is used."""

from __future__ import annotations

import json
import os
from urllib.error import URLError
from urllib.request import Request, urlopen

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from ai.personality import load_personality, render_interface

LOCAL_SERVER_URL = os.environ.get("NEXUS_LOCAL_SERVER_URL", "http://127.0.0.1:8765")

app = FastAPI(title="NEXU-OS Avatar", version="1.0.0")


class Message(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


@app.get("/", response_class=HTMLResponse)
def interface() -> str:
    return render_interface(load_personality())


@app.get("/health")
def health() -> dict[str, object]:
    try:
        profile = load_personality()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"status": "ok", "avatar": profile["name"], "mode": "local"}


@app.post("/api/message", status_code=202)
def submit_message(message: Message) -> dict[str, object]:
    payload = json.dumps(
        {"event_type": "avatar.message", "payload": {"text": message.text}},
        ensure_ascii=True,
    ).encode("utf-8")
    request = Request(
        f"{LOCAL_SERVER_URL}/api/events",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=3) as response:
            result = json.loads(response.read().decode("utf-8"))
    except (OSError, URLError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=503, detail="Local event server unavailable.") from exc
    return {"accepted": True, "event_id": result["id"]}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("ai.avatar_core:app", host="127.0.0.1", port=8766, access_log=False)
