# OAuth2 and OpenID Connect

## What You'll Learn
- What OAuth2 solves and why it exists
- The Authorization Code flow step by step
- PKCE for single-page apps and mobile apps
- OpenID Connect (OIDC) and ID tokens
- Client Credentials for machine-to-machine auth
- How to register an OAuth2 app on GitHub

---

## Explanation

### The Problem OAuth2 Solves

Before OAuth2, the only way to let a third-party app access your data on another service was to give it your password. This was terrible:
- The third party could use your credentials for anything
- You could not revoke access without changing your password
- If the third party was breached, your credentials leaked

OAuth2 solves this by allowing a user to **grant limited access** to their resources on one service to another service, **without sharing their password**.

Key insight: OAuth2 is about **authorization** (access delegation), not authentication. OpenID Connect (built on top of OAuth2) adds authentication.

---

### Authorization Code Flow

The most secure flow — used when the application has a backend server that can securely store a `client_secret`.

```
┌─────────────┐         ┌──────────────────┐         ┌───────────────┐
│  Your App   │         │  Authorization   │         │   Resource    │
│  (client)   │         │  Server (GitHub) │         │  Server (API) │
└──────┬──────┘         └────────┬─────────┘         └───────┬───────┘
       │                         │                           │
       │  1. User clicks         │                           │
       │  "Sign in with GitHub"  │                           │
       │                         │                           │
       │──── REDIRECT ──────────>│                           │
       │  GET /authorize         │                           │
       │  ?client_id=abc         │                           │
       │  &redirect_uri=...      │                           │
       │  &scope=read:user email │                           │
       │  &state=random_nonce    │  ← prevents CSRF          │
       │  &response_type=code    │                           │
       │                         │                           │
       │        2. User logs in  │                           │
       │        and approves     │                           │
       │                         │                           │
       │<─── REDIRECT ───────────│                           │
       │  GET /callback          │                           │
       │  ?code=xyz789           │  ← one-time, short-lived  │
       │  &state=random_nonce    │  ← verify matches step 1  │
       │                         │                           │
       │  3. Exchange code for   │                           │
       │  token (SERVER-SIDE)    │                           │
       │──── POST /token ───────>│                           │
       │  {client_id,            │                           │
       │   client_secret,        │  ← secret stays on server │
       │   code,                 │                           │
       │   redirect_uri}         │                           │
       │                         │                           │
       │<─── access_token ───────│                           │
       │     (+ refresh_token)   │                           │
       │                         │                           │
       │  4. Call API with token │                           │
       │──────────────────────────────── GET /user ─────────>│
       │                Authorization: Bearer <access_token>  │
       │<──────────────────────── user data ─────────────────│
       │                                                      │
```

**Key security properties:**
- `code` is single-use and short-lived (60 seconds) — even if intercepted, minimal risk
- `client_secret` is exchanged server-side — never exposed to the browser
- `state` parameter prevents CSRF attacks on the redirect callback
- Access token scope limits what the app can do (e.g., `read:user` but not `delete_repo`)

---

### The `state` Parameter (CSRF Prevention)

When your app redirects to GitHub, it includes a random `state` value:

```
redirect_uri=https://yourapp.com/callback&state=abc123xyz
```

When GitHub redirects back with the code, it includes the same `state`:

```
https://yourapp.com/callback?code=...&state=abc123xyz
```

Your server verifies `state` matches what it sent. This prevents an attacker from crafting a redirect URL that would link YOUR account to THEIR authorization code.

```python
import secrets

# Before redirecting to GitHub
state = secrets.token_urlsafe(16)
session["oauth_state"] = state  # store in session

# After GitHub redirects back
received_state = request.query_params.get("state")
if received_state != session.get("oauth_state"):
    raise HTTPException(400, "Invalid state — possible CSRF attack")
```

---

### PKCE (Proof Key for Code Exchange)

SPAs (single-page apps) and mobile apps cannot securely store a `client_secret` — the code is in the browser or on a device the user controls. If there's no secret, how do you prevent someone from stealing the `code` and exchanging it themselves?

PKCE (pronounced "pixy") solves this:

```
1. App generates a random "code_verifier":
   code_verifier = "dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"

2. App hashes it to get "code_challenge":
   code_challenge = BASE64URL(SHA256(code_verifier))

3. App sends code_challenge in the authorization request:
   GET /authorize?...&code_challenge=abc123&code_challenge_method=S256

4. Auth server stores the code_challenge

5. App exchanges the code:
   POST /token
   {code, redirect_uri, code_verifier}   ← sends the ORIGINAL verifier

6. Auth server hashes code_verifier and compares to stored code_challenge
   If they match → issue token
   If an attacker stole the code but not the verifier → rejected!
```

Because the code_verifier is generated fresh for each login, even if an attacker intercepts the code, they cannot exchange it without the verifier. PKCE is now required for all public clients (SPAs, mobile) and recommended for server-side apps too.

---

### OpenID Connect (OIDC)

OAuth2 gives you an access token to call an API. It does not tell you who the user is — that was not its purpose.

OpenID Connect adds an **ID token** to the OAuth2 flow. The ID token is a JWT containing the user's identity:

