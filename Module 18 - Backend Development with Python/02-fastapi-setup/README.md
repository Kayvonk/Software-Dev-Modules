# FastAPI Setup

## What You'll Learn
- Installing and running a FastAPI application
- The structure of a minimal FastAPI app
- Using uvicorn as the ASGI server
- Exploring the auto-generated Swagger UI at /docs
- Understanding the OpenAPI schema

---

## Explanation

### Installing Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- **fastapi** — the web framework
- **uvicorn[standard]** — the ASGI server that runs your app. The `[standard]` extra adds WebSocket support, the uvloop event loop (faster on Linux/Mac), and HTTP/2 support.

Always use a virtual environment:

```bash
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

---

### Running the Server

```bash
uvicorn main:app --reload
```

Breaking this down:
- `main` — the Python file (`main.py`)
- `app` — the FastAPI instance inside that file (`app = FastAPI()`)
- `--reload` — automatically restart the server when you change a file (development only!)

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345]
INFO:     Application startup complete.
```

---

### Visiting Your API

Once running, open your browser:

| URL | What it does |
|-----|-------------|
| `http://localhost:8000/` | Your root endpoint — returns app info |
| `http://localhost:8000/health` | Health check |
| `http://localhost:8000/docs` | Swagger UI — interactive documentation |
| `http://localhost:8000/redoc` | ReDoc — alternative documentation view |
| `http://localhost:8000/openapi.json` | The raw OpenAPI schema (JSON) |

---

### The Swagger UI (/docs)

FastAPI automatically generates an interactive API explorer at `/docs`. This is **not** something you write separately — it's generated from your code.

You can:
- See every endpoint with its URL, method, parameters, and response schema
- Click "Try it out" on any endpoint and execute real requests from the browser
- See the response body, status code, and headers

This is one of FastAPI's killer features. Your API documentation is always up to date because it's generated from your code.

---

### The OpenAPI Schema (/openapi.json)

OpenAPI (formerly Swagger) is the standard format for describing REST APIs. When you visit `/openapi.json`, you get a JSON document that fully describes your API:

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "My First FastAPI App",
    "version": "1.0.0"
  },
  "paths": {
    "/": {
      "get": {
        "summary": "Root",
        "operationId": "root__get",
        "responses": {
          "200": {
            "description": "Successful Response"
          }
        }
      }
    }
  }
}
```

This schema can be imported into tools like Postman, used to generate client SDKs in any language, or shared with frontend developers so they know exactly what the API returns.

---

### ASGI vs WSGI

Traditional Python web frameworks (Flask, Django) use **WSGI** (Web Server Gateway Interface) — synchronous. One request blocks the thread until it completes.

FastAPI uses **ASGI** (Asynchronous Server Gateway Interface) — asynchronous. While waiting for the database, the server can handle other requests. This makes FastAPI much faster under load.

```python
# Synchronous (WSGI style) — blocks while waiting
def get_user(user_id: int):
    user = database.find_user(user_id)  # blocks here!
    return user

# Asynchronous (ASGI style) — releases control while waiting
async def get_user(user_id: int):
    user = await database.find_user(user_id)  # releases to handle other requests
    return user
```

---

## Key Concepts

| Concept | Definition |
|---------|-----------|
| FastAPI | Python web framework for building APIs |
| uvicorn | ASGI server — runs your FastAPI app |
| ASGI | Asynchronous Server Gateway Interface |
| Swagger UI | Auto-generated interactive API documentation at /docs |
| OpenAPI | Standard JSON format for describing REST APIs |
| `--reload` | Auto-restart on file changes (dev only) |

---

## Try It

1. Install the requirements and run the server
2. Visit `http://localhost:8000/docs`
3. Click on "GET /" and then "Try it out" → "Execute"
4. Look at the response body and the `curl` command FastAPI shows you
5. Visit `http://localhost:8000/openapi.json` and read the raw schema

---

## Summary

FastAPI is installed via pip, runs with uvicorn, and automatically generates interactive documentation at `/docs`. The `async def` syntax makes your endpoints non-blocking. The root endpoint returns JSON automatically — no `json.dumps()` needed. FastAPI reads your Python type hints and generates the API schema.
