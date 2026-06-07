# API Design Best Practices

## What You'll Learn
- Resource naming conventions (nouns not verbs)
- API versioning strategies
- Pagination: cursor-based vs offset
- Filtering, sorting, and searching via query parameters
- Consistent error response format
- Rate limiting
- OpenAPI/Swagger documentation
- Idempotency keys
- The 12-factor app methodology

---

## Explanation

### Resource Naming: Nouns, Not Verbs

Your URLs should be nouns that describe resources. The HTTP method is the verb.

```
# Wrong — verbs in URLs
GET  /getUsers
POST /createUser
GET  /getUserById?id=42
POST /deletePost/42

# Right — nouns in URLs, verbs are HTTP methods
GET    /users
POST   /users
GET    /users/42
DELETE /posts/42
```

**Nesting resources:**
```
# Posts belonging to a user
GET /users/42/posts         # Get user 42's posts
POST /users/42/posts        # Create a post for user 42

# But don't nest too deep — max 2 levels
# Bad:
GET /users/42/posts/7/comments/3/likes
# Better:
GET /comments/3/likes       # Shorten by using the resource directly
```

**Always use plural nouns:** `/users` not `/user`, `/posts` not `/post`.

---

### API Versioning

APIs evolve — you'll add new fields, change behavior, remove deprecated features. Versioning lets you make breaking changes without breaking existing clients.

**Option 1: URL versioning** (most common, recommended)
```
/api/v1/users
/api/v2/users   ← breaking change: new response format
```

**Option 2: Header versioning**
```
GET /users
API-Version: 2
```

**Option 3: Content negotiation**
```
GET /users
Accept: application/vnd.myapi.v2+json
```

URL versioning is most visible and easiest to work with. Discord uses URL versioning (`/api/v9/`, `/api/v10/`).

**When to bump the version:**
- Removing a field from responses
- Changing a field's type
- Changing URL structure
- Changing auth scheme

**Never break existing clients.** Keep old versions working for at least 6 months after announcing deprecation.

---

### Pagination

Never return an entire database table in one response. Always paginate.

#### Offset Pagination
Simple to implement, but has issues with large datasets.

```
GET /posts?offset=0&limit=20    # Page 1
GET /posts?offset=20&limit=20   # Page 2
GET /posts?page=3&page_size=20  # Page 3 (same concept, different naming)
```

Response should include pagination metadata:
```json
{
  "items": [...],
  "total": 1234,
  "page": 3,
  "page_size": 20,
  "total_pages": 62,
  "has_next": true,
  "has_previous": true
}
```

**Problem with offset pagination:** If a new item is added while paginating, items shift. A user on page 2 might see a duplicate of an item they already saw on page 1.

#### Cursor-Based Pagination
Better for real-time data and large datasets.

```
GET /messages?limit=50
→ returns items, last item has id="abc123"

GET /messages?cursor=abc123&limit=50
→ returns the next 50 items AFTER cursor
```

Response:
```json
{
  "items": [...],
  "next_cursor": "def456",
  "has_more": true
}
```

**Discord uses cursor-based pagination** for messages — `before`, `after`, and `around` parameters.

---

### Filtering, Sorting, and Searching

All via query parameters:

```
# Filtering
GET /posts?published=true&author_id=42

# Sorting
GET /posts?sort=created_at&order=desc
GET /posts?sort=-created_at        # The minus prefix = descending (common convention)

# Searching
GET /posts?q=python+tutorial       # Full-text search

# Combining all
GET /posts?published=true&q=python&sort=-created_at&page=1&page_size=20
```

Keep query parameter names consistent across all endpoints.

---

### Error Response Format

Always return JSON error responses in a consistent format. Never return HTML for API errors (the default behavior of many frameworks).

```json
{
  "detail": "Post with id 42 not found",
  "code": "POST_NOT_FOUND",
  "status": 404,
  "timestamp": "2024-01-15T10:30:00Z",
  "path": "/posts/42"
}
```

**RFC 7807 Problem Details** is the standard format:
```json
{
  "type": "https://example.com/errors/not-found",
  "title": "Resource Not Found",
  "status": 404,
  "detail": "Post with id 42 not found",
  "instance": "/posts/42"
}
```

