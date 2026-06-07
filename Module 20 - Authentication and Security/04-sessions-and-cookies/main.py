# Sessions and Cookies with FastAPI
# ====================================
# Sessions are a server-side auth mechanism:
# - Server creates a session and stores data (user ID, username, etc.)
# - Server gives the client a signed token (session ID) in a cookie
# - Client sends the cookie automatically on every request
# - Server reads the cookie and verifies it to get the session data
#
# This is "stateful" auth — the server knows about every active session.
# Unlike JWTs, sessions can be immediately invalidated (just delete the session).
#
# Install: pip install fastapi uvicorn[standard] itsdangerous

from fastapi import FastAPI, Request, Response, Depends, HTTPException, Form
from fastapi.responses import HTMLResponse
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import json
import uvicorn

# ============================================================
# Secret Key and Serializer
# ============================================================
# itsdangerous signs the session data cryptographically.
# The signed cookie cannot be tampered with without knowing the secret.
# Unlike a JWT, the data itself IS readable (it's base64) — but
# any modification breaks the signature.
#
# IMPORTANT: Generate a strong secret key and store it in an env variable.
# Never hardcode it like this in production.

SECRET = "your-secret-key-change-this-in-production"
serializer = URLSafeTimedSerializer(SECRET)

app = FastAPI(title="Session Auth Demo")


# ============================================================
# Session Helpers
# ============================================================

def create_session(data: dict) -> str:
    """
    Sign and serialize session data into a string safe to store in a cookie.
    The serializer adds a HMAC signature so the client cannot forge sessions.
    """
    return serializer.dumps(data)


def read_session(token: str, max_age_seconds: int = 3600) -> dict:
    """
    Verify and deserialize a session cookie.
    - max_age: rejects sessions older than this many seconds (1 hour by default)
    - Raises HTTPException if the session is invalid or expired
    """
    try:
        return serializer.loads(token, max_age=max_age_seconds)
    except SignatureExpired:
        raise HTTPException(status_code=401, detail="Session expired — please log in again")
    except BadSignature:
        raise HTTPException(status_code=401, detail="Invalid session — possible tampering detected")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid session")


def get_session(request: Request) -> dict:
    """
    FastAPI dependency: extract and validate the session cookie.
    Use this as a dependency on protected endpoints.
    """
    token = request.cookies.get("session")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated — no session cookie")
    return read_session(token)


# ============================================================
# Fake user database (in-memory for the demo)
# ============================================================

USERS = {
    "alice": {
        "id": "user-001",
        "username": "alice",
        "password_hash": "$2b$12$...",  # would be a real bcrypt hash
        "plain_password": "password123",  # ONLY for this demo — never do this in real code
        "role": "admin"
    },
    "bob": {
        "id": "user-002",
        "username": "bob",
        "plain_password": "hunter2",  # again, just for demo
        "role": "member"
    }
}


# ============================================================
# Routes
# ============================================================

@app.get("/", response_class=HTMLResponse)
async def homepage():
    """Simple HTML page for testing — not the focus of this lesson."""
    return """
    <html><body style="font-family:sans-serif;max-width:500px;margin:40px auto">
    <h2>Session Demo</h2>
    <form method="post" action="/login">
      <label>Username: <input name="username" value="alice"></label><br><br>
      <label>Password: <input name="password" type="password" value="password123"></label><br><br>
      <button type="submit">Log in</button>
    </form>
    <br>
    <a href="/me">GET /me (protected)</a> |
    <a href="/logout">Logout</a>
    </body></html>
    """


