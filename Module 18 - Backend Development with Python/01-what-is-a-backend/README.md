# What Is a Backend?

## What You'll Learn
- The difference between client and server
- How HTTP request/response works
- REST vs GraphQL vs RPC
- What a backend actually does
- How Discord's backend is structured
- Monolith vs microservices
- Why this course uses FastAPI

---

## Explanation

### Client vs Server

Every networked application has at least two sides:

- **Client** — the program the user runs. A browser, a Discord desktop app (Electron), a mobile app. The client displays data and sends requests.
- **Server** — a program running on a machine in a data center somewhere. It receives requests, processes them, and sends back responses. The server holds the source of truth.

The client never stores the real data permanently. When you open Discord, your app sends a request to Discord's servers asking for your servers, channels, and messages. Discord's backend responds with that data and your app renders it.

```
User opens Discord
        │
        ▼
  Electron App (Client)
        │   GET /api/v9/users/@me/guilds
        │   Authorization: Bearer <your_token>
        ▼
  Discord's Backend (Server)
        │   looks up your guilds in the database
        │   returns JSON list of servers
        ▼
  Electron App renders the sidebar
```

---

### The HTTP Request/Response Cycle

HTTP (Hypertext Transfer Protocol) is the language clients and servers use to communicate over the internet. Every interaction follows the same pattern:

1. **Client sends a Request**
   - Method: GET, POST, PUT, DELETE, PATCH
   - URL: `https://discord.com/api/v9/channels/123/messages`
   - Headers: `Authorization`, `Content-Type`, `Accept`
   - Body (optional): JSON data for POST/PUT requests

2. **Server processes the Request**
   - Validates the token (is this user logged in?)
   - Runs business logic (does this user have permission to read this channel?)
   - Queries the database (fetch the last 50 messages)
   - Returns a Response

3. **Server sends a Response**
   - Status code: 200 OK, 201 Created, 401 Unauthorized, 404 Not Found
   - Headers: `Content-Type: application/json`
   - Body: the JSON data

```
REQUEST:
GET /api/v9/channels/123/messages HTTP/1.1
Host: discord.com
Authorization: Bearer eyJhbGciOiJIUzI1NiJ9...
Accept: application/json

RESPONSE:
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 2048

[
  {"id": "9876", "content": "Hello!", "author": {"username": "alice"}},
  {"id": "9877", "content": "Hey there!", "author": {"username": "bob"}}
]
```

---

### REST vs GraphQL vs RPC

There are three main styles of API design:

#### REST (Representational State Transfer)
The most common. Resources are nouns, HTTP methods are verbs.

```
GET    /posts          → list all posts
GET    /posts/42       → get post #42
POST   /posts          → create a new post
PUT    /posts/42       → update post #42
DELETE /posts/42       → delete post #42
```

**Pros:** Simple, cacheable, works everywhere, widely understood.
**Cons:** Can require multiple round trips to get related data (N+1 problem).

#### GraphQL
A query language for your API. Clients ask for exactly what they need.

```graphql
query {
  user(id: "42") {
    name
    email
    posts {
      title
      createdAt
    }
  }
}
```

**Pros:** Clients get exactly what they ask for — no over-fetching or under-fetching. One endpoint.
**Cons:** More complex to implement and cache. Harder to secure (query complexity attacks).

**Discord uses GraphQL internally** for some features.

#### gRPC (Remote Procedure Call)
Calls look like function calls. Uses Protocol Buffers (binary format), much faster than JSON.

```protobuf
service UserService {
  rpc GetUser (GetUserRequest) returns (User);
  rpc CreateUser (CreateUserRequest) returns (User);
}
```

**Pros:** Very fast (binary), strongly typed, great for internal service-to-service communication.
**Cons:** Not human-readable, browser support requires a proxy, requires protobuf tooling.

**Discord uses gRPC between internal microservices** where performance matters most.

**For this course:** We use REST. It's the right choice for most APIs and the skill transfers to everything else.

---

### What a Backend Actually Does

A backend is responsible for:

#### 1. Authentication & Authorization
"Who are you?" and "What are you allowed to do?"
- Verify passwords and issue tokens (JWT)
- Check permissions on every request
- Discord: "Is this user a member of this server? Do they have permission to read this channel?"

#### 2. Business Logic
The rules of your application that aren't about storage or display.
- Discord: When a user sends a message, check if they're banned, apply rate limits, mention notifications, log to audit trail, trigger webhooks.

#### 3. Database Operations
Read and write data persistently.
- Store users, messages, servers, channels
- Handle relationships between data
- Search, filter, paginate

#### 4. File Storage
Users upload images, avatars, attachments. Backends handle storing these (usually to S3 or similar object storage) and serving CDN URLs back to clients.

#### 5. Caching
Frequently-accessed data is expensive to compute or fetch from disk. A backend uses Redis or Memcached to cache results in memory. Discord caches guild member lists in Redis.