In FastAPI, customize the error format globally:
```python
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "status": exc.status_code,
            "path": str(request.url.path),
        },
    )
```

---

### Rate Limiting

Prevent API abuse by limiting how many requests a client can make in a time window.

Common limits:
- Unauthenticated: 60 requests/minute
- Authenticated: 1000 requests/minute
- Specific endpoints (login, register): 5 requests/minute

Return rate limit information in headers (GitHub-style):
```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1709216000
```

When limit is exceeded, return **429 Too Many Requests**.

With FastAPI and slowapi:
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.get("/login")
@limiter.limit("5/minute")
async def login(request: Request, ...):
    ...
```

---

### Idempotency Keys

For critical, non-idempotent operations (payments, email sends, order creation), clients include an **idempotency key** — a unique ID for the request. If the client retries (due to network failure), the server recognizes the key and returns the same result without executing the operation twice.

```
POST /payments
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000
Content-Type: application/json

{"amount": 99.99, "currency": "USD"}
```

The server stores `{idempotency_key → response}` in Redis for 24 hours. If the same key arrives again, return the cached response.

Stripe uses this pattern for all payment operations.

---

### API Documentation Best Practices

FastAPI generates OpenAPI documentation automatically, but you can make it better:

```python
@app.get(
    "/posts/{post_id}",
    response_model=PostResponse,
    summary="Get a post by ID",
    description="Returns a single post. Returns 404 if the post doesn't exist.",
    responses={
        200: {"description": "Post found"},
        404: {"description": "Post not found"},
        401: {"description": "Not authenticated"},
    },
    tags=["Posts"],  # Groups endpoints in /docs
)
async def get_post(post_id: int):
    ...
```

Tags group related endpoints in the Swagger UI:
```python
app = FastAPI()

# Group all user endpoints under the "Users" tag
router = APIRouter(prefix="/users", tags=["Users"])
```

---

### The 12-Factor App Methodology

A set of best practices for building deployable, scalable apps:

1. **Codebase** — One codebase, many deploys. Git repo → production/staging/development.
2. **Dependencies** — Explicitly declare and isolate dependencies (`requirements.txt`, `Pipfile`).
3. **Config** — Store config in environment variables, not in code.
4. **Backing services** — Treat databases, queues, caches as attached resources. Swap them by changing an env var.
5. **Build, release, run** — Strictly separate build stage (compile) from run stage (execute).
6. **Processes** — Run as one or more stateless processes. State goes in the database, not in memory.
7. **Port binding** — Export services via port binding. Your app is self-contained.
8. **Concurrency** — Scale out via process model (more uvicorn workers, not bigger machines).
9. **Disposability** — Start fast, shut down gracefully. Handle SIGTERM properly.
10. **Dev/prod parity** — Keep development, staging, and production as similar as possible.
11. **Logs** — Treat logs as event streams, write to stdout. Let the platform aggregate them.
12. **Admin processes** — Run admin tasks (database migrations) as one-off processes.

This methodology is why we use environment variables for `DATABASE_URL`, `SECRET_KEY`, etc.

---

## Key Concepts

| Concept | Definition |
|---------|-----------|
| Resource | A noun in your API — the thing being managed |
| API versioning | Making breaking changes without breaking existing clients |
| Offset pagination | Pagination using `skip` and `limit` — simple but has issues |
| Cursor pagination | Pagination using an opaque cursor — better for real-time data |
| Rate limiting | Limiting requests per client per time window |
| Idempotency key | Client-generated ID to make non-idempotent requests safe to retry |
| RFC 7807 | Standard for HTTP error response format |
| 12-factor app | Best practices for cloud-native, deployable applications |

---

## Summary

REST APIs use nouns for URLs and HTTP methods as verbs. Always version your API and bump the version for breaking changes. Paginate all list endpoints — prefer cursor-based for real-time data. Return consistent JSON errors in every case. Rate limit your endpoints. Use idempotency keys for critical operations. Follow the 12-factor app methodology: config in env vars, stateless processes, explicit dependencies. FastAPI's auto-generated documentation is a feature — use tags, summaries, and descriptions to make it excellent.
