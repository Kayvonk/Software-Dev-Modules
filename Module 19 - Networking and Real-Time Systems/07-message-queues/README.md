# Message Queues

## What You'll Learn
- Why message queues exist and the problems they solve
- The difference between pub/sub, point-to-point, and work queues
- How to use Redis as a simple queue
- RabbitMQ concepts: exchanges, queues, bindings, routing keys, acknowledgements
- Where Discord-like applications use queues in production
- Python libraries for working with queues

---

## Explanation

### Why Queues Exist

Imagine your chat server needs to do several things when a user sends a message:
1. Store the message in the database (fast — a few ms)
2. Send email notifications to offline users (slow — depends on email provider)
3. Update the full-text search index (slow — may require re-indexing)
4. Send push notifications to mobile apps (slow — third-party API call)
5. Check the message for content policy violations (slow — ML model inference)

If you do all of this synchronously — in the same request handler — the user waits 2+ seconds for their message to "send." That is unacceptable for real-time chat.

**The solution: a queue.**

```
User sends message
       |
       v
+------+-------+
| Chat Server  |
+------+-------+
       |
       | Store message (fast, do synchronously)
       |
       | Put job in queue (very fast, a few microseconds)
       |
       v
+------+-------+                  +------------------+
|    Queue     |<---- Workers --->| Email Sender     |
|  (Redis or   |                  | Search Indexer   |
|  RabbitMQ)   |                  | Push Notifier    |
+--------------+                  | Content Modrator |
```

The chat server puts a small job description in the queue and immediately returns a response to the user. Worker processes pick up jobs from the queue and process them at their own pace. The user is not blocked.

---

### Benefits of Queues

**Decoupling** — the chat server doesn't know or care about the email system. If the email service goes down, messages still arrive in the queue and get processed when it comes back up.

**Load spikes** — if 100,000 users send messages at once, the queue absorbs the burst. Workers process at their maximum rate without being overwhelmed. Without a queue, 100,000 simultaneous email sends would crash the email service.

**Guaranteed delivery** — messages sit in the queue until a worker successfully processes them. If the worker crashes mid-processing, the message goes back to the queue.

**Retry failed jobs** — if sending an email fails (network error), the job stays in the queue and gets retried automatically (with backoff).

**Visibility into work** — queue length tells you how backed up your system is. 10,000 pending notifications = something is wrong.

---

### Queue Patterns

#### 1. Work Queue (Point-to-Point)

One producer adds jobs. Multiple workers compete to process each job — each job is processed by exactly one worker.

```
Producer  -->  [job1, job2, job3, job4]  --> Worker A processes job1
                                          --> Worker B processes job2
                                          --> Worker A processes job3
                                          --> Worker B processes job4
```

Use case: sending emails, processing images, running background jobs. You can scale by adding more workers.

#### 2. Pub/Sub (Publish/Subscribe)

One publisher sends a message. Multiple subscribers each get a copy.

```
Publisher --> message --> Subscriber A gets a copy
                     --> Subscriber B gets a copy
                     --> Subscriber C gets a copy
```

Use case: broadcasting events. When a user updates their profile, publish a `profile_updated` event. All services that care (notification service, search indexer, analytics) subscribe and each get a copy.

#### 3. Topic-Based Routing

Messages have a routing key. Queues subscribe to patterns of routing keys.

```
Publisher sends:
  routing_key="user.created"   --> User Welcome Email queue
  routing_key="user.deleted"   --> Account Cleanup queue
  routing_key="message.sent"   --> Notification queue + Search Index queue
  routing_key="payment.failed" --> Finance Alert queue
```

This lets you route different event types to different workers using one exchange.

---

### Redis as a Simple Queue

Redis is primarily a cache and data structure store, but its list data type works perfectly as a queue.

**Commands:**
```bash
# Producer: push a job to the left end of a list
LPUSH jobs '{"task": "send_email", "to": "alice@example.com", "subject": "..."}'

# Consumer: blocking pop from the right end (waits until a job appears)
BRPOP jobs 0    # 0 = wait forever
```

BRPOP is **blocking** — it holds the connection open and returns immediately when a job arrives. This is more efficient than polling (constantly asking "is there a job?").

```
jobs list: [job1, job2, job3]
  LPUSH adds to LEFT
  BRPOP removes from RIGHT
  → FIFO order (first in, first out)
```

**Python example with Redis:**
```python
import redis
import json

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

# Producer: add a job
def enqueue_email(to: str, subject: str, body: str):
    job = json.dumps({"task": "send_email", "to": to, "subject": subject, "body": body})
    r.lpush("email_jobs", job)
    print(f"Queued email to {to}")

# Worker: process jobs forever
def worker():
    print("Worker started, waiting for jobs...")
    while True:
        # brpop blocks until a job arrives — no CPU spin
        result = r.brpop("email_jobs", timeout=0)
        if result:
            queue_name, job_data = result
            job = json.loads(job_data)
            print(f"Processing: send email to {job['to']}")
            send_email(job['to'], job['subject'], job['body'])

enqueue_email("alice@example.com", "Welcome!", "Welcome to our app!")
```

**Limitation:** Redis is not a dedicated message broker. It does not have built-in acknowledgements, dead letter queues, or routing. If the worker crashes while processing a job, the job is lost. For reliability, use RabbitMQ or Celery with Redis as the backend.

---

### RabbitMQ Concepts

RabbitMQ is a dedicated message broker. It adds reliability and routing that Redis doesn't have natively.

