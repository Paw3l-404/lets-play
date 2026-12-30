import asyncio
from urllib.parse import urlsplit

from anyio import from_thread
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()
clients: set[WebSocket] = set()


@router.websocket("/ws")
async def updates(ws: WebSocket):
    if urlsplit(ws.headers.get("origin", "")).netloc != ws.headers.get("host"):
        await ws.close(code=1008)
        return
    await ws.accept()
    clients.add(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        clients.discard(ws)


async def _send(ws: WebSocket):
    try:
        await asyncio.wait_for(ws.send_text("changed"), 2)
    except Exception:
        clients.discard(ws)


async def _broadcast():
    await asyncio.gather(*(_send(ws) for ws in list(clients)))


def notify():
    from_thread.run(_broadcast)