# Routes and HTTP Methods

## What You'll Learn
- REST resource naming conventions
- What each HTTP method means (GET, POST, PUT, DELETE, PATCH)
- HTTP status codes and when to use each
- Path parameters and query parameters
- Idempotency and why it matters
- HTTPException for error responses

---

## Explanation

### REST Resource Naming

REST APIs are built around **resources** — the nouns of your application. Resources are always plural nouns.

```
/posts           ← the posts collection
/posts/42        ← a specific post
/users           ← the users collection
/users/7/posts   ← posts belonging to user 7
```

**Never use verbs in URLs:**

```
# Wrong — verbs in the URL
GET /getPosts
POST /createPost
DELETE /deletePost/42

# Right — nouns in the URL, verbs are HTTP methods
GET    /posts
POST   /posts
DELETE /posts/42
```

---

### HTTP Methods

Each HTTP method has a specific meaning that the entire web is built on:

| Method | Meaning | Example |
|--------|---------|---------|
| GET | Read a resource (no side effects) | `GET /posts/42` |
| POST | Create a new resource | `POST /posts` |
| PUT | Replace/update a resource | `PUT /posts/42` |
| PATCH | Partially update a resource | `PATCH /posts/42` |
| DELETE | Remove a resource | `DELETE /posts/42` |

#### Safe Methods
**GET** and **HEAD** are "safe" — they should never modify data. A safe request can be called any number of times with no side effects. This is why browsers can pre-fetch GET URLs.

#### Idempotent Methods
A method is **idempotent** if calling it multiple times gives the same result as calling it once.

- `GET /posts/42` — idempotent (reading the same post 10 times has the same result)
- `PUT /posts/42` with `{"title": "Updated"}` — idempotent (updating to the same value gives the same result)
- `DELETE /posts/42` — idempotent (deleting an already-deleted post has the same final state)
- `POST /posts` — **NOT** idempotent (calling it 10 times creates 10 posts!)

This matters for retry logic: if a network request fails, you can safely retry idempotent requests but NOT POST requests without special handling.

---

### HTTP Status Codes

Status codes tell the client what happened. They fall into ranges:

#### 2xx — Success
| Code | Name | When to use |
|------|------|-------------|
| 200 | OK | Standard success for GET, PUT, PATCH |
| 201 | Created | After successfully creating a resource (POST) |
| 204 | No Content | Success but nothing to return (DELETE) |

#### 4xx — Client Error (the request was bad)
| Code | Name | When to use |
|------|------|-------------|
| 400 | Bad Request | Malformed request, missing required fields |
| 401 | Unauthorized | Not authenticated (no token, invalid token) |
| 403 | Forbidden | Authenticated but not allowed to do this |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Resource already exists (duplicate email) |
| 422 | Unprocessable Entity | Validation failed (FastAPI uses this automatically) |
| 429 | Too Many Requests | Rate limited |

#### 5xx — Server Error (the server failed)
| Code | Name | When to use |
|------|------|-------------|
| 500 | Internal Server Error | Unhandled exception in your code |
| 502 | Bad Gateway | Your server couldn't reach an upstream service |
| 503 | Service Unavailable | Server overloaded or down for maintenance |

---

### Path Parameters vs Query Parameters

**Path parameters** are part of the URL path, used to identify a specific resource:
```
GET /posts/42
              ↑ path parameter: post_id = 42
```

**Query parameters** come after `?` and are used for filtering, sorting, pagination:
```
GET /posts?published_only=true&author=alice&limit=10
           ↑ query parameters
```

In FastAPI:
```python
# Path parameter — in the URL decorator and function signature
@app.get("/posts/{post_id}")
async def get_post(post_id: int):  # FastAPI auto-converts to int
    ...

# Query parameter — NOT in the URL decorator, just in the function signature
@app.get("/posts")
async def get_posts(published_only: bool = False, limit: int = 10):
    ...
```

---

### HTTPException

When something goes wrong, raise `HTTPException` to send an error response:

```python
from fastapi import HTTPException, status

raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Post not found",
)
```

FastAPI automatically converts this to:
```json
HTTP/1.1 404 Not Found
Content-Type: application/json

{
  "detail": "Post not found"
}
```

Use `status.HTTP_404_NOT_FOUND` instead of the magic number `404` — it's more readable and your IDE can autocomplete it.

---

### Testing Your API

With the server running, you can use curl to test:

```bash
# Get all posts
curl http://localhost:8000/posts

# Get a specific post
curl http://localhost:8000/posts/1

# Create a post
curl -X POST http://localhost:8000/posts \
  -H "Content-Type: application/json" \
  -d '{"title": "New Post", "content": "Content here", "author": "charlie"}'

# Update a post
curl -X PUT http://localhost:8000/posts/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title"}'

# Delete a post
curl -X DELETE http://localhost:8000/posts/1
```

Or just use `/docs` in your browser for an interactive UI.

---

## Key Concepts

| Concept | Definition |
|---------|-----------|
| Resource | A noun in your API — the "thing" being managed |
| Path parameter | A variable in the URL path (e.g., `/posts/{id}`) |
| Query parameter | A filter/option after `?` in the URL |
| Idempotent | Calling multiple times gives the same result |
| HTTPException | FastAPI class for returning HTTP error responses |
| 201 Created | Status code for successfully creating a resource |
| 204 No Content | Status code for success with nothing to return |
| 404 Not Found | Status code when a resource doesn't exist |
| 422 Unprocessable | Status code when validation fails |

---

## Try It

1. Run the server and open `/docs`
2. Create a post using the POST /posts endpoint in the UI
3. Try to GET `/posts/999` — observe the 404 response
4. Send a POST with invalid data (empty title) — observe the 422 validation error
5. Delete a post and then try to GET it — confirm you get 404

---

## Summary

REST APIs map HTTP methods to CRUD operations on resources (nouns, plural). GET is safe and idempotent. POST is neither. PUT and DELETE are idempotent. Status codes communicate what happened — 2xx is success, 4xx is client error, 5xx is server error. Use HTTPException to return error responses. Path parameters identify specific resources; query parameters filter collections.
