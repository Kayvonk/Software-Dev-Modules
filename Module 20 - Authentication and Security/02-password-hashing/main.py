# Password Hashing — Why We Never Store Plain Text Passwords
# ===========================================================
# If an attacker gets a copy of your database (it happens), the damage
# they can do depends entirely on how you stored passwords.
#
# Install: pip install passlib[bcrypt] bcrypt

import hashlib
import time
import secrets

# ============================================================
# WRONG: Plain Text Storage
# ============================================================

# If an attacker gets your database:
# - Every account is instantly compromised
# - Users reuse passwords across sites → their bank/email/Amazon are all at risk
# - You cannot tell users "change your password" — they must assume the worst EVERYWHERE

print("=" * 60)
print("PLAIN TEXT (NEVER DO THIS)")
print("=" * 60)

plain_password = "MyP@ssword123"
stored_plain = plain_password  # just stored as-is in the DB
print(f"Stored in DB: {stored_plain}")
print("If DB leaked: instant access to every account")
print()


# ============================================================
# WRONG: Fast Hashes (MD5, SHA-1, SHA-256)
# ============================================================
# MD5 and SHA-1 are broken cryptographically and should never be used for passwords.
# SHA-256 is cryptographically sound BUT it is designed to be FAST —
# modern GPUs can compute 10+ billion SHA-256 hashes per second.
# An attacker with a GPU can try billions of passwords per second
# using precomputed "rainbow tables" or brute force.

print("=" * 60)
print("FAST HASH — SHA-256 (NOT suitable for passwords)")
print("=" * 60)

sha256_hash = hashlib.sha256(plain_password.encode('utf-8')).hexdigest()
print(f"SHA-256 hash: {sha256_hash}")
print("Problem: GPU can check billions/second → cracked in minutes for common passwords")
print()

# Even with a "salt" (random data added to prevent rainbow tables),
# fast hashes are not safe for passwords — they're just too fast.
salt = secrets.token_hex(16)
salted_sha = hashlib.sha256((salt + plain_password).encode()).hexdigest()
print(f"Salt:           {salt}")
print(f"Salted SHA-256: {salted_sha}")
print("Better (rainbow tables won't work), but still too fast for a password hash")
print()


# ============================================================
# RIGHT: bcrypt (deliberately slow)
# ============================================================
# bcrypt was designed in 1999 specifically for hashing passwords.
# Key properties:
# 1. Deliberately slow — each hash takes significant CPU time
# 2. Has a "cost factor" (work factor) — you tune how slow it is
# 3. Automatically generates and embeds a random salt
# 4. One-way — even the developer cannot recover the original password
# 5. Same password hashed twice produces DIFFERENT output (different salt each time)

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

print("=" * 60)
print("BCRYPT (The Correct Approach)")
print("=" * 60)

# Hash a password — salt is generated automatically and embedded in the hash
hashed = pwd_context.hash(plain_password)
print(f"bcrypt hash: {hashed}")
print()

# Hash the same password again — different result because of different salt
hashed2 = pwd_context.hash(plain_password)
print(f"Hash again:  {hashed2}")
print(f"Same?        {hashed == hashed2}")  # False! Different salts
print()

# Verify a password — timing-safe comparison built in
# Timing-safe means the function takes the same amount of time whether
# the password matches or not. This prevents "timing attacks" where an
# attacker can deduce information from how long the comparison takes.
is_valid = pwd_context.verify(plain_password, hashed)
is_wrong = pwd_context.verify("wrongpassword", hashed)
print(f"Correct password verified: {is_valid}")
print(f"Wrong password verified:   {is_wrong}")
print()


# ============================================================
# The bcrypt Hash Format — What's Inside
# ============================================================
# $2b$12$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy
# |  | |  |
# |  | |  +-- 22 chars: the random salt
# |  | +------ 7 chars: starts the actual hash (53 chars total)
# |  +-------- work factor (cost) — 12 means 2^12 = 4096 iterations
# +----------- algorithm identifier ($2b$ = bcrypt)

import bcrypt

print("=" * 60)
print("COST FACTOR DEMO — Higher Cost = Slower = Harder to Crack")
print("=" * 60)
print("(target: ~100ms — slow enough to be expensive, fast enough to be usable)")
print()

for cost in [10, 12, 14]:
    start = time.perf_counter()
    bcrypt.hashpw(plain_password.encode('utf-8'), bcrypt.gensalt(rounds=cost))
    elapsed = time.perf_counter() - start
    print(f"Cost {cost:2d}: {elapsed*1000:.1f}ms per hash")

print()
print("An attacker checking 1 billion passwords at cost=12 would take:")
# At cost 12, say hashing takes 100ms on our server
# An attacker's GPU is faster, say 2ms per hash
# 1,000,000,000 passwords * 0.002s = 2,000,000 seconds = 23 days
# With a dictionary of 100 million common passwords: 100,000,000 * 0.002 = 55 hours
# vs SHA-256: 100,000,000 / 1,000,000,000 = 0.1 seconds
print("  ~days to weeks (vs milliseconds with SHA-256)")


# ============================================================
# How to Store Passwords in a Database
# ============================================================

print()
print("=" * 60)
print("DATABASE STORAGE PATTERN")
print("=" * 60)

def register_user(username: str, password: str) -> dict:
    """Create a new user — hash the password before storing."""
    # NEVER store the raw password — only ever store the hash
    hashed_password = pwd_context.hash(password)
    # In a real app, you'd INSERT this into a database
    return {
        "username": username,
        "password_hash": hashed_password,  # the ONLY password data stored
        # raw password is NOT stored anywhere
    }

def login(stored_hash: str, attempted_password: str) -> bool:
    """Verify a login attempt — compare attempted password to stored hash."""
    # verify() internally:
    # 1. Extracts the salt from stored_hash
    # 2. Hashes attempted_password with that same salt
    # 3. Compares the result to stored_hash (timing-safe)
    return pwd_context.verify(attempted_password, stored_hash)

user_record = register_user("alice", "MyP@ssword123")
print(f"Stored in DB: {user_record}")
print()

result = login(user_record['password_hash'], "MyP@ssword123")
print(f"Login with correct password: {result}")
result = login(user_record['password_hash'], "wrongpassword")
print(f"Login with wrong password:   {result}")


# ============================================================
# What "One-Way" Means
# ============================================================
print()
print("=" * 60)
print("ONE-WAY HASHING — Even Developers Cannot Recover Passwords")
print("=" * 60)
print()
print("If a user forgets their password:")
print("  WRONG: email them their password (means you stored it plain text)")
print("  RIGHT: send a password reset link (generate a temporary token, user sets new password)")
print()
print("The stored hash is useless without the original password.")
print("Even the database administrator cannot log in as a user without their password.")
print("This is the expected behavior — it protects users.")


# Exercise:
# 1. Change the cost factor to find the value that gives ~100ms on your machine.
#    A cost of 12-13 is typical for modern hardware.
# 2. Write a function check_password_strength(password: str) -> list[str]
#    that returns a list of failed requirements (min 8 chars, uppercase, digit, symbol).
# 3. Simulate a brute force attack: create a list of 100 common passwords,
#    hash the target password, and measure how long it takes to find a match with bcrypt
#    vs SHA-256. The difference will surprise you.
# 4. Implement a "pepper": a secret value stored in an environment variable (NOT the database).
#    Prepend the pepper to the password before hashing. This means even if the DB leaks,
#    an attacker cannot crack the hashes without the pepper.
