# Architecture Patterns

## What You'll Learn
- MVC, MVVM, and how they separate UI from business logic
- Event-Driven Architecture and why Discord uses it
- Microservices vs Monolith — when to choose each
- Clean Architecture and the Dependency Rule
- CQRS: separating reads from writes
- A real case study: Discord's migration from monolith to services

---

## Explanation

Design patterns (Module 21-02 to 21-04) operate at the class level. Architecture patterns operate at the **system level** — they define how entire subsystems are organised, how they communicate, and how data flows.

The choice of architecture is one of the hardest decisions in software, because it is expensive to change later. The good news: the patterns below are not mutually exclusive. Real systems mix them.

---

## Key Concepts

### MVC — Model-View-Controller

**Traditional web architecture** (Django, Rails, Laravel, Spring MVC).

```
┌─────────────────────────────────────────────────────┐
│                    HTTP Request                      │
│                         │                           │
│                         ▼                           │
│              ┌─────────────────┐                    │
│              │   Controller    │  handles request   │
│              │ (views.py)      │  calls model       │
│              └────────┬────────┘  returns response  │
│                       │                             │
│              ┌────────▼────────┐                    │
│              │      Model      │  business logic    │
│              │ (models.py)     │  database access   │
│              └────────┬────────┘                    │
│                       │                             │
│              ┌────────▼────────┐                    │
│              │      View       │  renders HTML      │
│              │ (template.html) │  no business logic │
│              └─────────────────┘                    │
└─────────────────────────────────────────────────────┘
```

**Django example:**
```python
# Model — data structure and business rules
class Message(models.Model):
    content  = models.TextField(max_length=4000)
    author   = models.ForeignKey(User, on_delete=models.CASCADE)
    channel  = models.ForeignKey(Channel, on_delete=models.CASCADE)
    created  = models.DateTimeField(auto_now_add=True)

# Controller (Django calls this a "view")
def message_list(request, channel_id):
    channel  = get_object_or_404(Channel, id=channel_id)
    messages = Message.objects.filter(channel=channel).order_by('-created')[:50]
    return render(request, 'messages.html', {'messages': messages})

# View (template) — only renders, contains no Python logic
# messages.html:
#   {% for msg in messages %}
#     <p><strong>{{ msg.author }}</strong>: {{ msg.content }}</p>
#   {% endfor %}
```

**The rule:** the View should contain no business logic. "Should this message be shown?" is a Model/Controller decision. "How should this message look?" is a View decision.

---

### MVVM — Model-View-ViewModel

**Modern UI architecture** (WPF, SwiftUI, Jetpack Compose, React with hooks is similar).

```
┌────────────────────────────────────────────────────────┐
│                                                        │
│  ┌─────────┐    data binding    ┌──────────────────┐   │
│  │  View   │ ◄─────────────── │   ViewModel      │   │
│  │ (UI)    │ ──user events───▶ │ (transforms data │   │
│  └─────────┘                   │  for the View)   │   │
│                                └────────┬─────────┘   │
│                                         │              │
│                                ┌────────▼─────────┐   │
│                                │      Model       │   │
│                                │ (domain data,    │   │
│                                │  business rules) │   │
│                                └──────────────────┘   │
└────────────────────────────────────────────────────────┘
```

The **ViewModel** is the key difference from MVC. It:
1. Transforms raw Model data into a form ready for display (e.g., `"2024-01-15T10:30:00Z"` → `"10:30 AM"`)
2. Exposes bindable properties — the View automatically updates when ViewModel properties change
3. Handles UI commands from the View, delegates to the Model

**React is a flavour of MVVM:**
```javascript
// Model — the data (fetch from API, or in state management like Redux)
const [messages, setMessages] = useState([]);

// ViewModel — transforms and exposes data (custom hook)
function useChannelMessages(channelId) {
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchMessages(channelId).then(data => {
            // Transform: raw API → display format
            setMessages(data.map(m => ({
                ...m,
                timeDisplay: formatRelativeTime(m.created_at),
                authorInitial: m.author.username[0].toUpperCase(),
            })));
            setLoading(false);
        });
    }, [channelId]);

    return { messages, loading };
}

// View — just renders, no data fetching logic
function MessageList({ channelId }) {
    const { messages, loading } = useChannelMessages(channelId);  // ViewModel
    if (loading) return <Spinner />;
    return messages.map(m => <MessageCard key={m.id} message={m} />);
}
```

---

### Event-Driven Architecture

**Intent:** Producers emit events. Consumers subscribe to the events they care about. Producers and consumers are completely decoupled — they do not know about each other.

