import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

_db_conn: sqlite3.Connection = None


def get_db() -> sqlite3.Connection:
    global _db_conn
    if _db_conn is None:
        _db_conn = sqlite3.connect(":memory:", check_same_thread=False)
        _db_conn.row_factory = sqlite3.Row
        _db_conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id    INTEGER PRIMARY KEY,
                name  TEXT    NOT NULL,
                price REAL    NOT NULL
            )
        """)
    return _db_conn


class ItemIn(BaseModel):
    name: str
    price: float


class ItemOut(BaseModel):
    id: int
    name: str
    price: float


@app.post("/items", response_model=ItemOut, status_code=201)
def create_item(item: ItemIn):
    db = get_db()
    cur = db.execute(
        "INSERT INTO items (name, price) VALUES (?, ?)", (item.name, item.price)
    )
    db.commit()
    return ItemOut(id=cur.lastrowid, name=item.name, price=item.price)


@app.get("/items/{item_id}", response_model=ItemOut)
def get_item(item_id: int):
    db = get_db()
    row = db.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return ItemOut(**dict(row))


@app.get("/items", response_model=list[ItemOut])
def list_items():
    db = get_db()
    rows = db.execute("SELECT * FROM items").fetchall()
    return [ItemOut(**dict(r)) for r in rows]


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    db = get_db()
    db.execute("DELETE FROM items WHERE id = ?", (item_id,))
    db.commit()
