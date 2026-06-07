# Lesson 07 — Integration Testing

## What You'll Learn
How to write integration tests that test multiple components working together, and how they differ from unit tests.

---

## 1. Unit vs Integration vs End-to-End

| Level | Tests | Speed | Coverage |
|-------|-------|-------|----------|
| **Unit** | One function/class in isolation | Very fast | Individual logic |
| **Integration** | Multiple components together | Moderate | Component boundaries |
| **End-to-End** | Full system through UI/API | Slow | User workflows |

The **test pyramid** says: many unit tests, fewer integration tests, very few e2e tests.

---

## 2. What Integration Tests Catch

Unit tests can't catch:

- SQL queries returning wrong data from a real schema
- JSON serialization mismatches between service boundaries
- Middleware modifying requests in unexpected ways
- Database constraint violations your code doesn't handle
- Authentication headers being stripped by middleware

Integration tests catch all of these because they use **real** components.

---

## 3. Integration Testing a FastAPI App

```python
# main.py
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()
items = {}

class Item(BaseModel):
    name: str
    price: float

@app.post("/items/{item_id}")
def create_item(item_id: int, item: Item):
    items[item_id] = item
    return {"id": item_id, **item.model_dump()}

@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in items:
        return {"error": "not found"}, 404
    return items[item_id]
```

```python
# test_integration.py
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)  # spins up the actual app

def test_create_and_retrieve_item():
    # POST to create
    response = client.post("/items/1", json={"name": "Widget", "price": 9.99})
    assert response.status_code == 200
    assert response.json()["name"] == "Widget"

    # GET to retrieve — integration: two endpoints must work together
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json()["price"] == 9.99
```

The `TestClient` runs the app in-process — fast, but uses real routing, middleware, and validation.

---

## 4. Integration Testing with a Real Database

For database integration tests, use a test database or an in-memory SQLite database:

```python
import pytest
import sqlite3

@pytest.fixture
def db():
    conn = sqlite3.connect(":memory:")
    conn.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL
        )
    """)
    yield conn
    conn.close()

def test_insert_and_query_user(db):
    db.execute("INSERT INTO users (username, email) VALUES (?, ?)",
               ("alice", "alice@example.com"))
    db.commit()

    row = db.execute("SELECT * FROM users WHERE username = ?", ("alice",)).fetchone()
    assert row[1] == "alice"
    assert row[2] == "alice@example.com"

def test_unique_constraint(db):
    db.execute("INSERT INTO users (username, email) VALUES (?, ?)",
               ("alice", "alice@example.com"))
    db.commit()

    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO users (username, email) VALUES (?, ?)",
                   ("alice", "other@example.com"))
```

---

## 5. Fixtures: Setup and Teardown

pytest fixtures handle setup/teardown cleanly:

```python
@pytest.fixture(scope="function")  # runs fresh for each test function
def db():
    conn = sqlite3.connect(":memory:")
    # setup
    create_schema(conn)
    seed_test_data(conn)
    yield conn          # test runs here
    conn.close()        # teardown

@pytest.fixture(scope="module")   # runs once per module (shared, faster)
def api_client():
    from myapp import app
    return TestClient(app)
```

---

## 6. Run the Examples

```bash
cd example/
pip install fastapi httpx pytest
python -m pytest test_integration.py -v
```

Expected output:
```
test_integration.py::test_create_and_retrieve_item PASSED
test_integration.py::test_get_missing_item_returns_404 PASSED
test_integration.py::test_create_multiple_items PASSED
test_integration.py::test_db_insert_and_query PASSED
test_integration.py::test_db_unique_constraint_enforced PASSED
```

---

## 7. Integration Test Best Practices

- Use a separate test database — never run integration tests against production
- Reset state between tests (transactions that rollback, or in-memory DBs)
- Keep integration tests focused on **boundaries** — don't retest unit-level logic
- Mark slow integration tests with `@pytest.mark.integration` and run them separately in CI
- Use `scope="session"` fixtures for expensive setup (database migrations) shared across all tests

---

## Key Takeaways

- Integration tests verify that components work correctly **together**
- FastAPI's `TestClient` lets you test full request/response cycles without a network
- Use in-memory databases (SQLite) for fast, isolated database integration tests
- pytest fixtures handle setup/teardown cleanly — prefer them over `setUp`/`tearDown`
- The test pyramid: many unit tests, fewer integration tests, fewest e2e tests
