# Authentication vs Authorization

## What You'll Learn
- The exact difference between authentication and authorization
- Real-world examples from Discord
- Role-Based Access Control (RBAC) and how it maps to Discord's permission system
- Session-based vs token-based authentication
- What OAuth2 is and why it exists
- The principle of least privilege

---

## Explanation

### Authentication: "Who Are You?"

Authentication is the process of **verifying identity**. It answers the question: "Are you who you claim to be?"

When you log into Discord:
1. You submit your email and password
2. Discord hashes your password and compares it to the stored hash
3. If they match, you are authenticated — your identity is confirmed
4. Discord creates a session or issues a token to remember you

Authentication methods:
- Password (something you know)
- Hardware key / authenticator app (something you have)
- Biometrics (something you are)
- OAuth2 (delegated — "GitHub confirms I am alice@github.com")

### Authorization: "What Can You Do?"

Authorization is the process of **verifying permissions**. It answers the question: "Are you allowed to do this?"

After you are logged into Discord:
- Can you read messages in `#announcements`? → Authorization check
- Can you send messages in `#announcements`? → Authorization check (maybe not)
- Can you delete other people's messages? → Authorization check (moderators only)
- Can you ban users? → Authorization check (admins only)
- Can you delete the entire server? → Authorization check (owner only)

Authentication happens once (at login). Authorization happens on **every single action**.

```
Request: DELETE /channels/123/messages/456

Step 1 — Authentication:
  Read Authorization header → extract JWT → verify signature → get user_id = "abc"
  ✓ Identity confirmed: user "abc"

Step 2 — Authorization:
  Does user "abc" have MANAGE_MESSAGES permission in channel 123?
  ✓ They are a moderator in that server → permission granted

Step 3 — Action:
  Delete the message.
```

If either step fails, the request is rejected before any action is taken.

---

### RBAC: Role-Based Access Control

RBAC is the most common authorization model. Instead of assigning permissions directly to users, you define **roles** and assign roles to users. Roles have permissions.

Discord's permission model is a perfect example of RBAC:

```
Roles (in a Discord Server):
  Owner
    └── All permissions (cannot be revoked)

  Admin
    └── ADMINISTRATOR (effectively all permissions)

  Moderator
    └── MANAGE_MESSAGES
    └── KICK_MEMBERS
    └── BAN_MEMBERS
    └── MANAGE_CHANNELS (maybe)

  Member
    └── SEND_MESSAGES
    └── READ_MESSAGE_HISTORY
    └── ADD_REACTIONS

  @everyone (all users default)
    └── VIEW_CHANNEL
    └── SEND_MESSAGES (in some channels)
```

When checking if a user can perform an action:
1. Get the user's roles in this server
2. Collect all permissions granted by those roles
3. Check if the required permission is in that set

Discord adds channel-level permission overrides on top of this — a role might have SEND_MESSAGES globally, but a specific channel can deny it.

```python
def has_permission(user_roles: list[str], required_permission: str, channel_overrides: dict) -> bool:
    # Collect all permissions from all roles
    user_permissions = set()
    for role in user_roles:
        user_permissions.update(ROLE_PERMISSIONS.get(role, set()))

    # Apply channel-level overrides
    channel_deny = channel_overrides.get('deny', set())
    channel_allow = channel_overrides.get('allow', set())

    # Channel allows override role denies; channel denies override role allows
    if required_permission in channel_deny:
        return False
    if required_permission in channel_allow:
        return True

    return required_permission in user_permissions
```

---

### Session-Based vs Token-Based Auth

**Session-based (stateful):**

```
Login Request
     |
     v
Server creates a session in the database:
  sessions["abc123"] = {user_id: 1, created_at: ..., expires_at: ...}
     |
     v
Server sends cookie: session_id=abc123

Future Requests
     |
     v
Server reads session_id from cookie
Server looks up session in database
Server fetches user data
```

Pros: easy to invalidate (just delete the session row), can see all active sessions.
Cons: every request hits the database; doesn't scale horizontally without a shared session store (Redis).

**Token-based (stateless):**

```
Login Request
     |
     v
Server creates a JWT containing user_id, username, roles
JWT is signed with server's secret key
     |
     v
Server sends the JWT to the client

Future Requests
     |
     v
Client sends JWT in Authorization header
Server verifies the signature (no database needed)
Server reads user info directly from the token payload
```

