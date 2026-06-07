# JWT Tokens — JSON Web Tokens
# ==============================
# JWT = JSON Web Token
# Format: base64url(header).base64url(payload).HMAC_signature
#
# The SIGNATURE prevents tampering — if anyone modifies the payload,
# the signature no longer matches and the token is rejected.
# BUT: the payload is NOT encrypted — anyone can decode and read it.
#
# Install: pip install python-jose[cryptography]

from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone
import json
import base64
import secrets

# ============================================================
# The Secret Key
# ============================================================
# This key is used to sign tokens. Anyone who has it can create
# valid-looking tokens for any user. NEVER hardcode it — use an
# environment variable in production.

SECRET_KEY = "your-secret-key-must-be-at-least-32-characters-long"
ALGORITHM = "HS256"  # HMAC-SHA256


# ============================================================
# Creating Tokens
# ============================================================

def create_access_token(data: dict, expires_delta: timedelta = timedelta(minutes=30)) -> str:
    """
    Create a short-lived access token.
    Access tokens are used for API requests — they expire quickly
    so a stolen token is only useful for a short time.
    """
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + expires_delta  # expiry time
    payload["iat"] = datetime.now(timezone.utc)                  # issued at
    payload["type"] = "access"
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(user_id: str, expires_delta: timedelta = timedelta(days=30)) -> str:
    """
    Create a long-lived refresh token.
    Refresh tokens are used ONLY to get a new access token.
    They are stored securely (database or HttpOnly cookie) and
    have a longer lifetime. If a refresh token is stolen, the attacker
    can keep getting new access tokens — so they must be stored carefully.
    """
    payload = {
        "sub": user_id,
        "exp": datetime.now(timezone.utc) + expires_delta,
        "iat": datetime.now(timezone.utc),
        "type": "refresh",
        # A unique ID for this token — allows you to invalidate a specific token
        # by storing revoked jti values in a database or Redis set
        "jti": secrets.token_urlsafe(16)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# ============================================================
# Verifying Tokens
# ============================================================

def verify_token(token: str, expected_type: str = "access") -> dict:
    """
    Verify a JWT and return its payload.
    The library automatically checks:
    - Signature validity (rejects tampered tokens)
    - Expiry (rejects expired tokens)
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        # Additional check: make sure it's the right type of token
        # (prevents a refresh token from being used as an access token)
        if payload.get("type") != expected_type:
            raise ValueError(f"Wrong token type: expected {expected_type}")

        return payload

    except JWTError as e:
        raise ValueError(f"Invalid token: {e}")


# ============================================================
# Demo
# ============================================================

print("=" * 60)
print("CREATING TOKENS")
print("=" * 60)

# Create tokens for user "alice"
access_token = create_access_token({
    "sub": "user-uuid-abc123",   # sub = "subject" — who this token is for
    "username": "alice",
    "email": "alice@example.com",
    "roles": ["member"]          # RBAC roles — used for authorization
})

refresh_token = create_refresh_token("user-uuid-abc123")

print(f"Access token:\n  {access_token}\n")
print(f"Refresh token:\n  {refresh_token}\n")


# ============================================================
# Inspecting the Token Structure
# ============================================================
# JWTs are NOT encrypted — anyone can decode the header and payload.
# The signature just prevents MODIFICATION — it proves the token was
# issued by someone with the secret key and hasn't been changed.
# NEVER put passwords, credit card numbers, or secrets in a JWT payload.

print("=" * 60)
print("DECODING THE TOKEN (without verification — for inspection only)")
print("=" * 60)
print("Never do this in your auth logic — always use verify_token() instead")
print()

def decode_without_verify(token: str):
    """
    Base64-decode the header and payload sections of a JWT.
    The + "==" pads the base64 string to a valid length.
    """
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Not a valid JWT format")

    # base64url uses - and _ instead of + and / — convert back
    def b64_decode(s: str) -> dict:
        s = s.replace('-', '+').replace('_', '/')
        # Pad to multiple of 4
        s += '=' * (4 - len(s) % 4)
        return json.loads(base64.b64decode(s))

    return {
        "header": b64_decode(parts[0]),
        "payload": b64_decode(parts[1]),
        "signature": f"[{len(parts[2])} chars — binary HMAC-SHA256, not readable]"
    }

decoded = decode_without_verify(access_token)
print(f"Header:    {json.dumps(decoded['header'], indent=2)}")
print(f"Payload:   {json.dumps(decoded['payload'], indent=2)}")
print(f"Signature: {decoded['signature']}")
print()
print("The payload is base64 encoded — NOT encrypted.")
print("Anyone who intercepts this token can read the payload.")
print("That's why you must use HTTPS (TLS) so tokens can't be intercepted.")


# ============================================================
# Verification
# ============================================================

print()
print("=" * 60)
print("TOKEN VERIFICATION")
print("=" * 60)

# Correct token
try:
    payload = verify_token(access_token)
    print(f"Valid token for user: {payload.get('username')} ({payload.get('sub')})")
except ValueError as e:
    print(f"Invalid: {e}")

# Expired token (by constructing one that is already expired)
expired_token = jwt.encode({
    "sub": "user-abc",
    "username": "alice",
    "type": "access",
    "exp": datetime.now(timezone.utc) - timedelta(minutes=1),  # expired 1 minute ago
    "iat": datetime.now(timezone.utc) - timedelta(minutes=31),
}, SECRET_KEY, algorithm=ALGORITHM)

try:
    verify_token(expired_token)
except ValueError as e:
    print(f"Expired token rejected: {e}")

# Tampered token — change the username in the payload
parts = access_token.split(".")
# Decode the payload, modify it, re-encode
payload_json = base64.b64decode(parts[1] + "==").decode()
tampered_payload = payload_json.replace('"alice"', '"admin"')
tampered_b64 = base64.b64encode(tampered_payload.encode()).decode().rstrip('=')
tampered_token = f"{parts[0]}.{tampered_b64}.{parts[2]}"  # old signature, new payload

try:
    verify_token(tampered_token)
except ValueError as e:
    print(f"Tampered token rejected: {e}")


# ============================================================
# Access Token + Refresh Token Pattern
# ============================================================
print()
print("=" * 60)
print("ACCESS TOKEN + REFRESH TOKEN PATTERN")
print("=" * 60)
print("""
Flow:
  1. User logs in with username + password
  2. Server issues:
       - access_token  (short-lived: 15-30 minutes)
       - refresh_token (long-lived: 7-30 days, stored in HttpOnly cookie)

  3. Client uses access_token for every API request
     (Authorization: Bearer <access_token>)

  4. When access_token expires (401 response):
       - Client sends refresh_token to POST /auth/refresh
       - Server verifies refresh_token, issues new access_token
       - Client retries the original request with new token

  5. When user logs out:
       - refresh_token is invalidated (deleted from DB or added to revocation list)
       - access_token expires naturally (can't be revoked — this is the trade-off)

Why two tokens?
  - Short access_token = less risk if intercepted (expires in 30 min)
  - Long refresh_token = user doesn't have to log in daily
  - Refresh token can be revoked; access token cannot (stateless trade-off)
""")


# ============================================================
# The Token Revocation Problem
# ============================================================
print("=" * 60)
print("TOKEN REVOCATION PROBLEM")
print("=" * 60)
print("""
JWTs are stateless — the server doesn't store them.
This means you CANNOT invalidate an individual access token before it expires.

Scenario:
  - Alice's access token expires in 25 minutes
  - Alice's account is banned
  - Alice can still make API calls for 25 more minutes!

Solutions:
  1. Short expiry (15-30 min) — limits the window
  2. Token revocation list — store revoked JTI values in Redis
     Every request checks: "is this token's jti in the revocation list?"
     (This adds a DB/cache lookup, partly negating the stateless benefit)
  3. Use sessions instead — you can invalidate sessions instantly
  4. Hybrid: short JWTs + session check only on sensitive operations

There is no perfect answer. Choose based on your security requirements.
""")


# Exercise:
# 1. Create a token that expires in 5 seconds, verify it immediately (should work),
#    wait 6 seconds, verify again (should fail with expiry error).
# 2. Add a "roles" claim to the token and write a function:
#    require_role(token: str, role: str) -> bool
#    that verifies the token and checks if the role is in the payload.
# 3. Implement a token revocation list using a Python set:
#    REVOKED_JTIS = set()
#    Add jti to the set on logout. Check the set in verify_token().
# 4. Research RS256 (asymmetric signing): instead of one secret key, use a private key
#    to sign and a public key to verify. The public key can be shared openly.
#    This lets other services verify tokens without having the signing key.
