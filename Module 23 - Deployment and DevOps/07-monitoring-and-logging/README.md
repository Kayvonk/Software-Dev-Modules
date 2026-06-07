# Lesson 07 — Monitoring and Logging

## What You'll Learn
How to add structured logging to your application, how to track errors in production, and how to know when your app is having problems before your users tell you.

---

## 1. Why Monitoring Matters

Without monitoring:
- You learn about outages from angry users
- You can't diagnose why something failed ("the logs say nothing")
- Performance degrades silently over weeks

With monitoring:
- You get paged before users notice
- Error traces show you exactly where the bug is
- Dashboards show trends before they become crises

---

## 2. Structured Logging

Standard `print()` is unstructured — you can't search or filter it.

**Structured logging** emits JSON that monitoring systems can index and query.

```python
import logging
import json
import sys

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
            "timestamp": self.formatTime(record),
        }
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_data)

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JSONFormatter())

logger = logging.getLogger("myapp")
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# Usage
logger.info("User logged in", extra={"user_id": 123})
logger.warning("Rate limit approaching", extra={"requests_per_minute": 95})
logger.error("Database query failed", exc_info=True)
```

Output (parseable by Datadog, Loki, CloudWatch):
```json
{"level": "INFO", "message": "User logged in", "logger": "myapp", "timestamp": "2024-01-15 10:23:45"}
{"level": "WARNING", "message": "Rate limit approaching", "logger": "myapp", "timestamp": "2024-01-15 10:23:46"}
```

---

## 3. Log Levels

| Level | Use For |
|-------|---------|
| `DEBUG` | Development only — detailed execution trace |
| `INFO` | Normal events (user logged in, request processed) |
| `WARNING` | Unexpected situation that didn't cause failure |
| `ERROR` | Failure that affected the user but didn't crash the app |
| `CRITICAL` | App is about to go down |

In production: set level to `WARNING` or `INFO`. Never `DEBUG` (too noisy).

---

## 4. Request Logging in FastAPI

Log every HTTP request automatically with middleware:

```python
import time
import logging
from fastapi import FastAPI, Request

logger = logging.getLogger("myapp.requests")
app = FastAPI()

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration_ms = (time.time() - start) * 1000

    logger.info(
        f"{request.method} {request.url.path} "
        f"→ {response.status_code} ({duration_ms:.1f}ms)"
    )
    return response
```

---

## 5. Error Tracking with Sentry

Sentry captures exceptions, shows stack traces, groups duplicates, and alerts you.

```bash
pip install sentry-sdk[fastapi]
```

```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="https://your-key@sentry.io/your-project",
    integrations=[FastApiIntegration()],
    environment="production",
    traces_sample_rate=0.1,  # trace 10% of requests for performance monitoring
)
```

Free tier at sentry.io is enough for small apps. Every unhandled exception is captured, including the full stack trace and request context.

---

## 6. Health Check Endpoint

Deployment platforms and load balancers use `/health` to know your app is alive:

```python
import psutil
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health():
    return {
        "status": "ok",
        "version": "1.2.3",
        "cpu_percent": psutil.cpu_percent(),
        "memory_percent": psutil.virtual_memory().percent,
    }
```

A deeper health check also tests the database:

```python
@app.get("/health/detailed")
async def health_detailed(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception as e:
        db_status = f"error: {e}"

    return {
        "status": "ok" if db_status == "ok" else "degraded",
        "database": db_status,
    }
```

---

## 7. Metrics

For larger apps, expose metrics that dashboards can scrape:

```bash
pip install prometheus-client
```

```python
from prometheus_client import Counter, Histogram, make_asgi_app
from fastapi import FastAPI

REQUEST_COUNT = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"])
REQUEST_DURATION = Histogram("http_request_duration_seconds", "Request duration")

# Expose /metrics endpoint for Prometheus
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)
```

Prometheus scrapes `/metrics` → Grafana displays dashboards → alerts fire on anomalies.

---

## 8. Run the Example

```bash
pip install fastapi uvicorn python-dotenv psutil
python main.py
```

Watch structured logs appear as you make requests.

---

## Key Takeaways

- Structured (JSON) logging lets monitoring systems search, filter, and alert on log data
- Use log levels correctly — `DEBUG` in development, `INFO`/`WARNING` in production
- Log every HTTP request with method, path, status code, and duration
- Use Sentry for error tracking in production — free tier covers most small apps
- A `/health` endpoint is required by every deployment platform and load balancer
- Metrics (Prometheus + Grafana) give you dashboards and alerts for production systems
