# API Design

## What You'll Learn
- REST principles and the Richardson Maturity Model
- Resource naming, HTTP semantics, and status codes
- Pagination: offset-based vs cursor-based
- Filtering, sorting, and search
- Error response formats (RFC 7807)
- API versioning strategies
- Rate limiting
- OpenAPI 3.1 documentation
- GraphQL and gRPC trade-offs

---

## Explanation

An API is a contract between your server and everyone who builds against it. Breaking changes in an API are expensive — they break clients you may not control. Thoughtful API design from the start saves enormous pain later.

---

## Key Concepts

### REST and the Richardson Maturity Model

REST (Representational State Transfer) is an architectural style, not a protocol. Richardson's Maturity Model describes four levels of REST adoption:

```
Level 0 — "The Swamp of POX" (Plain Old XML / JSON)
   One endpoint, everything is a POST
   POST /api   {"action": "getUser", "id": "123"}
   POST /api   {"action": "sendMessage", "content": "hi"}

Level 1 — Resources
   Separate endpoints per resource, but verbs in the URL
   POST /users/getUser
   POST /messages/sendMessage

Level 2 — HTTP Verbs (what most people mean by "REST API")
   Nouns in URLs, HTTP verbs carry the action
   GET    /users/123
   POST   /messages
   DELETE /messages/456

Level 3 — HATEOAS (Hypermedia As The Engine Of Application State)
   Responses include links to related actions
   GET /messages/123 → {"id": "123", "content": "hi",
                        "_links": {"delete": "/messages/123",
                                   "channel": "/channels/abc"}}
```

Most production APIs operate at Level 2. Level 3 is rare in practice — it adds complexity for questionable benefit in most JSON APIs.

---

### Resource Naming

**Use nouns, not verbs:**
```
Bad                         Good
──────────────────────      ──────────────────────
/sendMessage                /messages          (POST to create)
/getUser                    /users/{id}        (GET to retrieve)
/deleteChannel              /channels/{id}     (DELETE to remove)
/createGuild                /guilds            (POST to create)
```

**Use plural nouns consistently:**
```
/users          (collection)
/users/123      (specific resource)
/messages       (collection)
/messages/456   (specific resource)
```

**Nested resources for sub-resources:**
```
/guilds/{guild_id}/channels               list channels in a guild
/guilds/{guild_id}/channels/{channel_id}  a specific channel
/channels/{channel_id}/messages           messages in a channel
/users/{user_id}/guilds                   guilds a user belongs to
```

Do not nest more than two levels deep. `/a/{id}/b/{id}/c/{id}/d` is too deep — use query parameters instead:
```
GET /messages?channel_id=abc&author_id=xyz
```

---

### HTTP Semantics

| Method | Safe? | Idempotent? | Use for |
|--------|-------|-------------|---------|
| **GET** | Yes | Yes | Retrieve a resource or collection |
| **POST** | No | No | Create a new resource |
| **PUT** | No | Yes | Replace a resource entirely |
| **PATCH** | No | No* | Partially update a resource |
| **DELETE** | No | Yes | Remove a resource |

- **Safe:** the request does not change server state. GET the same URL 1000 times — the server state is unchanged.
- **Idempotent:** making the same request multiple times has the same effect as making it once. DELETE /messages/123 five times — after the first successful delete, the rest return 404 but the state is the same (message is gone).

**Why idempotency matters:** networks are unreliable. If a client sends a DELETE and the response is lost in transit, it can safely retry — the resource is deleted either way.

**Status codes:**
```
2xx — Success
  200 OK                  General success (GET, PUT, PATCH)
  201 Created             Resource created (POST) — include Location header
  204 No Content          Success with no body (DELETE)

3xx — Redirection
  301 Moved Permanently   URL changed forever (update your bookmarks)
  304 Not Modified        Conditional GET — cached version is still valid

4xx — Client Error (the client did something wrong)
  400 Bad Request         Malformed request body / invalid parameters
  401 Unauthorized        Not authenticated (must log in first)
  403 Forbidden           Authenticated but not authorised
  404 Not Found           Resource does not exist
  409 Conflict            State conflict (e.g., duplicate unique field)
  422 Unprocessable       Request is well-formed but semantically invalid
  429 Too Many Requests   Rate limit exceeded

5xx — Server Error (your server did something wrong)
  500 Internal Server Error   Unhandled exception
  503 Service Unavailable     Server is down or overloaded
```

**401 vs 403:** 401 means "I don't know who you are, please authenticate." 403 means "I know who you are, and you're not allowed."

---

### Pagination

**Offset-based pagination:**
```
GET /messages?page=2&limit=20
GET /messages?offset=40&limit=20

Response:
{
  "data": [...],
  "total": 1250,
  "page": 2,
  "limit": 20,
  "pages": 63
}
```

