# Password Hashing

## What You'll Learn
- Why plain text and fast hash storage are dangerous
- How bcrypt works and why it is the right tool for passwords
- The cost factor and how to tune it
- How to store and verify passwords correctly in Python
- What "one-way hashing" means for password recovery

---

## Explanation

### The Stakes

Data breaches happen constantly. Companies large and small have had their databases leaked. When that happens, the damage depends on how passwords were stored:

| Storage Method | Attacker Can...                                    |
|----------------|----------------------------------------------------|
| Plain text     | Read every password instantly                      |
| MD5/SHA1       | Crack most passwords in seconds with precomputed rainbow tables |
| SHA-256        | Crack 10+ billion guesses per second with a GPU   |
| bcrypt (cost 12) | Crack ~1000 guesses per second — makes brute force economically infeasible |

Real breach examples:
- **LinkedIn (2012)**: 117 million passwords stored as unsalted SHA-1 — cracked within days
- **Adobe (2013)**: 153 million passwords stored with 3DES encryption — reversed with cross-reference attacks
- **RockYou (2009)**: 32 million passwords stored in plain text — became the most famous password dictionary

### Why Fast Hashes Are Not Safe for Passwords

SHA-256 is a secure algorithm for its intended purpose (data integrity verification). It is not suitable for passwords because it was designed to be fast. A modern GPU can compute more than 10 billion SHA-256 hashes per second.

That means:
- A list of 1 billion common passwords can be checked in 0.1 seconds
- An 8-character lowercase password has 26^8 = 208 billion possibilities → cracked in ~21 seconds

bcrypt with cost 12 takes ~100ms per hash. The same GPU can compute about 10,000 bcrypt hashes per second instead of 10 billion. That 1 million× slowdown is intentional.

### The bcrypt Hash Format

```
$2b$12$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy
 |  | |  |                     |
 |  | |  +----salt (22 chars)--+---hash (31 chars)
 |  | +-- cost factor (12 = 2^12 iterations)
 |  +--- algorithm version
 +------ algorithm ($2b$ = bcrypt)
```

The salt is embedded in the hash. You do not store salt separately — it is already there. When verifying, bcrypt extracts the salt, rehashes the input with it, and compares.

### The Cost Factor

The cost factor controls how many iterations bcrypt runs (2^cost). Doubling the cost doubles the time:

```
Cost 10:  ~12ms   (old minimum, too fast on modern hardware)
Cost 12:  ~100ms  (current recommendation)
Cost 14:  ~400ms  (high security, may frustrate users)
Cost 16: ~1600ms  (very high security — unusable for most login flows)
```

You should benchmark on your actual hardware and choose a cost that gives ~100ms. As hardware gets faster over time, increase the cost factor.

---

## Key Concepts

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hash a password (generates salt automatically)
hashed = pwd_context.hash("mypassword")

# Verify a password against its hash
is_correct = pwd_context.verify("mypassword", hashed)

# Store in database: only the hash, never the raw password
user = {"username": "alice", "password_hash": hashed}

# Password recovery: NEVER email the password — send a reset link
# Generate a secure random token, store it temporarily, email the link
import secrets
reset_token = secrets.token_urlsafe(32)
```

```
bcrypt: one-way, salted, deliberately slow
  ✓ Different hash every time (different salt)
  ✓ Timing-safe verification
  ✓ Cannot reverse to get original password
  ✓ Cost factor is tunable as hardware improves
```

---

## Try It

```bash
pip install passlib[bcrypt] bcrypt
python main.py
```

Observe:
- The same password produces a different hash each time (different salt)
- Higher cost factor = longer hashing time
- Verification returns True for correct password, False for wrong

---

## Summary

bcrypt is one-way — even the developer cannot recover user passwords. This is a feature, not a limitation. It means that if your database leaks, users' other accounts (email, banking) are protected. If a user forgets their password, the only correct response is a password reset flow — never store or email the original password.

The cost factor should be tuned so hashing takes approximately 100ms on your production hardware. Review and increase it as hardware improves — bcrypt's design allows you to rehash existing passwords with a higher cost at the next login.