@app.post("/login")
async def login(response: Response, username: str = Form(), password: str = Form()):
    """
    Log in a user and create a session.
    In production: use bcrypt to compare the password hash.
    """
    user = USERS.get(username)
    if not user or user['plain_password'] != password:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    # Build the session payload — only include what you need for authorization
    # Do NOT include the password hash or other sensitive data
    session_data = {
        "user_id": user['id'],
        "username": user['username'],
        "role": user['role']
    }

    # Sign the session data and store it in a cookie
    session_token = create_session(session_data)

    response.set_cookie(
        key="session",
        value=session_token,

        # httponly=True: JavaScript CANNOT read this cookie.
        # This is the most important flag — it prevents XSS attacks from stealing sessions.
        # If a malicious script runs on your page, it cannot access HttpOnly cookies.
        httponly=True,

        # secure=True: browser ONLY sends this cookie over HTTPS connections.
        # Without this, the cookie is sent over HTTP and can be intercepted on public WiFi.
        # Set to False in development (localhost is HTTP), True in production.
        secure=False,  # True in production

        # samesite="lax": browser only sends this cookie on same-origin requests,
        # OR when the user navigates to your site (e.g., clicking a link from another site).
        # This prevents CSRF attacks (cross-site request forgery).
        # "strict" is even more restrictive; "none" allows cross-site (requires secure=True).
        samesite="lax",

        # max_age: cookie expires after this many seconds (here: 1 hour).
        # After expiry, the browser deletes the cookie automatically.
        max_age=3600
    )

    return {"message": f"Logged in as {username}", "role": user['role']}


@app.get("/me")
async def get_me(session: dict = Depends(get_session)):
    """
    Protected endpoint — requires a valid session cookie.
    The `Depends(get_session)` dependency reads and validates the cookie automatically.
    """
    return {
        "user_id": session['user_id'],
        "username": session['username'],
        "role": session['role'],
        "message": "This is your session data"
    }


@app.get("/admin")
async def admin_page(session: dict = Depends(get_session)):
    """
    Protected endpoint that also requires a specific role (authorization).
    Authentication (valid session) AND authorization (admin role) are both required.
    """
    if session.get('role') != 'admin':
        raise HTTPException(
            status_code=403,
            detail="Forbidden — admin role required"
        )
    return {"message": "Welcome to the admin panel", "user": session['username']}


@app.post("/logout")
async def logout(response: Response):
    """
    Log out by deleting the session cookie.
    In a database-backed session system, you would also delete the session record.
    With signed cookies (like itsdangerous), just deleting the cookie is sufficient
    — there's no server-side record to clean up.
    """
    # delete_cookie removes the cookie by setting max_age=0
    response.delete_cookie(key="session", httponly=True, samesite="lax")
    return {"message": "Logged out successfully"}


@app.get("/logout")
async def logout_get(response: Response):
    """GET version of logout so the demo HTML link works."""
    response.delete_cookie(key="session", httponly=True, samesite="lax")
    return {"message": "Logged out"}


# ============================================================
# CSRF Attack Demo (explanation)
# ============================================================
# CSRF (Cross-Site Request Forgery):
# 1. User is logged into yourbank.com — they have a session cookie
# 2. User visits evil.com which contains:
#    <img src="https://yourbank.com/transfer?to=attacker&amount=1000">
# 3. The browser loads the image, which sends the request to yourbank.com
# 4. The browser automatically includes the session cookie!
# 5. The bank processes the transfer as if the user requested it
#
# SameSite=Lax prevention:
# - The /transfer request originated from evil.com (cross-site)
# - Browser does NOT send the session cookie for cross-site image/form requests
# - The bank gets the request without a session cookie → 401 Unauthorized
# - Attack blocked!
#
# SameSite=Strict is even stronger: the cookie is NEVER sent from cross-site requests,
# even when the user clicks a link. This can hurt UX (links from emails won't be authed).
# SameSite=Lax is the recommended balance.


if __name__ == '__main__':
    print("Server running at http://localhost:8001")
    print("Open http://localhost:8001/ in your browser to test")
    uvicorn.run("main:app", host="127.0.0.1", port=8001, reload=True)


# Exercise:
# 1. Run the server, log in at http://localhost:8001/
#    Use browser DevTools (Application → Cookies) to see the session cookie.
#    Note: it's marked HttpOnly — JavaScript cannot read it.
# 2. Try visiting /me in a new tab — the session persists (browser sends the cookie).
# 3. Try visiting /admin as bob (role=member) — should get 403 Forbidden.
# 4. Implement a session store: instead of putting all data in the cookie, store
#    only a session_id in the cookie and keep session data in a dict on the server.
#    This is proper server-side sessions — you can invalidate them instantly.
# 5. Add CSRF protection: generate a CSRF token per session, embed it in HTML forms
#    as a hidden field, and verify it on POST requests.
