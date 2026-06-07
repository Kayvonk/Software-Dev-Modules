# Lesson 02 — Environment Variables

## What You'll Learn
What environment variables are, why they're the standard way to configure applications, and how to use them safely.

---

## 1. What Are Environment Variables?

Environment variables are key-value pairs set **outside** your code, in the operating system environment where your process runs.

```bash
# Set in the shell
export DATABASE_URL="postgresql://user:pass@localhost:5432/mydb"
export SECRET_KEY="some-random-string"
export DEBUG="false"

# Your Python code reads them
import os
db_url = os.environ["DATABASE_URL"]
```

---

## 2. Why Not Hardcode Config in Code?

Hardcoded configuration causes real problems:

| Problem | Example |
|---------|---------|
| Secrets end up in git | `password = "mypassword123"` checked into GitHub |
| Can't run in multiple environments | Dev database URL differs from production |
| Config changes require code changes (and a deploy) | Changing a feature flag means a code change |

The [12-Factor App](https://12factor.net/config) methodology (used by Heroku, modern cloud apps) states: **store config in the environment, not the code**.

---

## 3. The `.env` File

For local development, hardcoding into the shell is inconvenient. A `.env` file holds your local settings:

```bash
# .env
DATABASE_URL=postgresql://postgres:password@localhost:5432/myapp_dev
SECRET_KEY=dev-secret-key-not-for-production
DEBUG=true
PORT=8000
SMTP_HOST=localhost
SMTP_PORT=1025
```

The `python-dotenv` library loads this file:

```python
from dotenv import load_dotenv
import os

load_dotenv()  # reads .env into os.environ

db_url = os.environ["DATABASE_URL"]
debug = os.getenv("DEBUG", "false").lower() == "true"
```

**Critical:** Add `.env` to `.gitignore`. Never commit it.

---

## 4. `.env.example` — The Safe Template

Commit a `.env.example` (or `.env.template`) file with fake values to show teammates what variables are needed:

```bash
# .env.example — commit this, not .env
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
SECRET_KEY=change-me-generate-with-openssl-rand-hex-32
DEBUG=false
PORT=8000
```

New team members: `cp .env.example .env` then fill in real values.

---

## 5. Setting Variables in Production

Never use a `.env` file in production — it's a plaintext file with secrets on the server.

Instead, set them through your platform:

**On a VPS:**
```bash
# In systemd service file or shell profile
export SECRET_KEY="real-production-key"
export DATABASE_URL="postgresql://..."
```

**On Render/Railway/Heroku:**
Dashboard → Environment → Add variable

**In Docker:**
```bash
docker run -e SECRET_KEY="xyz" -e DATABASE_URL="..." myapp
```

**In GitHub Actions:**
Repository → Settings → Secrets and variables → Actions

---

## 6. Typed Config with Pydantic

Pydantic's `BaseSettings` reads from environment variables and validates types:

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    secret_key: str
    debug: bool = False
    port: int = 8000
    max_connections: int = 10

    class Config:
        env_file = ".env"  # also reads from .env in development

settings = Settings()  # raises ValidationError if required vars are missing

print(settings.port)        # int, not string
print(settings.debug)       # bool, not "true"
```

---

## 7. Run the Example

```bash
cp .env.example .env
# Edit .env with your local values

pip install python-dotenv pydantic-settings
python main.py
```

Expected output:
```
Loaded config:
  database_url: postgresql://postgres:password@localhost:5432/myapp_dev
  debug: True
  port: 8000
  app_name: MyApp
Missing required variable: SECRET_KEY → ValidationError raised
```

---

## Key Takeaways

- Environment variables separate config from code — the core principle
- Use `.env` for local development, loaded with `python-dotenv`
- Commit `.env.example`, never `.env`
- Production secrets go in platform dashboards, server environment, or secret managers (AWS Secrets Manager, HashiCorp Vault)
- Validate and type-convert environment variables at startup with Pydantic `BaseSettings`
- If a required variable is missing, fail loudly at startup — not later with a confusing error