```
                    Message Broker (RabbitMQ / Kafka)
                    ┌──────────────────────────────┐
                    │                              │
 User sends         │  ┌─────────────────────┐    │
 a message          │  │  MESSAGE_CREATE      │    │
      │             │  │  event               │    │
      ▼             │  └──────┬──────┬──────┬─┘    │
 ┌─────────┐        │         │      │      │      │
 │ Gateway │──emit─▶│         │      │      │      │
 │ Service │        │         ▼      ▼      ▼      │
 └─────────┘        │  ┌──────────┐ ┌───────────┐  │
                    │  │Notif.Svc │ │Search Idx │  │
                    │  │(push/SMS)│ │(Elastic)  │  │
                    │  └──────────┘ └───────────┘  │
                    │         ▼                    │
                    │  ┌──────────┐                │
                    │  │Audit Log │                │
                    │  └──────────┘                │
                    └──────────────────────────────┘
```

**How Discord's backend works:**
When you send a message in Discord, the Gateway service receives it and emits a `MESSAGE_CREATE` event to the message broker. Multiple independent services consume that event:
- **Push Notification Service** — sends mobile push notifications to offline users who were mentioned
- **Search Indexer** — indexes the message in ElasticSearch so it appears in search
- **Audit Log Service** — records the action for server audit logs
- **Bot Dispatcher** — delivers the event to any bots watching the channel

None of these services know about each other. Adding a new consumer (e.g., a spam detection service) requires zero changes to existing services — you just subscribe to the event.

**Advantages:**
- Services are independently deployable
- A slow consumer (e.g., search indexer) doesn't slow down message delivery
- Services can be added or removed without changing producers

**Disadvantages:**
- Debugging is harder — the flow of a request spans multiple services and logs
- Eventual consistency — the search index may lag behind the database by a few seconds
- Message ordering guarantees require careful design (Kafka partitions preserve order per key)

---

### Microservices vs Monolith

```
MONOLITH                            MICROSERVICES
─────────────────────               ─────────────────────────────────────
┌─────────────────┐                 ┌──────────┐ ┌──────────┐ ┌────────┐
│   One Process   │                 │  Users   │ │Messages │ │Search  │
│  ┌───────────┐  │                 │  Service │ │ Service │ │Service │
│  │  Users    │  │                 └────┬─────┘ └────┬────┘ └───┬────┘
│  │ Messages  │  │                      │             │          │
│  │ Channels  │  │                      └─────────────┴──────────┘
│  │ Search    │  │                              API Gateway
│  └───────────┘  │
└─────────────────┘
```

| | Monolith | Microservices |
|--|---------|--------------|
| **Deployment** | One process | Many independent processes |
| **Complexity** | Low (start here) | High (networking, service discovery, distributed tracing) |
| **Scaling** | Scale everything together | Scale each service independently |
| **Team** | One team can own it | Multiple teams, each owns a service |
| **Latency** | In-process calls (fast) | Network calls (slower, can fail) |
| **Debugging** | One log file, one debugger | Distributed tracing (Jaeger, Zipkin) required |
| **Database** | Shared DB (easy joins) | Each service has its own DB (hard joins) |

**The practical advice: "Start as a monolith, extract services when you hit scaling pain."**

Building microservices from day one is the single most common premature optimisation mistake in backend development. A well-structured monolith (good module boundaries, DI, no circular dependencies) is trivial to split later — after you know which parts actually need independent scaling.

Companies that successfully used monolith → microservices:
- **Shopify** — still largely a Rails monolith, selectively extracted services
- **Stack Overflow** — famous for serving massive traffic with a relatively small number of servers and a monolith
- **Discord** — started as a monolith, began extracting services in 2017

---

### Clean Architecture (Uncle Bob)

**Core idea:** the further a layer is from the center, the more "implementation detail" it is. Dependencies must always point *inward*. The database is a detail. The web framework is a detail.

```
                    ┌─────────────────────────────────┐
                    │                                 │
                    │  ┌───────────────────────────┐  │
                    │  │                           │  │
                    │  │  ┌─────────────────────┐  │  │
                    │  │  │                     │  │  │
                    │  │  │  ┌───────────────┐  │  │  │
                    │  │  │  │   Entities    │  │  │  │
                    │  │  │  │ (Business     │  │  │  │
                    │  │  │  │  Rules)       │  │  │  │
                    │  │  │  └───────────────┘  │  │  │
                    │  │  │    Use Cases        │  │  │
                    │  │  │  (App Logic)        │  │  │
                    │  │  └─────────────────────┘  │  │
                    │  │   Interface Adapters       │  │
                    │  │  (Controllers, Presenters) │  │
                    │  └───────────────────────────┘  │
                    │   Frameworks & Drivers          │
                    │  (Django, PostgreSQL, React)    │
                    └─────────────────────────────────┘
                    ◄─────── Dependencies point IN ────────
```

**The Dependency Rule:** source code dependencies can only point inward. Nothing in an inner circle can know anything at all about something in an outer circle.

**Practical implication:** your `User` entity should not import from Django or SQLAlchemy. It should be a plain Python class. The database layer (outer ring) knows about `User`; `User` does not know about the database.