#### 6. External Service Integration
Sending emails, SMS, push notifications, payment processing, third-party OAuth.

---

### How Discord's Backend Works

Discord's backend is famously one of the most interesting in the industry:

- **Python** — originally the entire backend, then replaced in hot paths
- **Elixir** — handles real-time messaging (WebSocket connections at massive scale). Elixir runs on the BEAM VM, the same platform as WhatsApp. It handles millions of concurrent connections cheaply.
- **Rust** — handles the most performance-critical services. Discord rewrote their message storage service in Rust and saw 10x performance improvements over Go.
- **Go** — used in several services before some were moved to Rust
- **Java/Kotlin** — mobile push notification pipelines

Discord serves **millions of concurrent users**, with peaks of tens of millions of simultaneous WebSocket connections. No single language or technology handles all of it.

**Why multiple languages?** Each has strengths:
- Elixir excels at concurrency (millions of connections, each managed by a tiny lightweight process)
- Rust excels at predictable performance with no garbage collector pauses
- Python is fast to write and has great libraries (FastAPI, Celery, etc.)

---

### Monolith vs Microservices

#### Monolith
All of your backend code lives in one deployable unit. One codebase, one database, one process to run.

```
┌─────────────────────────────────────┐
│           Chat Application          │
│  ┌──────────┐  ┌──────────────────┐ │
│  │   Auth   │  │    Messaging     │ │
│  └──────────┘  └──────────────────┘ │
│  ┌──────────┐  ┌──────────────────┐ │
│  │  Servers │  │   Notifications  │ │
│  └──────────┘  └──────────────────┘ │
└──────────────────┬──────────────────┘
                   │
              PostgreSQL
```

**Pros:** Simple to develop, test, and deploy. Easy to trace requests. No network overhead between components.
**Cons:** As it grows, a change in one area can break another. Scaling means scaling everything, even parts that don't need it. One bug can crash the whole app.

**Start with a monolith.** Discord started as a monolith. Most successful startups do.

#### Microservices
Each feature area is its own independently deployable service, communicating over the network.

```
┌─────────┐  ┌─────────────┐  ┌─────────────┐
│  Auth   │  │  Messaging  │  │Notification │
│ Service │  │   Service   │  │   Service   │
└────┬────┘  └──────┬──────┘  └──────┬──────┘
     │               │                │
 Postgres         Cassandra         Redis
```

**Pros:** Each service can be scaled independently. Teams can own services independently. Can use the best language/database for each job.
**Cons:** Much more operational complexity. Distributed systems are hard. Network failures, latency, versioning.

**Discord moved to microservices** after they outgrew their monolith — but only after scaling issues made it worth the complexity.

---

### Why FastAPI for This Course

We use **FastAPI** (Python 3.10+) because:

1. **Async by default** — FastAPI is built on asyncio and ASGI. It handles I/O-bound operations (database queries, HTTP calls) without blocking, making it much faster than traditional synchronous frameworks like Flask.

2. **Auto-generated documentation** — By just writing your code, you get free interactive Swagger UI at `/docs` and ReDoc at `/redoc`. No separate documentation to maintain.

3. **Pydantic validation** — Request bodies are automatically validated. If a client sends bad data, FastAPI rejects it with a clear error before your code ever runs.

4. **Type hints throughout** — Python type hints aren't optional in FastAPI — they're used to generate the API schema, validate data, and power your IDE.

5. **Production-proven** — Used by Netflix, Uber, Microsoft, and many others.

6. **Easy to learn** — You can have a working API in 10 lines of code.

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello, World!"}
```

---

## Key Concepts

| Concept | Definition |
|---------|-----------|
| Client | The program the user runs (browser, app) |
| Server | The program running in a data center |
| HTTP | The protocol for client-server communication |
| REST | API design style using HTTP methods and resource URLs |
| GraphQL | Query language for APIs — ask for exactly what you need |
| gRPC | High-performance RPC using binary Protocol Buffers |
| Monolith | Single deployable application |
| Microservices | Many small, independently deployed services |
| FastAPI | Modern Python web framework built on asyncio |

---

## Try It

1. Open your browser's Developer Tools (F12) → Network tab.
2. Go to any website and watch the HTTP requests appear.
3. Click on one — look at the Request Headers, Response Headers, and Response Body.
4. Notice the status codes, content types, and timing.

You're watching the HTTP request/response cycle happen in real time.

---

## Summary

A backend is a server program that handles authentication, business logic, database access, file storage, caching, and external integrations. Clients communicate with backends using HTTP. REST is the most common API style — resources are nouns, HTTP methods are verbs. Discord uses multiple languages (Elixir, Python, Rust) for different services because each has different strengths. We start with a monolith (simpler) and use FastAPI because it's async, auto-documents itself, and validates input automatically.
