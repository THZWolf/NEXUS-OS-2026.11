"""Loopback-only FastAPI event service backed by a durable SQLite database."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field

from core.event_store import connect, events_after, initialize_database, record_event
from core.local_protocol import (
    open_login_payload,
    resolve_login_key,
    run_nhl_conversation,
    seal_login_payload,
)
from core.login_crypto import LoginCrypto
from core.server_policy import origin_allowed

_login_crypto: LoginCrypto | None = None


def _get_login_crypto() -> LoginCrypto:
    global _login_crypto
    if _login_crypto is None:
        _login_crypto = LoginCrypto(resolve_login_key())
    return _login_crypto


class EventInput(BaseModel):
    event_type: str = Field(min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9._-]+$")
    payload: dict[str, str] = Field(default_factory=dict)


class LoginSealInput(BaseModel):
    payload: str = Field(min_length=1, max_length=2048)


class LoginOpenInput(BaseModel):
    cipher: str = Field(min_length=1, max_length=8192)


class NhlConverseInput(BaseModel):
    sender: str = Field(min_length=1, max_length=64)
    receiver: str = Field(min_length=1, max_length=64)
    arguments: list[str] = Field(min_length=1, max_length=32)


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="NEXU-OS Local Service",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


@app.get("/health")
def health() -> dict[str, str]:
    with connect() as connection:
        connection.execute("SELECT 1").fetchone()
    return {"status": "ok", "database": "ok"}


@app.post("/api/events", status_code=201)
def create_event(event: EventInput) -> dict[str, int]:
    return {"id": record_event(event.event_type, event.payload)}


@app.get("/api/events")
def list_events(after: int = 0, limit: int = 100) -> list[dict[str, object]]:
    return events_after(after, limit)


@app.post("/api/login/seal")
def seal_login(body: LoginSealInput) -> dict[str, str]:
    try:
        return seal_login_payload(body.payload, _get_login_crypto())
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/login/open")
def open_login(body: LoginOpenInput) -> dict[str, str]:
    try:
        return open_login_payload(body.cipher, _get_login_crypto())
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid or tampered login ciphertext.") from exc


@app.post("/api/nhl/converse")
def nhl_converse(body: NhlConverseInput) -> dict[str, object]:
    try:
        return run_nhl_conversation(body.sender, body.receiver, body.arguments)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.websocket("/api/events/live")
async def live_events(websocket: WebSocket) -> None:
    if not origin_allowed(websocket.headers.get("origin")):
        await websocket.close(code=1008)
        return
    await websocket.accept()
    after = 0
    try:
        while True:
            events = list_events(after=after, limit=100)
            for event in events:
                await websocket.send_json(event)
                after = int(event["id"])
            await asyncio.sleep(0.5)
    except WebSocketDisconnect:
        return


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "core.local_server:app",
        host="127.0.0.1",
        port=8765,
        access_log=False,
        workers=1,
    )
