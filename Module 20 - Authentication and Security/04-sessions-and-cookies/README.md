# Sessions and Cookies

## What You'll Learn
- How cookie-based session authentication works
- The three critical cookie security flags: HttpOnly, Secure, SameSite
- How CSRF attacks work and how SameSite prevents them
- Session fixation attacks and how to prevent them
- When to use sessions vs JWTs

---

## Explanation

### How Sessions Work

```
1. User submits login form (POST /login)
       |
2. Server validates credentials
       |
3. Server creates session data: {user_id: 123, role: "admin"}
   Server signs it and stores in cookie
       |
4. Response includes Set-Cookie header:
   Set-Cookie: session=<signed-token>; HttpOnly; Secure; SameSite=Lax
       |
5. Browser stores the cookie — sends it automatically on every future request to this domain

6. Subsequent request (GET /me)
   Browser sends: Cookie: session=<signed-token>
       |
7. Server reads and verifies the cookie
   Server extracts session data
       |
8. Server responds with user-specific data
```

The key: the browser handles cookie storage and transmission automatically. The user never sees or manages the token — it is completely transparent.

---

### The Three Cookie Security Flags

**HttpOnly** — the most important flag

```
Set-Cookie: session=abc123; HttpOnly
```

When `HttpOnly` is set, JavaScript **cannot** read this cookie. `document.cookie` will not include it. `fetch()` with `credentials: 'include'` will send it, but JavaScript cannot access the value.

Why this matters: if an attacker injects malicious JavaScript into your page (XSS attack), they cannot steal session cookies. Without HttpOnly, the attacker can do `document.cookie` and send all cookies to their server.

**Secure** — HTTPS-only transmission

```
Set-Cookie: session=abc123; Secure
```

The browser only sends this cookie over HTTPS connections. If your site is accessed over HTTP (even temporarily, even as a redirect), the cookie is not sent. This prevents cookie theft on unencrypted connections (coffee shop WiFi).

In development (localhost), you typically set `secure=False` because localhost is HTTP. Always set `secure=True` in production.

**SameSite** — CSRF prevention

```
Set-Cookie: session=abc123; SameSite=Lax
```

Controls when the browser sends the cookie on cross-site requests:

| SameSite | Browser sends cookie when...                                            |
|----------|-------------------------------------------------------------------------|
| `Strict` | Only on same-origin requests (cookie is NOT sent if user clicked a link from another site) |
| `Lax`    | Same-origin requests + top-level navigations (clicking links) from other sites |
| `None`   | Always — even cross-site (requires `Secure` flag)                       |

`Lax` is the recommended default. It prevents CSRF while still allowing cookies to be sent when users navigate to your site from links in emails or other sites.

---

### How CSRF Attacks Work

CSRF (Cross-Site Request Forgery) exploits the fact that browsers automatically send cookies:

```
1. Alice is logged into mybank.com
   Her browser has cookie: session=alice_session; HttpOnly

2. Alice visits evil.com (in another tab) which contains:
   <img src="https://mybank.com/api/transfer?to=attacker&amount=5000">

3. Alice's browser loads the "image" — sends a GET request to mybank.com
   AND automatically includes the session cookie!
   (Even though the request came from evil.com)

4. mybank.com sees: valid session, valid request → transfers $5000

5. Alice has been attacked without doing anything wrong.
```

**How SameSite=Lax stops this:**
- The request to mybank.com originated from evil.com (cross-site)
- The `<img>` tag causes a cross-site "non-navigation" request
- Browser does NOT send the session cookie for this type of cross-site request
- mybank.com gets the request without a cookie → 401 Unauthorized → attack blocked

---

### Session Fixation Attack

Without proper session regeneration, an attacker can force a victim to use a known session ID:

```
1. Attacker gets a session ID (e.g., by visiting the login page): session=known123
2. Attacker tricks victim into visiting: mysite.com/login?session_id=known123
3. Victim logs in — site REUSES session ID known123
4. Attacker now uses session=known123 → they are logged in as the victim
```

**Prevention: always generate a NEW session ID after login:**
```python
@app.post("/login")
async def login(response: Response, ...):
    # Invalidate any existing session first
    response.delete_cookie("session")

    # Validate credentials...

    # Create a BRAND NEW session — never reuse a pre-login session ID
    new_session = create_session({"user_id": user_id, ...})
    response.set_cookie("session", new_session, httponly=True, secure=True, samesite="lax")
```

---

### Sessions vs JWTs: When to Use Each

**Use sessions when:**
- You need immediate revocation (security-critical apps, financial services)
- All traffic goes to a single server or a shared session store (Redis)
- You are building a traditional web app where cookies work naturally

**Use JWTs when:**
- You are building a stateless API (mobile apps, third-party integrations)
- You are running multiple server instances without shared state
- You need to pass identity information to multiple services (microservices)
- You want to avoid per-request database lookups

**Use both when:**
- Web app: session cookie for the browser (HttpOnly, safe from XSS)
- Mobile/API: JWT in Authorization header

---

## Key Concepts

```python
# Set a secure session cookie
response.set_cookie(
    key="session",
    value=signed_token,
    httponly=True,    # JS cannot read it (XSS protection)
    secure=True,      # HTTPS only (change to False in development)
    samesite="lax",   # CSRF protection
    max_age=3600      # 1 hour
)

# Read session in a protected endpoint
session = request.cookies.get("session")
if not session:
    raise HTTPException(status_code=401)
data = verify_session(session)

# Delete cookie on logout
response.delete_cookie(key="session", httponly=True, samesite="lax")
```

```
HttpOnly:  blocks XSS from stealing cookies
Secure:    blocks cookie theft on HTTP connections
SameSite:  blocks CSRF attacks
max_age:   cookie auto-expires (browser deletes it)
```

---

## Try It

```bash
pip install fastapi uvicorn[standard] itsdangerous

# Start the server
python main.py
# OR
uvicorn main:app --port 8001 --reload
```

1. Open `http://localhost:8001/` and log in as alice / password123
2. Open browser DevTools → Application → Cookies
3. Find the `session` cookie — note it is marked `HttpOnly`
4. Open browser console, type `document.cookie` — the session cookie is NOT visible
5. Visit `/me` — you are still authenticated (browser sent the cookie automatically)
6. Visit `/admin` — works (alice is admin)
7. Log out, try `/me` — 401 Unauthorized
8. Log in as bob / hunter2, try `/admin` — 403 Forbidden (bob is a member, not admin)

---

## Summary

Cookie-based sessions are one of the oldest and most reliable authentication mechanisms. Three flags make them secure: `HttpOnly` prevents XSS cookie theft, `Secure` prevents HTTP interception, and `SameSite=Lax` prevents CSRF attacks. Always regenerate session IDs after login to prevent session fixation.

Sessions are stateful — the server knows about every active session. This allows immediate revocation (logout actually works, unlike JWTs) but requires a shared session store when running multiple server instances.
