# Capstone Lesson 06 — Authentication Flow

## What You'll Learn
How the complete authentication flow works across the backend (JWT generation) and Electron client (token storage, protected routes).

---

## The Full Auth Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                     REGISTRATION                                 │
│                                                                  │
│  Client                          Server                          │
│  ──────                          ──────                          │
│  POST /auth/register ──────────► Validate input                  │
│  { username, email, password }   Hash password with bcrypt       │
│                                  INSERT INTO users (...)         │
│                ◄─────────────── { access_token, user_id, ... }  │
│  Store token                                                     │
│  Redirect to chat                                                │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                       LOGIN                                      │
│                                                                  │
│  Client                          Server                          │
│  ──────                          ──────                          │
│  POST /auth/login ─────────────► Lookup user by email           │
│  { email, password }             bcrypt.verify(password, hash)   │
│                                  Generate JWT (24h expiry)       │
│                ◄─────────────── { access_token, user_id, ... }  │
│  Store token in memory                                           │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│              AUTHENTICATED REQUESTS                              │
│                                                                  │
│  Client                          Server                          │
│  ──────                          ──────                          │
│  GET /channels ────────────────► Extract Bearer token           │
│  Authorization: Bearer eyJ...    jwt.decode(token, SECRET_KEY)   │
│                                  Extract user_id from payload    │
│                ◄─────────────── [{ id, name, ... }]             │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│              WEBSOCKET AUTHENTICATION                            │
│                                                                  │
│  Client                          Server                          │
│  ──────                          ──────                          │
│  WS /ws?token=eyJ... ──────────► jwt.decode(token)              │
│                                  If invalid → close(4001)        │
│                ◄─────────────── {"type": "connected", ...}      │
└─────────────────────────────────────────────────────────────────┘
```

---

## Why JWT for WebSockets?

HTTP authentication headers work for REST requests, but WebSocket connections use a different handshake. Passing the token as a query parameter (`?token=...`) is the standard approach for WebSocket auth.

**Security consideration:** Query parameters can appear in server logs. For production, consider passing the token in the first WebSocket message instead.

---

## Token Storage

In the Electron client, the JWT is stored in memory (a JS variable). This means:
- Token is lost when the app closes (user must log in again)
- Token is never written to disk in this demo

For a production app, store it in the OS keychain:
- Windows: Windows Credential Manager via `keytar`
- macOS: Keychain
- Linux: libsecret

```typescript
// With keytar npm package
import * as keytar from "keytar";

await keytar.setPassword("ChatApp", "jwt", token);
const token = await keytar.getPassword("ChatApp", "jwt");
```

---

## Token Expiry and Refresh

JWTs expire (24 hours in this app). When a request returns 401:

1. Check if a refresh token exists
2. Use the refresh token to get a new access token
3. Retry the original request

This app uses a simple "re-login on 401" approach for clarity. Real apps implement automatic token refresh.

---

## Password Security

The server uses bcrypt to hash passwords:

```python
import bcrypt

# Registration: hash the password (takes ~100ms intentionally)
password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

# Login: verify (same ~100ms delay)
is_valid = bcrypt.checkpw(password.encode(), stored_hash.encode())
```

The intentional slowness of bcrypt prevents brute-force attacks — even if someone steals the database, cracking passwords takes years per attempt.

---

## Security Checklist

| Item | Status in This App |
|------|-------------------|
| Passwords hashed with bcrypt | ✅ |
| JWT signed with secret key | ✅ |
| Token expiry (24h) | ✅ |
| HTTPS (TLS) | Use Nginx in production |
| Token in secure storage | ✅ (memory; use keytar for production) |
| Rate limiting on login | ❌ (add for production) |
| Account lockout after failed attempts | ❌ (add for production) |
| Email verification | ❌ (add for production) |

---

## Key Takeaways

- JWT authentication is stateless — the server doesn't store sessions, just verifies signatures
- WebSocket auth uses query parameters because connection headers can't be set in browsers
- bcrypt's intentional slowness is the defense against offline password cracking
- Store tokens in the OS keychain for production Electron apps, not in memory or localStorage
- Always expire tokens — 24 hours is a common default; add refresh tokens for smooth UX
