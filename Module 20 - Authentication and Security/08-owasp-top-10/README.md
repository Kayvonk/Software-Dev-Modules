# Lesson 08 — OWASP Top 10

## What You'll Learn
The ten most critical web application security risks according to OWASP (Open Web Application Security Project), how each attack works, and how to prevent it.

---

## What Is OWASP?

The Open Web Application Security Project (OWASP) is a nonprofit organization that publishes security guidance. Their **Top 10** list is updated every few years and represents the most common and impactful vulnerabilities found in real applications.

Every professional developer should know this list.

---

## A01 — Broken Access Control

**What it is:** Users can do things they shouldn't be allowed to do.

**Example:**
```
GET /api/users/123/invoices   (your account)
GET /api/users/124/invoices   (change 123 → 124, now you see someone else's invoices)
```
This is called **Insecure Direct Object Reference (IDOR)**.

**Prevention:**
- Check authorization on every request — not just whether a user is logged in, but whether they own the resource
- Use random UUIDs instead of sequential IDs
- Server-side authorization; never rely on the client to enforce access

---

## A02 — Cryptographic Failures

**What it is:** Sensitive data is exposed because it's not properly encrypted.

**Examples:**
- Passwords stored in plain text or with weak hashing (MD5)
- Credit card data transmitted over HTTP
- Secrets hardcoded in source code

**Prevention:**
- Hash passwords with bcrypt, Argon2, or scrypt — never MD5/SHA1
- Use HTTPS everywhere (TLS 1.2+)
- Store secrets in environment variables, not code
- Encrypt sensitive database fields at rest

---

## A03 — Injection

**What it is:** Attacker-controlled data changes the structure of a query or command.

**Types:**
- SQL injection
- Command injection
- LDAP injection
- Template injection

**Example:**
```sql
-- Vulnerable
SELECT * FROM users WHERE name = 'alice' OR '1'='1'

-- Attacker bypasses login
```

**Prevention:**
- Parameterized queries / prepared statements
- Input validation and allowlists
- Least privilege database accounts

*(Covered in depth in Lesson 07)*

---

## A04 — Insecure Design

**What it is:** Security wasn't considered during design, so no amount of implementation fixes can make it secure.

**Example:** A "secret question" password reset system. Even if implemented perfectly, the design is flawed — mother's maiden name can be researched.

**Prevention:**
- Threat modeling during design
- Secure design patterns (deny by default, least privilege)
- Security review before building, not after

---

## A05 — Security Misconfiguration

**What it is:** Default credentials, unnecessary features enabled, misconfigured cloud permissions, error messages that reveal internals.

**Examples:**
- Default admin password `admin/admin` left unchanged
- Debug mode enabled in production (stack traces visible to users)
- AWS S3 bucket set to public
- Directory listing enabled on web server

**Prevention:**
- Disable all unnecessary features, ports, services
- Change all default credentials
- Never show detailed error messages to users
- Regularly audit configurations

---

## A06 — Vulnerable and Outdated Components

**What it is:** Using libraries, frameworks, or OS packages with known security vulnerabilities.

**Example:** Running an old version of Log4j with the Log4Shell vulnerability (CVE-2021-44228), which allowed remote code execution.

**Prevention:**
```bash
# Python: check for known vulnerabilities
pip install safety
safety check

# JavaScript
npm audit

# Keep dependencies updated
pip list --outdated
npm outdated
```

---

## A07 — Identification and Authentication Failures

**What it is:** Weak authentication allows attackers to assume other users' identities.

**Examples:**
- Allowing weak passwords (`123456`)
- No rate limiting on login attempts (allows brute force)
- Session tokens in URL parameters (logged in browser history)
- Not invalidating sessions on logout

**Prevention:**
- Require strong passwords
- Implement rate limiting and account lockout
- Use HTTPS for all authentication
- Invalidate server-side sessions on logout
- Implement MFA

---

## A08 — Software and Data Integrity Failures

**What it is:** Code or data is assumed to be trustworthy without verification.

**Example:** Insecure deserialization — application deserializes untrusted data, allowing attacker to execute arbitrary code or tamper with objects.

**Another example:** CI/CD pipeline pulls a dependency from a compromised npm package.

**Prevention:**
- Verify checksums/signatures of downloaded packages
- Use trusted, signed package repositories
- Validate deserialized data; avoid deserializing untrusted data
- Use signed JWTs and verify signatures

---

## A09 — Security Logging and Monitoring Failures

**What it is:** Attacks go undetected because the application doesn't log security events, or logs aren't monitored.

**Example:** An attacker attempts 10,000 logins over a week. If there are no alerts on failed authentication, the breach is discovered only after data is stolen.

**Prevention:**
- Log all authentication events (success and failure)
- Log access control failures
- Log input validation failures (potential probing)
- Set up alerts for anomalies
- Protect logs from tampering

```python
import logging

logging.basicConfig(
    filename='security.log',
    level=logging.WARNING,
    format='%(asctime)s %(levelname)s %(message)s'
)

def login(username, password):
    if not authenticate(username, password):
        logging.warning(f"Failed login attempt for user: {username}")
        return False
    logging.info(f"Successful login: {username}")
    return True
```

---

## A10 — Server-Side Request Forgery (SSRF)

**What it is:** The server fetches a URL provided by an attacker, potentially accessing internal services.

**Example:**
```
POST /fetch-profile-image
{"url": "http://169.254.169.254/latest/meta-data/iam/security-credentials/"}
```
On AWS, this URL returns the server's IAM credentials. The attacker now has cloud access.

**Prevention:**
- Validate and allowlist URLs (scheme, host, port)
- Block requests to private IP ranges (10.x, 172.16.x, 192.168.x, 169.254.x)
- Don't forward raw HTTP responses to users
- Use a network-level firewall to block outbound access to metadata endpoints

---

## Quick Reference

| # | Name | Root Cause | Primary Fix |
|---|------|-----------|------------|
| A01 | Broken Access Control | Missing authorization checks | Server-side authz on every request |
| A02 | Cryptographic Failures | Weak/missing encryption | bcrypt passwords, TLS, env secrets |
| A03 | Injection | Unsanitized input in queries | Parameterized queries |
| A04 | Insecure Design | Security not designed in | Threat modeling upfront |
| A05 | Security Misconfiguration | Defaults left unchanged | Harden and audit configs |
| A06 | Vulnerable Components | Outdated dependencies | Regular updates + audit tools |
| A07 | Auth Failures | Weak auth implementation | Rate limiting, MFA, strong sessions |
| A08 | Integrity Failures | Unverified data/packages | Signed packages, avoid unsafe deserialization |
| A09 | Logging Failures | Attacks go unnoticed | Log security events, alert on anomalies |
| A10 | SSRF | Server fetches attacker URLs | Allowlist outbound URLs |

---

## Key Takeaways

- Security is a shared responsibility across design, development, and operations
- Most vulnerabilities are preventable with well-established patterns
- Run `safety check` (Python) or `npm audit` regularly to catch vulnerable dependencies
- Log security events in production — you can't respond to what you can't detect
- The OWASP website has detailed guides, cheat sheets, and testing tools for each category
