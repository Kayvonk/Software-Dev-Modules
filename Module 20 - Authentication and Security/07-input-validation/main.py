import html
import os
import subprocess
import sqlite3
from pathlib import Path


# ── SQL Injection Prevention ──────────────────────────────────────────────────

def setup_db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    conn.execute("INSERT INTO users VALUES (1, 'alice', 'hashed_pw')")
    conn.execute("INSERT INTO users VALUES (2, 'bob', 'hashed_pw2')")
    return conn


def vulnerable_login(conn, username):
    # NEVER do this — directly interpolating user input into SQL
    query = f"SELECT * FROM users WHERE username = '{username}'"
    try:
        rows = conn.execute(query).fetchall()
        return rows
    except sqlite3.OperationalError as e:
        return f"SQL Error: {e}"


def safe_login(conn, username):
    # Parameterized query — the DB driver handles escaping
    rows = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchall()
    return rows


def demo_sql_injection():
    print("=== SQL Injection ===")
    conn = setup_db()

    normal_input = "alice"
    malicious_input = "' OR '1'='1"

    print(f"Normal input → vulnerable: {vulnerable_login(conn, normal_input)}")
    print(f"Injection attempt → vulnerable: {vulnerable_login(conn, malicious_input)}")

    print(f"Normal input → safe: {safe_login(conn, normal_input)}")
    print(f"Injection attempt → safe (empty): {safe_login(conn, malicious_input)}")
    print()


# ── Command Injection Prevention ──────────────────────────────────────────────

def vulnerable_ping(host):
    # VULNERABLE: shell=True interprets the whole string as a shell command
    # An attacker could pass: "8.8.8.8; rm important_file"
    try:
        result = subprocess.run(f"echo Pinging {host}", shell=True, capture_output=True, text=True)
        return result.stdout.strip()
    except Exception as e:
        return str(e)


def safe_ping(host):
    # Safe: argument list — shell never processes the host string
    try:
        result = subprocess.run(["echo", "Pinging", host], capture_output=True, text=True)
        return result.stdout.strip()
    except Exception as e:
        return str(e)


def demo_command_injection():
    print("=== Command Injection ===")
    normal_host = "8.8.8.8"
    malicious_host = "8.8.8.8; echo INJECTED"

    print(f"Normal host → vulnerable: {vulnerable_ping(normal_host)}")
    print(f"Injection → vulnerable (shell executes extra command): {vulnerable_ping(malicious_host)}")

    print(f"Normal host → safe: {safe_ping(normal_host)}")
    print(f"Injection → safe (treated as literal string): {safe_ping(malicious_host)}")
    print()


# ── XSS Prevention ────────────────────────────────────────────────────────────

def render_vulnerable(username):
    # Directly embedding user input into HTML
    return f"<p>Hello {username}</p>"


def render_safe(username):
    # html.escape converts < > & " ' to safe HTML entities
    escaped = html.escape(username)
    return f"<p>Hello {escaped}</p>"


def demo_xss():
    print("=== XSS Prevention ===")
    normal_name = "Alice"
    malicious_name = '<script>alert("XSS")</script>'

    print(f"Normal → vulnerable: {render_vulnerable(normal_name)}")
    print(f"Malicious → vulnerable: {render_vulnerable(malicious_name)}")

    print(f"Normal → safe: {render_safe(normal_name)}")
    print(f"Malicious → safe (escaped): {render_safe(malicious_name)}")
    print()


# ── Path Traversal Prevention ─────────────────────────────────────────────────

BASE_DIR = Path("/tmp/uploads").resolve()


def vulnerable_read(filename):
    path = Path(f"/tmp/uploads/{filename}")
    try:
        return path.read_text()
    except FileNotFoundError:
        return "File not found"


def safe_read(filename):
    resolved = (BASE_DIR / filename).resolve()
    if not str(resolved).startswith(str(BASE_DIR)):
        return "ERROR: Path traversal attempt blocked"
    try:
        return resolved.read_text()
    except FileNotFoundError:
        return "File not found (safely)"


def demo_path_traversal():
    print("=== Path Traversal ===")
    os.makedirs("/tmp/uploads", exist_ok=True)
    Path("/tmp/uploads/hello.txt").write_text("Hello from uploads!")

    normal_file = "hello.txt"
    traversal_attempt = "../../../etc/hostname"

    print(f"Normal file → vulnerable: {vulnerable_read(normal_file)}")
    print(f"Traversal → vulnerable (reads /etc/hostname if allowed): {vulnerable_read(traversal_attempt)}")

    print(f"Normal file → safe: {safe_read(normal_file)}")
    print(f"Traversal → safe: {safe_read(traversal_attempt)}")
    print()


# ── Input Type Validation ─────────────────────────────────────────────────────

def validate_age(value):
    try:
        age = int(value)
    except (ValueError, TypeError):
        return None, "Age must be a number"
    if age < 0 or age > 150:
        return None, f"Age {age} is out of valid range"
    return age, None


def validate_username(value):
    if not isinstance(value, str):
        return None, "Username must be a string"
    value = value.strip()
    if len(value) < 3:
        return None, "Username too short (minimum 3 characters)"
    if len(value) > 30:
        return None, "Username too long (maximum 30 characters)"
    if not value.replace("_", "").isalnum():
        return None, "Username may only contain letters, numbers, and underscores"
    return value, None


def demo_validation():
    print("=== Type and Format Validation ===")
    for age_input in ["25", "-5", "999", "abc", None]:
        result, error = validate_age(age_input)
        status = f"OK ({result})" if result is not None else f"INVALID — {error}"
        print(f"  Age '{age_input}': {status}")

    print()
    for name in ["alice", "al", "a" * 35, "alice<>sql", "valid_user_123"]:
        result, error = validate_username(name)
        status = f"OK ({result})" if result is not None else f"INVALID — {error}"
        print(f"  Username '{name}': {status}")
    print()


if __name__ == "__main__":
    demo_sql_injection()
    demo_command_injection()
    demo_xss()
    demo_path_traversal()
    demo_validation()