Problems:
- **Page drift:** if items are inserted between requests, items can appear on two pages or be skipped
- **Performance:** `OFFSET 10000 LIMIT 20` scans 10,020 rows and discards the first 10,000

**Cursor-based pagination (keyset pagination):**
```
GET /messages?limit=50                          (first page)
GET /messages?after=msg_id_abc&limit=50         (next page)
GET /messages?before=msg_id_xyz&limit=50        (previous page)

Response:
{
  "data": [...],
  "has_more": true,
  "cursor": {
    "before": "msg_id_first_in_page",
    "after":  "msg_id_last_in_page"
  }
}
```

Advantages:
- **No page drift:** cursor points to a specific item, unaffected by insertions
- **Performance:** `WHERE id > 'cursor_value' ORDER BY id LIMIT 50` uses the index directly
- **Infinite scroll friendly:** next page appends to the end

**Discord uses cursor-based pagination** for message history. The cursor is a `snowflake` (message ID, which encodes a timestamp). `GET /channels/{id}/messages?before={snowflake}&limit=50` retrieves 50 messages older than the given ID.

---

### Filtering and Sorting

```
GET /messages?author_id=123               filter by author
GET /messages?created_after=2024-01-01    filter by date
GET /messages?content_contains=hello      text search

GET /users?sort=created_at&order=desc     sort descending
GET /users?sort=username&order=asc        sort ascending

# Multiple filters are ANDed
GET /users?role=admin&verified=true&sort=created_at&order=desc
```

**Name filters consistently.** Pick a convention and stick to it:
```
?created_after vs ?created_gt vs ?created[gt]   (pick one style)
```

---

### Error Responses (RFC 7807)

RFC 7807 defines a standard problem detail format for HTTP APIs. Prefer this over custom error formats — clients can handle errors uniformly.

```json
{
  "type":     "https://api.discord-like.com/errors/channel-not-found",
  "title":    "Channel Not Found",
  "status":   404,
  "detail":   "Channel with id 'abc-123' does not exist or you do not have access.",
  "instance": "/channels/abc-123"
}
```

For validation errors, extend with field-level detail:
```json
{
  "type":   "https://api.discord-like.com/errors/validation-error",
  "title":  "Validation Error",
  "status": 422,
  "detail": "One or more fields failed validation.",
  "errors": [
    {"field": "username", "message": "Must be 3–32 alphanumeric characters"},
    {"field": "email",    "message": "Must be a valid email address"}
  ]
}
```

**FastAPI returns RFC 7807-compatible errors by default** for Pydantic validation failures.

---

### API Versioning

**Option 1: URL versioning**
```
GET /v1/messages/123
GET /v2/messages/123
```

Pros: explicit, visible in logs, easy to test with curl, easy to route in reverse proxy.
Cons: URL is supposed to identify a resource, not a version of an API.

**Option 2: Header versioning**
```
GET /messages/123
Accept: application/vnd.discord-like+json;version=2
```

Pros: URLs are stable, semantically correct.
Cons: less visible, harder to test with a browser, requires middleware.

**Option 3: Query parameter**
```
GET /messages/123?api_version=2024-01-01
```

Stripe uses date-based versioning: each API version is the date it was released. Your app is "pinned" to the version from your first API key creation, so Stripe can evolve without breaking existing integrations.

**Discord's approach:** URL versioning (`/api/v10/`). The current Discord API is version 10 (2024). Major versions are released rarely; minor additions are backwards-compatible.

**Rule:** never remove or rename fields in an existing version. Add fields; do not remove them. Breaking changes require a new major version.

---

### Rate Limiting

Rate limiting protects your servers from abuse and ensures fair usage.

