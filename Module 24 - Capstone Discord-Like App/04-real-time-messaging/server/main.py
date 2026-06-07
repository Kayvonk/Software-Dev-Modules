import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../03-backend-api/server'))

from database import init_db, get_connection
from auth.utils import decode_token
from auth.router import router as auth_router
from channels.router import router as channels_router

app = FastAPI(title="ChatApp with WebSockets")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(channels_router, prefix="/channels", tags=["channels"])


class ConnectionManager:
    def __init__(self):
        # channel_id → list of (websocket, user_info)
        self._channels: dict[int, list[tuple[WebSocket, dict]]] = {}

    def join_channel(self, channel_id: int, ws: WebSocket, user: dict):
        if channel_id not in self._channels:
            self._channels[channel_id] = []
        if not any(w == ws for w, _ in self._channels[channel_id]):
            self._channels[channel_id].append((ws, user))

    def leave_channel(self, channel_id: int, ws: WebSocket):
        if channel_id in self._channels:
            self._channels[channel_id] = [
                (w, u) for w, u in self._channels[channel_id] if w != ws
            ]

    def disconnect_all(self, ws: WebSocket):
        for channel_id in list(self._channels.keys()):
            self.leave_channel(channel_id, ws)

    async def broadcast(self, channel_id: int, message: dict, exclude: WebSocket = None):
        if channel_id not in self._channels:
            return
        dead = []
        for ws, _ in self._channels[channel_id]:
            if ws == exclude:
                continue
            try:
                await ws.send_text(json.dumps(message))
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.leave_channel(channel_id, ws)


manager = ConnectionManager()


@app.on_event("startup")
def startup():
    init_db()


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket, token: str = Query(...)):
    try:
        payload = decode_token(token)
        user = {"id": int(payload["sub"]), "username": payload["username"]}
    except Exception:
        await ws.close(code=4001, reason="Invalid token")
        return

    await ws.accept()
    await ws.send_text(json.dumps({"type": "connected", "username": user["username"]}))

    try:
        while True:
            raw = await ws.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await ws.send_text(json.dumps({"type": "error", "message": "Invalid JSON"}))
                continue

            msg_type = msg.get("type")

            if msg_type == "join":
                channel_id = int(msg.get("channel_id", 0))
                conn = get_connection()
                channel = conn.execute("SELECT id FROM channels WHERE id = ?", (channel_id,)).fetchone()
                conn.close()
                if not channel:
                    await ws.send_text(json.dumps({"type": "error", "message": "Channel not found"}))
                    continue
                manager.join_channel(channel_id, ws, user)
                await manager.broadcast(channel_id, {
                    "type": "user_joined",
                    "channel_id": channel_id,
                    "username": user["username"],
                })

            elif msg_type == "leave":
                channel_id = int(msg.get("channel_id", 0))
                manager.leave_channel(channel_id, ws)

            elif msg_type == "message":
                channel_id = int(msg.get("channel_id", 0))
                content = str(msg.get("content", "")).strip()
                if not content:
                    continue

                conn = get_connection()
                try:
                    cur = conn.execute(
                        "INSERT INTO messages (channel_id, user_id, content) VALUES (?, ?, ?)",
                        (channel_id, user["id"], content)
                    )
                    conn.commit()
                    row = conn.execute(
                        "SELECT id, created_at FROM messages WHERE id = ?", (cur.lastrowid,)
                    ).fetchone()

                    broadcast_msg = {
                        "type": "new_message",
                        "id": row["id"],
                        "channel_id": channel_id,
                        "username": user["username"],
                        "content": content,
                        "created_at": row["created_at"],
                    }
                    await manager.broadcast(channel_id, broadcast_msg)
                finally:
                    conn.close()

            else:
                await ws.send_text(json.dumps({"type": "error", "message": f"Unknown type: {msg_type}"}))

    except WebSocketDisconnect:
        manager.disconnect_all(ws)


@app.get("/health")
def health():
    return {"status": "ok"}
