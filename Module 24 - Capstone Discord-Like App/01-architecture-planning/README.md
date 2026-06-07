# Capstone Lesson 01 — Architecture Planning

## What You'll Build
A Discord-like chat application with:
- User registration and JWT authentication
- Multiple channels (servers / rooms)
- Real-time messaging via WebSockets
- Message history stored in PostgreSQL
- An Electron desktop client

---

## System Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Electron Client                     │
│  ┌──────────────┐  ┌──────────────┐                 │
│  │   Renderer   │  │  Main Process│                 │
│  │  (HTML/CSS/  │  │  (Node.js)   │                 │
│  │  TypeScript) │  │              │                 │
│  └──────┬───────┘  └──────┬───────┘                │
│         │ IPC              │                         │
└─────────┼──────────────────┼─────────────────────── ┘
          │ REST / WebSocket │
          ▼                  ▼
┌─────────────────────────────────────────────────────┐
│               Python FastAPI Backend                 │
│  ┌────────────┐  ┌──────────────┐  ┌─────────────┐ │
│  │ REST API   │  │  WebSocket   │  │  Auth / JWT │ │
│  │ /users     │  │  /ws/{token} │  │             │ │
│  │ /channels  │  │              │  │             │ │
│  │ /messages  │  │              │  │             │ │
│  └────────┬───┘  └──────┬───────┘  └─────────────┘ │
│           │              │                           │
└───────────┼──────────────┼───────────────────────── ┘
            ▼              ▼
┌─────────────────────────────────────────────────────┐
│                  PostgreSQL                          │
│  users  │  channels  │  messages  │  memberships    │
└─────────────────────────────────────────────────────┘
```

---

## Tech Stack Decisions

| Component | Technology | Why |
|-----------|-----------|-----|
| Backend language | Python | FastAPI is the fastest Python framework; async support |
| Web framework | FastAPI | Native async, WebSocket support, Pydantic validation, auto-docs |
| Database | PostgreSQL | Relational, reliable, full-text search, JSON support |
| ORM | SQLAlchemy | Industry standard, supports async |
| Auth | JWT (PyJWT) | Stateless, scalable, works with WebSockets |
| Password hashing | bcrypt | Industry standard, intentionally slow |
| WebSockets | FastAPI native | No extra library needed |
| Desktop client | Electron + TypeScript | Cross-platform, web tech, how Discord is built |
| Containerization | Docker Compose | One command to start everything |

---

## Data Flow: Sending a Message

```
User types message in Electron client
        ↓
TypeScript renderer captures input
        ↓
Sends via WebSocket: {"type": "message", "channel_id": 1, "content": "Hello!"}
        ↓
FastAPI WebSocket handler receives message
        ↓
Validates JWT (from initial connection)
        ↓
Saves to PostgreSQL: INSERT INTO messages (...)
        ↓
Broadcasts to all connected clients in channel:
  {"type": "new_message", "author": "alice", "content": "Hello!", "timestamp": ...}
        ↓
Each Electron client's WebSocket receives broadcast
        ↓
TypeScript renderer appends message to UI
```

---

## Project Structure

```
capstone/
├── server/                     # FastAPI backend
│   ├── main.py                 # App entry point
│   ├── database.py             # SQLAlchemy setup
│   ├── models.py               # ORM models
│   ├── schemas.py              # Pydantic schemas
│   ├── auth/
│   │   ├── router.py           # /register, /login
│   │   └── utils.py            # JWT helpers, bcrypt
│   ├── channels/
│   │   └── router.py           # GET/POST /channels
│   ├── messages/
│   │   └── router.py           # GET /messages, WebSocket
│   └── requirements.txt
│
├── client/                     # Electron frontend
│   ├── main.ts                 # Electron main process
│   ├── preload.ts              # IPC bridge
│   ├── renderer/
│   │   ├── index.html
│   │   ├── style.css
│   │   └── app.ts              # UI logic, WebSocket client
│   ├── package.json
│   └── tsconfig.json
│
├── docker-compose.yml          # Starts server + postgres
└── README.md
```

---

## Build Order

Build the capstone in this order — each lesson adds a layer:

1. **Database schema** (Lesson 02) — design tables before writing code
2. **Backend API** (Lesson 03) — REST endpoints for users, channels, messages
3. **Real-time messaging** (Lesson 04) — WebSocket broadcast
4. **Desktop client** (Lesson 05) — Electron app that connects to the API
5. **Auth flow** (Lesson 06) — register, login, JWT on all protected routes
6. **Deployment** (Lesson 07) — Docker Compose + production config

---

## API Endpoints (Preview)

```
POST   /auth/register          { username, email, password } → { token, user }
POST   /auth/login             { email, password } → { token, user }
GET    /channels               → [{ id, name, description }]
POST   /channels               { name, description } → channel
GET    /channels/{id}/messages → [{ id, author, content, created_at }]
WS     /ws?token={jwt}         → real-time message stream
```

---

## Key Takeaways

- Design the architecture before writing code — understand data flow end to end
- Choose your stack based on the problem: FastAPI for async Python APIs, PostgreSQL for relational data, Electron for cross-platform desktop
- Build in layers: database → API → real-time → client → auth → deploy
- The architecture here is a simplified but realistic version of how Discord is structured