**Response headers (Discord's model):**
```
X-RateLimit-Limit:      5           Max requests allowed in the window
X-RateLimit-Remaining:  4           Requests remaining in current window
X-RateLimit-Reset:      1706745600  Unix timestamp when window resets
X-RateLimit-Reset-After: 1.0        Seconds until reset
X-RateLimit-Bucket:     abc123      Bucket identifier (per-route limits)
```

When rate limited, the server returns:
```
HTTP 429 Too Many Requests
Retry-After: 1.0

{"message": "You are being rate limited.", "retry_after": 1.0, "global": false}
```

**Bucket-based rate limiting (Discord):** different routes have different limits. Sending a message to channel A and sending to channel B are in different buckets — they do not share quota. Global limits apply across all routes.

**Rate limit algorithms:**
- **Fixed window:** count requests in a fixed time window. Simple but can allow burst at window boundary.
- **Sliding window:** track requests over the last N seconds. More accurate.
- **Token bucket:** each request consumes a token; tokens refill at a constant rate. Allows bursts up to bucket size.

---

### OpenAPI 3.1

OpenAPI (formerly Swagger) is a machine-readable description of your API. FastAPI auto-generates OpenAPI 3.1 from your Pydantic models and route annotations.

```python
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="Discord-Like API",
    version="1.0.0",
    description="A real-time messaging platform API",
)

class CreateMessageRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=4000,
                         description="The message content")
    tts: bool    = Field(False, description="Whether to use text-to-speech")

class MessageResponse(BaseModel):
    id:         str
    content:    str
    author_id:  str
    channel_id: str
    created_at: str

@app.post(
    "/channels/{channel_id}/messages",
    response_model=MessageResponse,
    status_code=201,
    summary="Create a message",
    description="Post a new message to a channel.",
    tags=["Messages"],
)
async def create_message(channel_id: str, body: CreateMessageRequest):
    ...
```

Visit `http://localhost:8000/docs` for interactive Swagger UI, or `/redoc` for ReDoc. Visit `/openapi.json` for the raw schema — this powers client code generation.

---

### GraphQL Trade-offs

GraphQL is a query language for APIs — clients specify exactly what data they want.

```graphql
# Client asks for exactly these fields — no more, no less
query {
  channel(id: "general") {
    name
    messages(limit: 50) {
      id
      content
      author {
        username
        avatarUrl
      }
    }
  }
}
```

**Advantages:**
- No over-fetching (REST often returns 20 fields when you need 3)
- No under-fetching (REST often requires multiple requests; GraphQL can get everything in one)
- Schema is self-documenting — the type system is the documentation
- Clients evolve independently (add fields without new API versions)

**Disadvantages:**
- **N+1 problem:** fetching 50 messages may trigger 50 separate author lookups. Requires DataLoader batching.
- **No HTTP caching:** GET requests are cacheable by default; GraphQL uses POST. CDN caching requires extra work.
- **Complexity:** schema design, resolver implementation, and performance tuning require expertise.
- **File uploads** are awkward (multipart specification is non-standard).

**When to use GraphQL:** when clients have very diverse data needs (a mobile app needs minimal data; a desktop app needs everything); when you have a public API consumed by many different clients; when frontend and backend teams are separate and move at different speeds.

**Discord does not use GraphQL** for its public API. REST works fine for their use case. GitHub offers both REST and GraphQL APIs.

---

### gRPC

gRPC uses Protocol Buffers (protobuf) — a binary serialisation format — over HTTP/2.

```protobuf
// messages.proto
syntax = "proto3";

service MessageService {
    rpc SendMessage  (SendMessageRequest)  returns (Message);
    rpc StreamMessages (StreamRequest)    returns (stream Message);  // server streaming
    rpc UpdateTyping  (stream TypingEvent) returns (TypingAck);      // client streaming
}

message SendMessageRequest {
    string channel_id = 1;
    string content    = 2;
}

message Message {
    string id         = 1;
    string content    = 2;
    string author_id  = 3;
    int64  created_at = 4;
}
```

**Advantages:**
- **Speed:** binary protobuf is 3–10x smaller than JSON; HTTP/2 multiplexes streams
- **Bidirectional streaming:** native support for server-push and client-streaming
- **Strong typing:** protobuf schema is the contract; client code is generated automatically
- **Code generation:** `protoc` generates client and server code in any language

**Disadvantages:**
- Not human-readable (binary format — hard to debug with curl)
- Not natively supported by browsers (requires gRPC-web with a proxy layer)
- Schema evolution requires care (field numbers must not be reused)

**When to use gRPC:** service-to-service communication inside a microservices backend where performance matters and you control both ends. Discord uses gRPC between internal services. External client-facing APIs are typically REST or WebSocket.

---

## Try It

1. Take the message API from Module 18. Audit it against the Richardson Maturity Model. Are you at Level 2? Are all URLs nouns? Are you using correct HTTP verbs?
2. Add cursor-based pagination to your `GET /channels/{id}/messages` endpoint. Return a `cursor` object in the response with `before` and `after` values.
3. Replace any plain JSON error responses with RFC 7807 format. Use a custom exception handler in FastAPI.
4. Add rate limiting to your API using the `slowapi` library (a FastAPI-compatible rate limiter). Return the `X-RateLimit-*` headers.
5. Visit `http://localhost:8000/docs` on your FastAPI app. Add descriptions, examples, and response schemas to every route using Pydantic `Field()` annotations.

---

## Summary

| Concept | Key rule |
|---------|----------|
| **Resource naming** | Nouns, plural, nested max 2 levels |
| **HTTP verbs** | GET=read, POST=create, PUT=replace, PATCH=update, DELETE=remove |
| **Status codes** | 2xx success, 4xx client error, 5xx server error |
| **Pagination** | Prefer cursor-based for large datasets |
| **Errors** | RFC 7807 — type, title, status, detail |
| **Versioning** | URL versioning is most practical; never break existing versions |
| **Rate limiting** | Return 429 with `Retry-After` and `X-RateLimit-*` headers |
| **GraphQL** | Flexible but complex; N+1 and caching trade-offs |
| **gRPC** | Fast binary; ideal for internal microservice communication |
