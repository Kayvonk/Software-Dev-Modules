"""
Module 18.06 — Authentication Utilities
Password hashing with passlib[bcrypt] and JWT creation/verification with python-jose.
"""

from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
import os

# ─── Configuration ────────────────────────────────────────────────────────────
# In production, SECRET_KEY must be a long random string stored in an environment variable.
# Never hardcode secrets in your code!
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production-must-be-long")
ALGORITHM = "HS256"                     # HMAC with SHA-256 — secure and widely supported
ACCESS_TOKEN_EXPIRE_MINUTES = 30        # Tokens expire after 30 minutes


# ─── Password Hashing ─────────────────────────────────────────────────────────
# CryptContext manages one or more hashing schemes.
# "bcrypt" is the recommended scheme — it's adaptive (cost can increase over time).
# deprecated="auto" means if we add a new scheme later, old hashes are flagged for upgrade.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain_password: str) -> str:
    """
    Hash a plain-text password using bcrypt.

    bcrypt automatically:
    - Generates a random salt (different every time, even for the same password)
    - Applies the hash function 2^work_factor times (default work factor: 12)
    - Embeds the salt in the hash string

    The returned string looks like:
    $2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW

    Breaking it down:
    $2b$    = bcrypt version
    $12$    = work factor (2^12 = 4096 iterations)
    EixZaYVK1fsbw1ZfbX3OXe  = the salt (22 chars)
    PaWxn96p36WQoeG6Lruj3vjPGga31lW = the hash (31 chars)

    Why a salt? Without a salt, two users with the same password would have the same hash.
    An attacker could precompute all possible hashes (rainbow table attack).
    The salt makes every hash unique.
    """
    return pwd_context.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain-text password against a stored bcrypt hash.

    This uses a TIMING-SAFE comparison internally.
    Regular string comparison (==) is NOT safe for passwords — it can be vulnerable
    to timing attacks where an attacker measures how long the comparison takes.
    passlib handles this correctly.

    Returns True if the password matches, False otherwise.
    Never raises exceptions for wrong passwords.
    """
    return pwd_context.verify(plain_password, hashed_password)


def needs_rehash(hashed_password: str) -> bool:
    """
    Check if a password hash needs to be upgraded.

    As computers get faster, we increase the bcrypt work factor.
    When a user logs in successfully, call this to check if their stored hash
    uses an old (weaker) work factor. If so, rehash and update the database.
    """
    return pwd_context.needs_update(hashed_password)


# ─── JWT Tokens ───────────────────────────────────────────────────────────────

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a signed JWT access token.

    JWT anatomy: header.payload.signature
    - Header: algorithm and token type  {"alg": "HS256", "typ": "JWT"}
    - Payload: the claims (data)        {"sub": "user123", "exp": 1234567890}
    - Signature: proves the token wasn't tampered with

    The payload is Base64-encoded but NOT encrypted — anyone can read it.
    The signature is created with our SECRET_KEY — only we can create valid tokens.
    If anyone modifies the payload, the signature won't match and we reject the token.

    Args:
        data: A dict of claims to include. Usually {"sub": username_or_user_id}
        expires_delta: How long until the token expires. Defaults to 30 minutes.

    Returns:
        A signed JWT string like: eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJhbGljZSJ9.abc123
    """
    to_encode = data.copy()

    # Set expiry time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    # "exp" is a standard JWT claim — python-jose checks this automatically
    to_encode["exp"] = expire

    # Sign the token with our secret key
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> dict:
    """
    Verify and decode a JWT token.

    Raises JWTError if:
    - The signature is invalid (token was tampered with)
    - The token has expired (exp claim is in the past)
    - The token is malformed

    Returns the decoded payload (the claims dict) if valid.
    """
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return payload


def decode_token_without_verification(token: str) -> dict:
    """
    Decode a JWT without verifying the signature.
    ONLY use this for debugging/inspection. Never use for authentication!

    Useful for inspecting a token's contents without the secret key.
    """
    return jwt.decode(token, options={"verify_signature": False})
