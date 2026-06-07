from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import Optional

from database import get_connection
from auth.router import get_current_user

router = APIRouter()


class ChannelCreate(BaseModel):
    name: str
    description: Optional[str] = None


class MessageCreate(BaseModel):
    content: str


@router.get("/")
def list_channels(current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT id, name, description, created_at FROM channels ORDER BY name"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


@router.post("/", status_code=201)
def create_channel(req: ChannelCreate, current_user: dict = Depends(get_current_user)):
    if len(req.name.strip()) < 2:
        raise HTTPException(400, "Channel name must be at least 2 characters")

    conn = get_connection()
    try:
        existing = conn.execute("SELECT id FROM channels WHERE name = ?", (req.name,)).fetchone()
        if existing:
            raise HTTPException(409, "Channel already exists")

        cur = conn.execute(
            "INSERT INTO channels (name, description, created_by) VALUES (?, ?, ?)",
            (req.name.strip(), req.description, current_user["id"])
        )
        conn.commit()
        row = conn.execute("SELECT * FROM channels WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)
    finally:
        conn.close()


@router.get("/{channel_id}/messages")
def get_messages(
    channel_id: int,
    limit: int = Query(50, ge=1, le=200),
    before_id: Optional[int] = None,
    current_user: dict = Depends(get_current_user),
):
    conn = get_connection()
    try:
        channel = conn.execute("SELECT id FROM channels WHERE id = ?", (channel_id,)).fetchone()
        if not channel:
            raise HTTPException(404, "Channel not found")

        if before_id:
            rows = conn.execute(
                """SELECT m.id, m.content, m.created_at, u.username
                   FROM messages m JOIN users u ON u.id = m.user_id
                   WHERE m.channel_id = ? AND m.id < ?
                   ORDER BY m.created_at DESC LIMIT ?""",
                (channel_id, before_id, limit)
            ).fetchall()
        else:
            rows = conn.execute(
                """SELECT m.id, m.content, m.created_at, u.username
                   FROM messages m JOIN users u ON u.id = m.user_id
                   WHERE m.channel_id = ?
                   ORDER BY m.created_at DESC LIMIT ?""",
                (channel_id, limit)
            ).fetchall()

        messages = [dict(row) for row in rows]
        messages.reverse()
        return messages
    finally:
        conn.close()


@router.post("/{channel_id}/messages", status_code=201)
def post_message(
    channel_id: int,
    req: MessageCreate,
    current_user: dict = Depends(get_current_user),
):
    if not req.content.strip():
        raise HTTPException(400, "Message content cannot be empty")

    conn = get_connection()
    try:
        channel = conn.execute("SELECT id FROM channels WHERE id = ?", (channel_id,)).fetchone()
        if not channel:
            raise HTTPException(404, "Channel not found")

        cur = conn.execute(
            "INSERT INTO messages (channel_id, user_id, content) VALUES (?, ?, ?)",
            (channel_id, current_user["id"], req.content.strip())
        )
        conn.commit()
        row = conn.execute(
            """SELECT m.id, m.content, m.created_at, u.username
               FROM messages m JOIN users u ON u.id = m.user_id
               WHERE m.id = ?""",
            (cur.lastrowid,)
        ).fetchone()
        return dict(row)
    finally:
        conn.close()
