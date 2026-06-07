# Lesson 04 — Deploying a Python Backend

## What You'll Learn
How to deploy a FastAPI app to a production server — both via a managed platform (Render/Railway) and a bare VPS with Ubuntu.

---

## 1. Option A: Managed Platform (Render or Railway)

These platforms handle servers, SSL, and scaling for you. You just push code.

### Render

1. **Create an account** at render.com
2. **Connect your GitHub repository**
3. **New → Web Service**
   - Environment: Python
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. **Add environment variables** in the dashboard
5. **Deploy** — Render builds and runs your app, gives you a `.onrender.com` URL

Every push to `main` triggers a new deployment automatically.

### Railway

Same workflow:
1. New project → Deploy from GitHub
2. Add variables in the Variables tab
3. Railway detects Python and sets start command automatically

Both give you: free SSL, automatic deploys, logs, and environment variable management.

---

## 2. Option B: VPS with Ubuntu

More work, more control. This is how servers like Discord's infrastructure work at the base level.

### Step 1: Provision the Server

Get a VPS from DigitalOcean, Linode, or Hetzner. SSH in as root:

```bash
ssh root@YOUR_SERVER_IP
```

### Step 2: Create a Non-Root User

```bash
adduser deploy
usermod -aG sudo deploy
# Copy your SSH key to the new user
rsync --archive --chown=deploy:deploy ~/.ssh /home/deploy
```

### Step 3: Install Dependencies

```bash
apt update && apt upgrade -y
apt install -y python3 python3-pip python3-venv nginx git
```

### Step 4: Clone and Set Up Your App

```bash
su - deploy
git clone https://github.com/yourname/your-app.git /home/deploy/app
cd /home/deploy/app

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Step 5: Set Environment Variables

```bash
# /home/deploy/app/.env (never commit this)
DATABASE_URL=postgresql://...
SECRET_KEY=your-real-secret-key
DEBUG=false
```

### Step 6: Configure Gunicorn as a Service

```bash
# /etc/systemd/system/myapp.service
[Unit]
Description=MyApp FastAPI service
After=network.target

[Service]
User=deploy
WorkingDirectory=/home/deploy/app
EnvironmentFile=/home/deploy/app/.env
ExecStart=/home/deploy/app/.venv/bin/gunicorn main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 127.0.0.1:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable myapp
systemctl start myapp
systemctl status myapp
```

### Step 7: Configure Nginx

```nginx
# /etc/nginx/sites-available/myapp
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
ln -s /etc/nginx/sites-available/myapp /etc/nginx/sites-enabled/
nginx -t          # test config
systemctl restart nginx
```

### Step 8: SSL with Let's Encrypt

```bash
apt install certbot python3-certbot-nginx
certbot --nginx -d yourdomain.com
```

Certbot updates your nginx config and auto-renews every 90 days.

---

## 3. Database Migrations

Before your app starts serving traffic, run any pending migrations:

```bash
# With Alembic (SQLAlchemy migration tool)
alembic upgrade head

# With Django
python manage.py migrate
```

In your deployment pipeline, migrations run before the new app version starts.

---

## 4. Health Checks

Always expose a `/health` endpoint — your platform uses it to know your app is up:

```python
@app.get("/health")
def health():
    return {"status": "ok"}
```

---

## 5. Watching Logs

```bash
# Systemd service logs
journalctl -u myapp -f

# Nginx access logs
tail -f /var/log/nginx/access.log

# Nginx error logs
tail -f /var/log/nginx/error.log
```

---

## Key Takeaways

- Managed platforms (Render, Railway) handle servers, SSL, and deploys automatically — good for starting out
- VPS gives full control: Ubuntu + Nginx + Gunicorn + systemd is the standard Python production stack
- Run migrations before switching traffic to the new version
- Always add a `/health` endpoint — platforms need it to confirm successful deployment
- SSL is free via Let's Encrypt; `certbot` automates everything
