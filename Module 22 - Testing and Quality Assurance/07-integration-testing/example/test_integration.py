import sqlite3
import pytest
from fastapi.testclient import TestClient
from app import app, get_db


@pytest.fixture(autouse=True)
def clean_db():
    db = get_db()
    db.execute("DELETE FROM items")
    db.commit()
    yield


client = TestClient(app)


# ── API Integration Tests ─────────────────────────────────────────────────────

def test_create_item():
    response = client.post("/items", json={"name": "Widget", "price": 9.99})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Widget"
    assert data["price"] == 9.99
    assert "id" in data


def test_create_and_retrieve_item():
    create_response = client.post("/items", json={"name": "Gadget", "price": 24.99})
    item_id = create_response.json()["id"]

    get_response = client.get(f"/items/{item_id}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Gadget"


def test_get_missing_item_returns_404():
    response = client.get("/items/99999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_create_multiple_items():
    client.post("/items", json={"name": "A", "price": 1.00})
    client.post("/items", json={"name": "B", "price": 2.00})
    client.post("/items", json={"name": "C", "price": 3.00})

    response = client.get("/items")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_delete_item():
    create = client.post("/items", json={"name": "Temp", "price": 0.99})
    item_id = create.json()["id"]

    delete = client.delete(f"/items/{item_id}")
    assert delete.status_code == 204

    get = client.get(f"/items/{item_id}")
    assert get.status_code == 404


# ── Database Integration Tests ────────────────────────────────────────────────

@pytest.fixture
def mem_db():
    conn = sqlite3.connect(":memory:")
    conn.execute("""
        CREATE TABLE users (
            id       INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email    TEXT NOT NULL
        )
    """)
    conn.commit()
    yield conn
    conn.close()


def test_db_insert_and_query(mem_db):
    mem_db.execute(
        "INSERT INTO users (username, email) VALUES (?, ?)", ("alice", "alice@example.com")
    )
    mem_db.commit()

    row = mem_db.execute("SELECT * FROM users WHERE username = ?", ("alice",)).fetchone()
    assert row is not None
    assert row[1] == "alice"
    assert row[2] == "alice@example.com"


def test_db_unique_constraint_enforced(mem_db):
    mem_db.execute("INSERT INTO users (username, email) VALUES (?, ?)", ("bob", "bob@example.com"))
    mem_db.commit()

    with pytest.raises(sqlite3.IntegrityError):
        mem_db.execute("INSERT INTO users (username, email) VALUES (?, ?)", ("bob", "other@example.com"))
