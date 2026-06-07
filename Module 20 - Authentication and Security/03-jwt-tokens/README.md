# JWT Tokens

## What You'll Learn
- What a JWT is and how its three-part structure works
- How the signature prevents tampering
- The difference between access tokens and refresh tokens
- When JWTs should go in cookies vs Authorization headers
- The token revocation trade-off in stateless authentication

---

## Explanation

### JWT Anatomy

A JWT has exactly three parts separated by dots:

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9
.eyJzdWIiOiJ1c2VyLTEyMyIsInVzZXJuYW1lIjoiYWxpY2UiLCJleHAiOjE3MDAwMDAwMDB9
.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c

Header          Payload          Signature
(base64url)    (base64url)      (HMAC-SHA256)
```

**Header** (decoded):
```json
{"alg": "HS256", "typ": "JWT"}
```
Tells the verifier which algorithm to use.

**Payload** (decoded):
```json
{
  "sub": "user-uuid-abc123",
  "username": "alice",
  "roles": ["member"],
  "exp": 1700000000,
  "iat": 1699998200,
  "type": "access"
}
```
The claims — who the token is for, what permissions they have, when it expires.

**Signature**:
```
HMAC-SHA256(base64url(header) + "." + base64url(payload), secret_key)
```
Proves the token was issued by someone with the secret key and has not been modified since.

### What Signing Guarantees (and What It Does Not)

The signature proves **integrity** and **authenticity**:
- If anyone changes even one character in the header or payload, the signature no longer matches → token rejected
- Only someone with the secret key can create a valid signature

The signature does NOT provide **confidentiality**:
- The header and payload are base64-encoded, not encrypted
- Anyone who sees the token can decode and read the payload
- Never put passwords, private keys, or sensitive secrets in a JWT payload

### Access Tokens vs Refresh Tokens

```
Access Token                          Refresh Token
────────────────────────────────────  ────────────────────────────────────
Lifetime: 15–30 minutes               Lifetime: 7–30 days
Used for: every API request           Used for: getting a new access token
Stored:   memory or sessionStorage    Stored:   HttpOnly cookie or database
Revocable: no (stateless)             Revocable: yes (store in DB, delete on logout)
If stolen: valid until expiry         If stolen: attacker can get tokens until revoked
```

The two-token pattern balances security and usability:
- Access tokens expire quickly → low damage if intercepted
- Refresh tokens last longer → users stay logged in without re-entering passwords
- Refresh tokens can be revoked → logout actually works

### Cookies vs Authorization Header

**Authorization header** (common for APIs):
```
GET /api/me HTTP/1.1
Authorization: Bearer eyJhbGc...
```
- JavaScript reads the token from localStorage/sessionStorage and adds the header
- Vulnerable to XSS (cross-site scripting) — malicious JS can steal the token
- Not automatically sent by browsers on cross-origin requests (CORS applies)

**HttpOnly cookie** (more secure for web apps):
```
Set-Cookie: refresh_token=eyJhbGc...; HttpOnly; Secure; SameSite=Strict
```
- JavaScript CANNOT read HttpOnly cookies → XSS cannot steal the token
- Browser automatically sends it on same-origin requests
- Vulnerable to CSRF unless SameSite=Strict/Lax is set

**Best practice:**
- Refresh token → HttpOnly Secure cookie (no JS access)
- Access token → memory (a JavaScript variable, not localStorage)
- Never store access tokens in localStorage or sessionStorage if XSS is possible

---

## Key Concepts

```python
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone

SECRET_KEY = "your-32+-char-secret-key"
ALGORITHM = "HS256"

# Create
payload = {
    "sub": "user-123",
    "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
}
token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

# Verify
try:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    user_id = payload["sub"]
except JWTError:
    # Token is invalid, expired, or tampered
    raise HTTPException(status_code=401)
```

```
Standard JWT claims:
  sub  = subject (who the token is for — usually user ID)
  exp  = expiry timestamp (unix timestamp)
  iat  = issued at timestamp
  jti  = JWT ID (unique ID for this specific token)
  iss  = issuer (who created it)
  aud  = audience (who it is meant for)
```

---

## Try It

```bash
pip install python-jose[cryptography]
python main.py
```

Observe in the output:
- Two different bcrypt hashes for the same password (different salts)
- The three-part structure of the JWT
- The decoded payload (readable without the secret key)
- Rejection of the expired and tampered tokens

Decode any JWT online at jwt.io — paste a token and see the header and payload decoded. Notice: no secret key needed to decode; you only need it to verify the signature.

---

## Summary

JWTs encode claims (user ID, roles, expiry) in a signed, self-contained token. The server can verify the token without a database lookup — which is why they scale well horizontally. The trade-off is that individual tokens cannot be revoked; mitigate this with short expiry times and a refresh token revocation database.

The access-token + refresh-token pattern is the standard for modern APIs. Access tokens go in Authorization headers for API calls; refresh tokens go in HttpOnly cookies for security. Never store sensitive data in the payload — it is readable by anyone who sees the token.
