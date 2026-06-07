# Database Integration

## What You'll Learn
- SQLAlchemy ORM models and how they map to database tables
- Setting up the database engine, session factory, and Base
- The session dependency pattern with FastAPI's `Depends(get_db)`
- Basic CRUD operations with SQLAlchemy
- Relationships between tables (User has many Posts)
- Why connection pooling matters

---

## Explanation

### The Repository Pattern

The **repository pattern** separates your database access code from your business logic. In small apps we keep things simple — routes call the database directly. In larger apps you'd have a layer like:

```
Route Handler → Repository (database logic) → Database
```

The repository pattern makes testing easier: you can swap the real repository for a fake one in tests.

---

### SQLAlchemy Sessions

SQLAlchemy uses the concept of a **session** — a temporary workspace that:
1. Tracks changes you make to ORM objects
2. Batches them into a transaction
3. Writes them to the database when you call `db.commit()`

```python
# Add a new object — it's now "pending" in the session
db.add(new_user)

# Write the pending changes to the database in a transaction
db.commit()

# Reload the object from the database (to get server-assigned values)
db.refresh(new_user)

# Rollback if something went wrong
db.rollback()
```

**Always call `db.commit()` explicitly.** With `autocommit=False`, changes are never written until you commit.

---

### SQLAlchemy Queries

```python
# Get all users
users = db.query(User).all()

# Get first match (or None)
user = db.query(User).filter(User.email == "alice@example.com").first()

# Multiple filters
posts = db.query(Post).filter(
    Post.published == True,
    Post.author_id == 42,
).all()

# Ordering and pagination
recent_posts = (
    db.query(Post)
    .order_by(Post.created_at.desc())
    .offset(0)
    .limit(20)
    .all()
)

# Case-insensitive search
results = db.query(Post).filter(Post.title.ilike("%python%")).all()
```

---

### Dependency Injection with Depends(get_db)

FastAPI's dependency injection system manages the database session lifecycle:

```python
def get_db():
    db = SessionLocal()
    try:
        yield db        # Provide the session to the route
    finally:
        db.close()      # Always close, even if an exception occurred

@app.get("/users")
def list_users(db: Session = Depends(get_db)):
    # FastAPI creates the session, runs this function, then closes the session
    return db.query(User).all()
```

This ensures:
- Every request gets its own session (no shared state)
- Sessions are always closed (no connection leaks)
- Exceptions don't leave sessions open

---

### Relationships

SQLAlchemy can automatically join tables when you access a relationship:

```python
class User(Base):
    posts = relationship("Post", back_populates="author")

class Post(Base):
    author_id = Column(Integer, ForeignKey("users.id"))
    author = relationship("User", back_populates="posts")

# Now you can navigate relationships in Python:
user = db.query(User).first()
print(user.posts)          # List of Post objects — SQLAlchemy queries automatically!

post = db.query(Post).first()
print(post.author.name)    # The author's name — no manual JOIN needed
```

**Warning:** Be careful about N+1 queries. If you load 100 posts and access `post.author` for each, SQLAlchemy makes 101 queries. Use `.joinedload()` to fetch everything in one query.

---

### Why You Need Connection Pooling

Connecting to a database is expensive (TCP handshake, authentication, etc.). **Connection pooling** maintains a pool of open connections that are reused across requests.

SQLAlchemy manages a connection pool automatically:

```python
engine = create_engine(
    DATABASE_URL,
    pool_size=5,          # Keep 5 connections open permanently
    max_overflow=10,      # Allow up to 10 more during peak load
    pool_timeout=30,      # Wait max 30 seconds for a connection
    pool_recycle=1800,    # Recycle connections after 30 minutes
)
```

Without pooling, each request creates and destroys a database connection — 1000 requests per second would mean 1000 connects/disconnects per second, which would overwhelm your database.

---

### SQLite vs PostgreSQL

This lesson uses **SQLite** (no server needed, file-based) for simplicity.

For production, use **PostgreSQL**:

```python
# SQLite (development only)
DATABASE_URL = "sqlite:///./app.db"

# PostgreSQL (production)
DATABASE_URL = "postgresql://user:password@localhost:5432/mydb"
```

The SQLAlchemy code is mostly the same — just change the DATABASE_URL.

---

### Setting Up the Database

```bash
pip install sqlalchemy fastapi uvicorn pydantic[email]
uvicorn main:app --reload
```

On first run, `create_tables()` runs and creates the tables. You'll see `app.db` appear in the directory.

---

## Key Concepts

| Concept | Definition |
|---------|-----------|
| SQLAlchemy | Python ORM — maps Python classes to database tables |
| Engine | The connection to the database |
| Session | A workspace for database operations within a transaction |
| Base | Base class for all ORM models |
| Depends(get_db) | FastAPI dependency that provides a session per request |
| db.commit() | Write pending changes to the database |
| db.refresh() | Reload an object from the database |
| relationship() | ORM link between two tables |
| ForeignKey | Column that references another table's primary key |
| Connection Pool | A set of reusable database connections |

---

## Try It

1. Run the server and create a user via `POST /users`
2. Create a post for that user via `POST /users/1/posts`
3. List the user's posts via `GET /users/1/posts`
4. Open the `app.db` file with a SQLite viewer (DB Browser for SQLite is free)
5. Look at the actual SQL tables and data

---

## Summary

SQLAlchemy maps Python classes to database tables. The `get_db()` dependency provides a fresh session per request and always closes it afterward. Relationships let you navigate between tables without writing SQL. Always use `db.commit()` explicitly and `db.refresh()` after committing to reload server-generated values. Use connection pooling in production to avoid opening and closing connections on every request.