```json
{
  "sub": "github_user_id_12345",
  "name": "Alice Smith",
  "email": "alice@example.com",
  "email_verified": true,
  "picture": "https://github.com/alice.jpg",
  "iss": "https://github.com",
  "aud": "your_client_id",
  "exp": 1700000000,
  "iat": 1699996400
}
```

This is the token you use to authenticate the user — "GitHub says this person is alice@example.com."

OIDC adds:
- `/userinfo` endpoint — call it with the access token to get user info
- `openid` scope — required to get an ID token
- Standard scopes: `profile`, `email`, `address`, `phone`
- Discovery document at `/.well-known/openid-configuration` — machine-readable list of endpoints

"Sign in with Google/GitHub/Apple" = OAuth2 + OIDC.

---

### Client Credentials Flow

When there is no user involved — a server talks to another server:

```
Your Backend                API Service
     │                           │
     │── POST /token ───────────>│
     │   {client_id,             │
     │    client_secret,         │
     │    grant_type=client_credentials}
     │                           │
     │<── access_token ──────────│
     │                           │
     │── API call ───────────────>│
     │   Authorization: Bearer token │
```

Use case: your background job service needs to call your payments API. No user is involved — it is machine-to-machine. The `client_id` and `client_secret` are service credentials, not user credentials.

---

### Registering an OAuth2 App on GitHub

**Step 1:** Go to GitHub → Settings → Developer settings → OAuth Apps → New OAuth App

**Step 2:** Fill in the form:
```
Application name:      My Chat App
Homepage URL:          http://localhost:8000
Authorization callback URL: http://localhost:8000/auth/github/callback
```

**Step 3:** GitHub gives you:
```
Client ID:     Ov23liXXXXXXXXXX
Client Secret: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Store `client_secret` in an environment variable — NEVER commit it to git.

**Step 4:** Implement the flow in Python (using `httpx` and `python-dotenv`):

```python
import os
import secrets
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse

app = FastAPI()
CLIENT_ID = os.environ["GITHUB_CLIENT_ID"]
CLIENT_SECRET = os.environ["GITHUB_CLIENT_SECRET"]
REDIRECT_URI = "http://localhost:8000/auth/github/callback"

@app.get("/auth/github")
async def github_login(request: Request):
    state = secrets.token_urlsafe(16)
    request.session["oauth_state"] = state
    return RedirectResponse(
        f"https://github.com/login/oauth/authorize"
        f"?client_id={CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&scope=read:user user:email"
        f"&state={state}"
    )

@app.get("/auth/github/callback")
async def github_callback(request: Request, code: str, state: str):
    # Verify state to prevent CSRF
    if state != request.session.get("oauth_state"):
        raise HTTPException(400, "Invalid state")

    # Exchange code for access token (server-side — client_secret stays hidden)
    async with httpx.AsyncClient() as client:
        token_response = await client.post(
            "https://github.com/login/oauth/access_token",
            headers={"Accept": "application/json"},
            data={"client_id": CLIENT_ID, "client_secret": CLIENT_SECRET,
                  "code": code, "redirect_uri": REDIRECT_URI}
        )
        access_token = token_response.json()["access_token"]

        # Use access token to get user info
        user_response = await client.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {access_token}",
                     "Accept": "application/json"}
        )
        github_user = user_response.json()

    # Create your app's session for this user
    request.session["user"] = {
        "github_id": github_user["id"],
        "username": github_user["login"],
        "email": github_user.get("email")
    }
    return RedirectResponse("/")
```

---

## Key Concepts

```
OAuth2 flows:
  Authorization Code  → server-side apps (has client_secret)
  Authorization Code + PKCE → SPAs, mobile (no client_secret)
  Client Credentials  → machine-to-machine (no user)
  Implicit            → deprecated, do not use

OAuth2 parameters:
  client_id       → public identifier for your app
  client_secret   → private key (server-side only, never expose)
  redirect_uri    → where to send the user after approval
  scope           → what permissions you are requesting
  state           → random nonce for CSRF prevention
  code            → one-time authorization code (short-lived)
  access_token    → token to call the API
  refresh_token   → to get new access tokens

OIDC additions:
  scope: openid   → required to get an ID token
  id_token        → JWT with user identity (sub, email, name, etc.)
  /userinfo       → endpoint to get more user info
```

---

## Try It

```bash
# Register a GitHub OAuth app at:
# https://github.com/settings/applications/new

# Install dependencies
pip install fastapi uvicorn httpx python-dotenv itsdangerous

# Set environment variables
export GITHUB_CLIENT_ID=your_client_id
export GITHUB_CLIENT_SECRET=your_client_secret

# Implement and test the GitHub login flow from the example above
```

---

## Summary

OAuth2 solves the credential-sharing problem. Instead of giving your password to a third-party app, you approve specific permissions and the authorization server issues a scoped access token. The Authorization Code flow with PKCE is the current gold standard.

OpenID Connect builds on OAuth2 to add authentication — the ID token tells your application who the user is. "Sign in with Google/GitHub" is always OAuth2 + OIDC. Client Credentials handles machine-to-machine scenarios where there is no user involved.

The most common mistake is using OAuth2 for authentication when you need OIDC — always request the `openid` scope and verify the ID token rather than treating the presence of an access token as proof of identity.
