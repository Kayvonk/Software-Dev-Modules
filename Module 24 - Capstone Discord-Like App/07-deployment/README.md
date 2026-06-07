# Capstone Lesson 07 — Deployment

## What You'll Deploy
The complete chat application (FastAPI backend + PostgreSQL) using Docker Compose, ready for a production VPS.

---

## What's Included

```
07-deployment/
├── Dockerfile              # Backend container image
├── docker-compose.yml      # Starts api + postgres together
├── nginx.conf              # Reverse proxy config
└── README.md
```

---

## Quick Start (Local)

```bash
# Clone the capstone source (from Lessons 03-04)
# Then from this directory:

docker compose up --build

# API running at:  http://localhost:8000
# API docs at:     http://localhost:8000/docs
# PostgreSQL at:   localhost:5432
```

---

## Deploying to a VPS

### Step 1: Get a Server

DigitalOcean, Linode, or Hetzner — a $6/month VPS runs this fine.

```bash
# SSH in
ssh root@YOUR_IP
```

### Step 2: Install Docker

```bash
curl -fsSL https://get.docker.com | sh
apt install -y docker-compose-plugin
```

### Step 3: Upload Your Code

```bash
# From your local machine
scp -r ./capstone root@YOUR_IP:/opt/chatapp
```

### Step 4: Configure Secrets

```bash
# On the server
cd /opt/chatapp
cp .env.example .env
nano .env  # Set real SECRET_KEY and DATABASE_URL
```

### Step 5: Start Everything

```bash
docker compose -f docker-compose.yml up -d
docker compose logs -f api  # watch logs
```

### Step 6: Add a Domain and SSL

```bash
# Point your domain's A record to YOUR_IP
# Then on the server:
apt install certbot
certbot certonly --standalone -d yourdomain.com

# Update nginx.conf with the certificate paths
docker compose restart nginx
```

---

## Scaling

For more traffic:

```bash
# Run 4 API workers instead of 1
docker compose up --scale api=4
```

For even more: use a proper orchestrator (Kubernetes, Docker Swarm) or a managed platform like Fly.io.

---

## Health Check

```bash
curl http://localhost:8000/health
# {"status": "ok", "version": "1.0.0"}
```

---

## Monitoring

```bash
# View live logs
docker compose logs -f

# Resource usage
docker stats

# Restart a crashed service
docker compose restart api
```

---

## Key Takeaways

- Docker Compose makes the entire stack (API + database) start with one command
- Environment variables for all secrets — never hardcode them in Docker images
- The real production stack adds: Nginx (SSL termination) → Docker API → PostgreSQL volume
- Data persists in Docker volumes even when containers restart
- Start small (one VPS), scale only when you have real traffic data