```
                    RabbitMQ
+----------+     +-----------+     +---------+
| Producer |---->| Exchange  |---->|  Queue  |---> Worker
+----------+     +-----------+     +---------+
                       |           +---------+
                       +---------->|  Queue  |---> Worker
                                   +---------+
```

**Exchange types:**

| Type    | Behavior                                                          |
|---------|-------------------------------------------------------------------|
| direct  | Route to queue with exact routing key match                       |
| fanout  | Route to ALL bound queues (ignore routing key) — pub/sub         |
| topic   | Route by routing key pattern (`user.*`, `#.error`)                |
| headers | Route by message headers (rarely used)                            |

**Queues** hold messages until consumed. They can be:
- **Durable**: survive a RabbitMQ restart (stored to disk)
- **Exclusive**: only accessible by one connection
- **Auto-delete**: deleted when the last consumer disconnects

**Acknowledgements (acks):**
When a worker receives a job, it does NOT immediately disappear from the queue. The worker must send an acknowledgement after successful processing. If the worker crashes before acking, RabbitMQ requeues the message for another worker.

```
Worker receives message
       |
       | [processes the job]
       |
       +-- SUCCESS: channel.basic_ack(delivery_tag)  --> message deleted from queue
       +-- FAILURE: channel.basic_nack(requeue=True) --> message returned to queue
       +-- CRASH:   (no ack sent)                    --> RabbitMQ requeues after timeout
```

This guarantees that every job is processed at least once, even if workers crash.

---

### Where a Discord-Like App Uses Queues

When a user sends a message, the chat server immediately stores it and broadcasts it via WebSocket. Everything else goes to queues:

```
Message sent
     |
     +-- WebSocket broadcast (synchronous — must be instant)
     |
     +-- Queue: email_notifications
     |         Worker: find offline users who have notifications enabled,
     |                 send them an email digest
     |
     +-- Queue: push_notifications
     |         Worker: send mobile push notifications via APNs/FCM
     |
     +-- Queue: search_index
     |         Worker: add message text to Elasticsearch for search
     |
     +-- Queue: content_moderation
     |         Worker: run message through ML classifier for spam/abuse
     |
     +-- Queue: analytics
               Worker: record event in data warehouse for reporting
```

None of these block the user. They happen asynchronously in the background.

When a user uploads an image:
```
Image upload received
     |
     +-- Store raw file in object storage (S3/GCS)
     |
     +-- Queue: image_processing
               Worker 1: generate thumbnails (small/medium/large)
               Worker 2: run NSFW classifier
               Worker 3: extract metadata (dimensions, format)
               Worker 4: optimize/compress the file
```

---

### Python Libraries

**Celery** — the most popular Python task queue. Supports Redis and RabbitMQ as brokers. Has scheduling, retries, priorities, and a monitoring dashboard (Flower).

```python
# tasks.py
from celery import Celery

app = Celery('tasks', broker='redis://localhost:6379/0')

@app.task(bind=True, max_retries=3)
def send_email(self, to: str, subject: str, body: str):
    try:
        # ... call email API ...
        pass
    except EmailServiceError as exc:
        # Retry in 60 seconds if it fails
        raise self.retry(exc=exc, countdown=60)

# Enqueue a task (from anywhere in your app)
send_email.delay("alice@example.com", "Welcome!", "...")

# Run a worker
# celery -A tasks worker --loglevel=info
```

**RQ (Redis Queue)** — simpler than Celery, Redis-only, good for smaller projects.

```python
from rq import Queue
import redis

q = Queue(connection=redis.Redis())

# Enqueue
job = q.enqueue(send_email, "alice@example.com", "Welcome!")

# Worker: rq worker (run from command line)
```

**Kombu** — the messaging library that Celery uses internally. Use it directly if you need fine-grained control over RabbitMQ routing.

---

## Key Concepts

```
Work queue:   each job processed by exactly ONE worker (load distribution)
Pub/sub:      each message delivered to ALL subscribers (event broadcasting)
Topic:        routing key patterns route to specific queues

Redis queue:
  LPUSH list job   -- add job to the queue
  BRPOP list 0     -- blocking pop (waits for a job)

RabbitMQ:
  Exchange  → routes messages to queues based on type + routing key
  Queue     → holds messages until consumed
  ACK       → worker confirms successful processing
  NACK      → worker rejects (message returns to queue)

Celery:
  @app.task           -- define a background task
  task.delay(args)    -- enqueue the task
  celery worker       -- start processing
```

---

## Try It

```bash
# Start Redis (if installed)
redis-server

# Test Redis as a queue manually
redis-cli

# In redis-cli:
LPUSH jobs '{"task":"test","value":1}'
LPUSH jobs '{"task":"test","value":2}'
BRPOP jobs 0   # pops and returns the first job

# Install Celery + Redis
pip install celery redis

# Run a Celery worker
celery -A tasks worker --loglevel=info

# Monitor tasks (install flower first: pip install flower)
celery -A tasks flower
# Open http://localhost:5555
```

---

## Summary

Message queues are the infrastructure that lets real-time systems do heavy work in the background without slowing down user-facing operations. The chat server broadcasts instantly because notification emails, search indexing, and content moderation happen asynchronously in workers.

The three patterns — work queues, pub/sub, and topic routing — cover almost every use case. Redis is a good starting point for simple queuing. RabbitMQ or Celery with Redis is the right choice for production systems where reliability and guaranteed delivery matter.