Pros: no database lookup per request; scales horizontally — any server can verify any token.
Cons: cannot invalidate individual tokens before expiry; token payload is readable by anyone (don't store secrets in it).

---

### OAuth2: Delegated Authorization

OAuth2 solves a specific problem: allowing a third-party app to access resources on another service without sharing your password.

Example: you want to sign in to Stack Overflow using your GitHub account.

Without OAuth2, Stack Overflow would ask for your GitHub password. That is terrible — Stack Overflow could steal it, use it for anything, and you can never take back access without changing your password.

With OAuth2:

```
You                    Stack Overflow              GitHub

  [Click "Sign in with GitHub"]
  |
  +-- Redirect to GitHub --------------------------------->
  |   github.com/login/oauth/authorize
  |   ?client_id=stackexchange
  |   &redirect_uri=stackoverflow.com/callback
  |   &scope=read:user,user:email
  |
  |   [GitHub shows consent screen: "Stack Overflow wants to read your profile"]
  |
  |<-- You approve, GitHub redirects back ----------------
  |   stackoverflow.com/callback?code=abc123
  |
  +-- Stack Overflow exchanges code for token ----------->
  |   (server-side, never exposed to browser)
  |   POST github.com/login/oauth/access_token
  |   {client_id, client_secret, code}
  |<------------------------------------------------------|
  |   {access_token: "gho_...", scope: "read:user"}
  |
  +-- Stack Overflow calls GitHub API ------------------->
  |   GET api.github.com/user
  |   Authorization: token gho_...
  |<-----------------------------------------------------|
  |   {login: "alice", email: "alice@example.com", ...}
  |
  [Stack Overflow creates/logs in your account]
```

Key properties:
- You never share your GitHub password with Stack Overflow
- GitHub is the one verifying your identity
- You can revoke Stack Overflow's access from GitHub settings without changing your password
- Stack Overflow only gets the permissions (scope) you approved

---

### The Principle of Least Privilege

Grant every user, role, and system the minimum permissions needed to do their job.

**Bad:**
```python
# Every API call runs as database superuser
# If this code has a bug, an attacker has full database access
conn = psycopg2.connect("postgresql://superuser:password@db/app")
```

**Good:**
```python
# API server connects as a limited user
# This user can only SELECT/INSERT/UPDATE on app tables
# Cannot drop tables, cannot access other databases
conn = psycopg2.connect("postgresql://app_user:password@db/app")
```

**Discord example:**
- A bot only gets the permissions the server admin explicitly grants it
- A read-only bot should only have VIEW_CHANNEL, not SEND_MESSAGES or MANAGE_MESSAGES
- If the bot is compromised, the attacker can only do what the bot was authorized to do

Least privilege limits the blast radius of any security incident — whether it is a bug, a compromised credential, or a malicious actor.

---

## Key Concepts

```
Authentication = "Who are you?" → verify identity
Authorization  = "What can you do?" → verify permissions

Authentication happens once (login).
Authorization happens on every request.

RBAC: User → Roles → Permissions
  User "alice" has role "moderator"
  "moderator" has permission "MANAGE_MESSAGES"
  → alice can delete messages

Session auth (stateful):
  server stores session in DB
  client sends session_id cookie
  server looks up session on every request

Token auth (stateless / JWT):
  server signs a token with a secret key
  client sends token in Authorization header
  server verifies signature (no DB lookup)

OAuth2: delegate access without sharing passwords
  client_id + client_secret + authorization_code → access_token

Least privilege: grant only what is needed, nothing more
```

---

## Try It

Think through these scenarios and decide: authentication issue or authorization issue?

1. A user tries to log in with the wrong password. **Authentication** — identity not confirmed.
2. A logged-in user tries to delete another user's post. **Authorization** — they don't have that permission.
3. A JWT token has been tampered with (signature is invalid). **Authentication** — identity not confirmed.
4. A moderator tries to ban the server owner. **Authorization** — insufficient permissions.
5. An API key has expired. **Authentication** — credentials are no longer valid.

Design the roles for a simple blog platform:
- What roles would you need? (Visitor, Author, Editor, Admin)
- What permissions does each role have? (Read, Write, Edit-own, Edit-any, Delete, Manage-users)

---

## Summary

Authentication and authorization are distinct concepts that work together. Authentication proves who you are. Authorization determines what you can do. Every secure system needs both.

RBAC is the practical way to implement authorization at scale — roles group permissions and users get roles. This is how Discord, GitHub, AWS IAM, and almost every enterprise system work.

OAuth2 solves the delegation problem — letting one service act on behalf of a user at another service without sharing credentials. Understanding it helps you implement "Sign in with Google/GitHub" and consume third-party APIs with user authorization.
