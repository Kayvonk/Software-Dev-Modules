# Lesson 01 — How Deployment Works

## What You'll Learn
What happens when you "deploy" software — from a developer's laptop to a server that real users connect to.

---

## 1. What Is Deployment?

**Deployment** is the process of taking code from your local machine and making it run on a server that other people can access.

The gap between "works on my machine" and "works in production" is what deployment bridges.

---

## 2. The Journey of Code

```
Developer writes code
        ↓
Code is pushed to GitHub
        ↓
CI runs tests automatically
        ↓
Build: code is compiled / packaged / containerized
        ↓
Deploy: the package is placed on a server
        ↓
Server starts the process
        ↓
DNS routes traffic to the server
        ↓
Users access the app
```

---

## 3. Types of Hosting

### Virtual Private Server (VPS)
A virtual machine you manage yourself. You get root access to a Linux server.

- **Providers:** DigitalOcean, Linode, Hetzner, AWS EC2, Google Compute Engine
- **Pros:** Full control, cheapest per resource
- **Cons:** You manage everything — OS updates, SSL, process management

### Platform-as-a-Service (PaaS)
A managed platform that handles the server for you. You just push code.

- **Providers:** Render, Railway, Heroku, Fly.io
- **Pros:** No server management, git push deploys, SSL included
- **Cons:** Less control, higher cost at scale, lock-in

### Serverless
Your code runs in response to requests; no server to manage at all.

- **Providers:** AWS Lambda, Google Cloud Functions, Vercel, Cloudflare Workers
- **Pros:** Scales to zero (no idle cost), infinite scale in bursts
- **Cons:** Cold starts, stateless, harder to debug

---

## 4. What a Production Server Looks Like

A typical server running a Python backend:

```
Internet
    ↓
Nginx (reverse proxy + SSL termination)
    ↓ (forwards to localhost:8000)
Gunicorn (WSGI server — manages Python worker processes)
    ↓
FastAPI / Django app (your code)
    ↓
PostgreSQL database (runs on same or separate server)
```

**Why Nginx?** Your Python app can't efficiently serve thousands of concurrent connections or serve static files. Nginx handles that and forwards only API requests to Python.

**Why Gunicorn?** FastAPI with `uvicorn` is single-process. Gunicorn spawns multiple worker processes to use all CPU cores.

---

## 5. The Deploy Pipeline

A deploy pipeline is the sequence of automated steps that take code from git to production:

```
git push origin main
        ↓
GitHub Actions CI starts
        ↓
  1. Install dependencies
  2. Run linting (flake8, mypy)
  3. Run tests (pytest)
  4. Build Docker image
  5. Push image to registry
        ↓
Deploy step
  6. SSH to server OR call deployment API
  7. Pull new image
  8. Run database migrations
  9. Restart app processes
        ↓
Health check: is /health returning 200?
        ↓
Done — new version is live
```

---

## 6. Zero-Downtime Deployment

Naive deployments cause brief outages. Zero-downtime strategies:

**Rolling update:** Start new instances before stopping old ones. At no point is the app completely down.

**Blue-green:** Two identical environments. Route traffic from blue (current) to green (new) once it's ready. Instant rollback if needed.

**Canary:** Route 5% of traffic to the new version. If no errors, increase to 25%, 50%, 100%.

---

## 7. Key Concepts

| Term | Meaning |
|------|---------|
| **Production** | The live environment real users interact with |
| **Staging** | A production-like environment for final testing |
| **Development** | Your local machine |
| **Environment variable** | Config values set on the server (not in code) |
| **Health check** | An endpoint (`/health`) that returns 200 if the app is up |
| **Rollback** | Reverting to a previous working version |
| **Uptime** | Percentage of time the service is available (99.9% = ~8.7h/year downtime) |

---

## Key Takeaways

- Deployment moves code from local → server → users via an automated pipeline
- Choose hosting based on your trade-offs: control (VPS) vs convenience (PaaS) vs scale (serverless)
- A production Python app typically runs: Nginx → Gunicorn → Your app → PostgreSQL
- CI/CD pipelines automate testing and deployment — never deploy manually to production
- Zero-downtime deployment strategies (rolling, blue-green, canary) keep your app available during updates
