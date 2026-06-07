# Lesson 03 — Docker Fundamentals

## What You'll Learn
What Docker is, why it solves the "works on my machine" problem, and how to containerize a Python application.

---

## 1. The Problem Docker Solves

A developer builds an app on macOS with Python 3.11, specific library versions, and PostgreSQL 15. The server runs Ubuntu with Python 3.9. The app breaks in production.

**Docker packages your app with everything it needs** — Python version, libraries, system dependencies — into a **container** that runs identically everywhere.

---

## 2. Core Concepts

| Term | Meaning |
|------|---------|
| **Image** | A blueprint — a read-only snapshot of the filesystem and config |
| **Container** | A running instance of an image (like a process from a program) |
| **Dockerfile** | The recipe that builds an image |
| **Docker Hub** | A registry of public images (like npm for containers) |
| **docker-compose** | A tool for running multiple containers together |

---

## 3. The Dockerfile

```dockerfile
# Start from an official Python image
FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /app

# Copy and install dependencies first (leverages layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the source code
COPY . .

# Tell Docker which port the app listens on (documentation only)
EXPOSE 8000

# The command to start the app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Why copy requirements.txt before the code?
Docker builds in layers. If `requirements.txt` hasn't changed, Docker reuses the cached `pip install` layer — much faster rebuilds.

---

## 4. Build and Run

```bash
# Build the image (tags it "myapp:latest")
docker build -t myapp:latest .

# Run a container from the image
docker run -p 8000:8000 myapp:latest
# -p 8000:8000 maps host port 8000 → container port 8000

# Run in the background (detached)
docker run -d -p 8000:8000 --name my-container myapp:latest

# See running containers
docker ps

# View logs
docker logs my-container

# Stop and remove
docker stop my-container
docker rm my-container
```

---

## 5. Docker Compose

A single app often needs multiple services: the API, a database, a cache. `docker-compose.yml` defines and starts them all together.

```yaml
version: "3.9"

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/myapp
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      POSTGRES_PASSWORD: password
      POSTGRES_DB: myapp
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

```bash
# Start all services
docker compose up

# Start in background
docker compose up -d

# Stop all services
docker compose down

# Stop and delete volumes (wipes the database)
docker compose down -v
```

---

## 6. Useful Commands

```bash
# List all images
docker images

# Remove an image
docker rmi myapp:latest

# Run a command inside a running container
docker exec -it my-container bash

# Copy files from container to host
docker cp my-container:/app/logs/app.log ./app.log

# See container resource usage
docker stats
```

---

## 7. .dockerignore

Like `.gitignore`, but tells Docker what NOT to copy into the build context:

```
.git
.env
__pycache__
*.pyc
.venv
node_modules
```

Without this, Docker copies your entire `.git` directory and virtual environment — much slower builds.

---

## 8. Build and Run the Example

```bash
# From this directory:
docker build -t lesson-docker .
docker compose up

# Visit http://localhost:8000 in your browser
# Ctrl+C to stop
```

Expected output:
```
[+] Building 12.5s (10/10) FINISHED
docker-compose  | api_1  | INFO:     Started server process [1]
docker-compose  | api_1  | INFO:     Application startup complete.
docker-compose  | api_1  | INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

## Key Takeaways

- Docker packages code + runtime + dependencies into a container that runs identically everywhere
- `Dockerfile` is the build recipe; each `RUN`/`COPY` creates a cached layer
- Copy `requirements.txt` before source code to speed up rebuilds
- `docker-compose` orchestrates multiple containers (app + database + cache) with one command
- Use `.dockerignore` to exclude files from the build context
- Containers are disposable — the database data must be stored in a **volume**, not inside the container