```python
# Clean Architecture example

# ENTITIES (innermost) — pure business rules, no imports from outer layers
class User:
    def __init__(self, username: str, email: str):
        if len(username) < 3:
            raise ValueError("Username too short")
        self.username = username
        self.email = email

# USE CASES — application logic, depends on entities and abstractions
class RegisterUserUseCase:
    def __init__(self, user_repo: "UserRepository", email_svc: "EmailService"):
        self._repo = user_repo
        self._email = email_svc

    def execute(self, username: str, email: str) -> User:
        user = User(username, email)   # entity — no ORM here
        self._repo.save(user)          # abstraction — not PostgreSQL
        self._email.send_welcome(email)
        return user

# INTERFACE ADAPTERS — convert between use case format and framework format
# (Django view, FastAPI route handler, etc.)

# FRAMEWORKS — outermost layer (SQLAlchemy model, FastAPI app, etc.)
```

---

### CQRS — Command Query Responsibility Segregation

**Core idea:** use a different model for reads than for writes.

```
Write side (Command)                Read side (Query)
─────────────────────               ──────────────────────
POST /messages                      GET /channels/abc/messages
      │                                     │
      ▼                                     ▼
Domain Model                        Read Model
(validates, enforces                (denormalised, optimised
 business rules)                     for display — no joins)
      │                                     ▲
      ▼                                     │
 Write DB                    Event/projection updates
 (normalised)                read model from write events
```

**Why split reads from writes?**

In a message app, writes are rare (one message at a time) but reads are extremely frequent (every user loading message history). The optimal data structure for writing (normalised database) is different from the optimal structure for reading (denormalised, pre-joined, possibly cached).

CQRS lets you scale the read side independently (read replicas, Redis cache) without touching the write path.

**Discord's message storage:** Discord stores messages in Cassandra (optimised for massive write throughput), and uses separate read models and caching layers for serving message history to clients.

---

### Case Study: Discord's Architecture Journey

**2015 — Launch as a monolith:**
Discord launched as a single Python/Elixir application. One process, one database, one deployment. This was the right choice — it let them move fast and validate the product.

**2017 — First pain points:**
- Message storage: 100 million messages stored, growing rapidly. Cassandra replaced PostgreSQL for messages because Cassandra scales writes horizontally.
- Real-time: Elixir (built on Erlang/OTP) handled millions of concurrent WebSocket connections far better than alternatives.

**2017–2020 — Selective service extraction:**
Discord extracted services as specific bottlenecks emerged, not wholesale:
- **Presence service** extracted — tracking who is online required its own scaling strategy (eventually moved to Rust for performance)
- **Message fanout** extracted — delivering a message to thousands of subscribers in a large server required dedicated infrastructure
- **Voice service** separated early — real-time audio has very different latency requirements from messaging

**2020–2023 — Rust for performance-critical paths:**
Discord rewrote their presence service from Go to Rust, reducing memory from ~6GB to ~900MB for the same load. Their blog post "Why Discord is switching from Go to Rust" is a landmark case study in systems performance.

**Key lesson:** Discord did not design microservices from day one. They extracted services surgically, driven by measured performance data. Each extraction was motivated by a specific, demonstrated scaling problem — not architectural purity.

**The architecture today (simplified):**
```
Client (app/browser)
        │  WebSocket / HTTP
        ▼
API Gateway (load balancer, TLS termination, rate limiting)
        │
        ├── Gateway Service (WebSocket connections, Elixir)
        │
        ├── REST API (Python/Rust)
        │
        └── Message Broker (events flow between services)
                │
                ├── Notification Service
                ├── Search Service (ElasticSearch)
                ├── Audit Log Service
                └── ... (dozens more)

Storage:
  Messages     → Cassandra (append-heavy, time-series)
  Users/Guilds → PostgreSQL (relational, strong consistency)
  Media        → Google Cloud Storage + CDN
  Cache        → Redis
```

---

## Try It

1. Sketch the MVC flow for "user sends a message in Discord": what is the Model, what is the Controller, what is the View?
2. Take any FastAPI route handler you wrote in Module 18. Refactor it into Clean Architecture layers: extract a use case class and a repository interface.
3. Draw an event-driven architecture for a simple e-commerce site. Events: `ORDER_PLACED`, `PAYMENT_CONFIRMED`, `SHIPMENT_DISPATCHED`. What services subscribe to each?
4. Read Discord's engineering blog post: "How Discord Stores Billions of Messages" and "Why Discord is switching from Go to Rust". What scaling problem triggered each technical decision?

---

## Summary

| Pattern | Best for |
|---------|----------|
| **MVC** | Traditional server-rendered web apps |
| **MVVM** | Native desktop/mobile UI with data binding |
| **Event-Driven** | Decoupled services, high-volume async processing |
| **Monolith** | Starting out, small teams, fast iteration |
| **Microservices** | Independent scaling, large teams, after monolith proved correct |
| **Clean Architecture** | Long-lived systems; keeps domain logic independent of frameworks |
| **CQRS** | Systems with very different read and write patterns |

Architecture is a trade-off, not a ranking. The "best" architecture is the simplest one that solves your current and near-future scaling problems.
