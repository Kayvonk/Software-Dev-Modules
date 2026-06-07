# Authentication

## What You'll Learn
- Why you must never store plain-text passwords
- bcrypt: salting, hashing, and work factors
- JWT anatomy: header, payload, signature
- Creating and verifying JWTs with python-jose
- FastAPI's dependency injection for protected routes
- Access tokens vs refresh tokens

---

## Explanation

### Never Store Plain-Text Passwords

If your database is breached and you stored passwords as plain text, every user's password is exposed instantly. Even worse — most users reuse passwords, so an attacker can log into their email, bank, and other accounts.

```python
# CATASTROPHICALLY WRONG — never do this
user.password = "mypassword123"
db.save(user)

# RIGHT — store the hash, throw away the plain text
user.hashed_password = hash_password("mypassword123")
db.save(user)
# "mypassword123" never touches the database
```

---

### bcrypt: How It Works

bcrypt is a password hashing function designed specifically for passwords (unlike MD5 or SHA-256, which are designed to be fast — bad for passwords!).

**What makes bcrypt good:**

1. **Adaptive work factor** — bcrypt takes a cost parameter (default 12) that makes it deliberately slow. 2^12 = 4096 iterations. As computers get faster, you increase the cost factor to keep hashing slow.

2. **Automatic salting** — bcrypt generates a random salt for each password. Two users with the same password will have completely different hashes. This defeats rainbow table attacks.

3. **One-way** — there is no algorithm to reverse bcrypt. The only way to crack it is to try every possible password (brute force), which bcrypt makes very slow.

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hash a password
hashed = pwd_context.hash("mypassword123")
# "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW"

# Verify a password
is_valid = pwd_context.verify("mypassword123", hashed)  # True
is_valid = pwd_context.verify("wrongpassword", hashed)  # False
```

---

### JWT Anatomy

A JWT (JSON Web Token) looks like:

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhbGljZSIsImV4cCI6MTcwOTIxNjAwMH0.abc123signature
```

It's three Base64url-encoded parts separated by dots:

```
HEADER.PAYLOAD.SIGNATURE
```

**Header** (decoded):
```json
{"alg": "HS256", "typ": "JWT"}
```

**Payload** (decoded) — the "claims":
```json
{
  "sub": "alice",           // subject (usually user ID or username)
  "exp": 1709216000,        // expiry timestamp (Unix time)
  "iat": 1709212400         // issued at timestamp
}
```

**Signature:**
```
HMAC-SHA256(base64(header) + "." + base64(payload), SECRET_KEY)
```

The payload is Base64 encoded — **not encrypted**. Anyone can read it. But the signature proves it hasn't been tampered with. If an attacker changes the payload (e.g., sets a different username), the signature won't match and we reject the token.

---

### Creating and Verifying JWTs

```python
from jose import jwt, JWTError
from datetime import datetime, timedelta

SECRET_KEY = "your-very-long-secret-key"
ALGORITHM = "HS256"

# Create a token
def create_access_token(username: str) -> str:
    payload = {
        "sub": username,
        "exp": datetime.utcnow() + timedelta(minutes=30),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

# Verify a token
def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
```

---

### The Authentication Flow

```
1. Register:
   Client sends {username, password} →
   Server hashes password →
   Server stores user with hashed_password →
   Server returns user data (no password)

2. Login:
   Client sends {username, password} →
   Server looks up user →
   Server verifies password against hash →
   Server creates JWT with {sub: username, exp: 30min} →
   Server returns JWT

3. Authenticated Request:
   Client sends request with header: Authorization: Bearer <jwt> →
   Server extracts JWT from header →
   Server verifies JWT signature and expiry →
   Server looks up user from JWT's "sub" claim →
   Server runs the route handler with the user
```

---

### Token Expiry

Access tokens should expire quickly (15-60 minutes). This limits the damage if a token is stolen.

```python
# Short-lived access token (30 minutes)
access_token = create_access_token(
    data={"sub": username},
    expires_delta=timedelta(minutes=30)
)
```

---

### Refresh Tokens

When the access token expires, the user shouldn't have to log in again. **Refresh tokens** solve this:

- **Access token**: Short-lived (15-30 min), used for API calls
- **Refresh token**: Long-lived (7-30 days), used only to get a new access token

```
1. Login → returns access_token (30 min) + refresh_token (7 days)
2. Client stores both
3. Client uses access_token for every API call
4. When access_token expires (401 response):
   Client sends refresh_token to POST /refresh
   Server validates refresh_token
   Server returns new access_token
5. When refresh_token expires: user must log in again
```

Unlike access tokens (stateless), refresh tokens are typically stored in the database so they can be revoked.

---

### Revoking JWTs

JWTs are **stateless** — the server doesn't store them. This makes revocation hard:
- You can't "log out" by deleting the token server-side
- Stolen tokens remain valid until they expire

Solutions:
1. **Short expiry** — tokens expire quickly anyway
2. **Token blocklist** — store revoked token IDs in Redis. Check the blocklist on each request.
3. **Refresh token rotation** — invalidate the refresh token on use; detect if an old refresh token is used (possible theft)

---

## Key Concepts

| Concept | Definition |
|---------|-----------|
| bcrypt | Password hashing algorithm with configurable work factor |
| Salt | Random data added to the password before hashing — makes each hash unique |
| Work factor | How many iterations bcrypt runs — higher = slower = more secure |
| JWT | JSON Web Token — a signed, self-contained token |
| Claims | Key-value pairs in the JWT payload (sub, exp, iat) |
| Bearer token | Auth scheme where the token is sent in the Authorization header |
| Access token | Short-lived JWT for API access |
| Refresh token | Long-lived token to get new access tokens |
| OAuth2PasswordBearer | FastAPI utility for extracting Bearer tokens from requests |

---

## Try It

1. Run the server and open `/docs`
2. Register a user with `POST /register`
3. Login with `POST /token` (use the "Authorize" button in /docs)
4. Try `GET /me` without a token — observe 401
5. Try `GET /me` with your token — observe success
6. Go to `https://jwt.io` and paste your token — you can see the decoded payload

---

## Summary

Never store plain-text passwords — use bcrypt which salts and hashes with a configurable work factor. JWTs are signed tokens containing claims in the payload — the signature prevents tampering. Access tokens are short-lived; refresh tokens are long-lived. FastAPI's `Depends()` system lets you chain auth checks before route handlers run. Always return the same error message for wrong username vs wrong password to prevent username enumeration.
