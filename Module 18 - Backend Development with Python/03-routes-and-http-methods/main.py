"""
Module 18.03 — Routes and HTTP Methods
Full CRUD implementation for a 'posts' resource using an in-memory list.
Demonstrates: HTTP methods, status codes, HTTPException, path parameters.
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import Optional
import uvicorn

app = FastAPI(title="Posts API", version="1.0.0")

# ─── Data Model ──────────────────────────────────────────────────────────────
# In a real app this would be a database. For now, a simple list in memory.
# NOTE: This data resets every time the server restarts.

class Post(BaseModel):
    """The shape of a post object (both for requests and responses)."""
    id: int
    title: str
    content: str
    author: str
    published: bool = False


class CreatePostRequest(BaseModel):
    """Shape of the request body when creating a post. No 'id' — we assign that."""
    title: str
    content: str
    author: str
    published: bool = False


class UpdatePostRequest(BaseModel):
    """Shape of the request body when updating a post. All fields optional."""
    title: Optional[str] = None
    content: Optional[str] = None
    author: Optional[str] = None
    published: Optional[bool] = None


# In-memory "database" — a list of Post objects
posts_db: list[Post] = [
    Post(id=1, title="Hello World", content="My first post!", author="alice", published=True),
    Post(id=2, title="FastAPI is Great", content="I love type hints.", author="bob", published=True),
    Post(id=3, title="Draft Post", content="Work in progress...", author="alice", published=False),
]

# Counter for generating IDs (like an auto-increment primary key)
next_id = 4


# ─── Helper ──────────────────────────────────────────────────────────────────

def find_post(post_id: int) -> Post:
    """Find a post by ID, raising 404 if not found."""
    for post in posts_db:
        if post.id == post_id:
            return post
    # HTTPException sends an HTTP error response to the client.
    # 'detail' is the error message included in the JSON response body.
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Post with id {post_id} not found",
    )


# ─── Routes ──────────────────────────────────────────────────────────────────

# GET /posts — List all posts
# HTTP GET is safe (no side effects) and idempotent (same result every call).
@app.get("/posts", response_model=list[Post])
async def get_posts(published_only: bool = False):
    """
    List all posts.
    Optionally filter to only published posts using ?published_only=true
    """
    if published_only:
        return [p for p in posts_db if p.published]
    return posts_db


# GET /posts/{id} — Get a single post by ID
# {id} is a path parameter — FastAPI extracts it from the URL and passes it as an argument.
@app.get("/posts/{post_id}", response_model=Post)
async def get_post(post_id: int):
    """Get a single post by its ID. Returns 404 if not found."""
    return find_post(post_id)


# POST /posts — Create a new post
# Returns HTTP 201 Created (not 200) to indicate a resource was created.
@app.post("/posts", response_model=Post, status_code=status.HTTP_201_CREATED)
async def create_post(post_data: CreatePostRequest):
    """
    Create a new post.
    The request body must be JSON matching the CreatePostRequest schema.
    Returns the newly created post with its assigned ID.
    """
    global next_id

    new_post = Post(
        id=next_id,
        title=post_data.title,
        content=post_data.content,
        author=post_data.author,
        published=post_data.published,
    )
    posts_db.append(new_post)
    next_id += 1
    return new_post


# PUT /posts/{id} — Update a post (full or partial replacement)
# PUT is idempotent: calling it twice with the same data gives the same result.
@app.put("/posts/{post_id}", response_model=Post)
async def update_post(post_id: int, update_data: UpdatePostRequest):
    """
    Update an existing post.
    Only the fields you provide will be changed. Fields not included stay the same.
    Returns 404 if the post doesn't exist.
    """
    post = find_post(post_id)
    index = posts_db.index(post)

    # Update only the fields that were actually provided
    if update_data.title is not None:
        post.title = update_data.title
    if update_data.content is not None:
        post.content = update_data.content
    if update_data.author is not None:
        post.author = update_data.author
    if update_data.published is not None:
        post.published = update_data.published

    posts_db[index] = post
    return post


# DELETE /posts/{id} — Delete a post
# Returns HTTP 204 No Content — success, but no body to return.
@app.delete("/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(post_id: int):
    """
    Delete a post by ID.
    Returns 204 No Content on success, 404 if the post doesn't exist.
    """
    post = find_post(post_id)
    posts_db.remove(post)
    # Return None — FastAPI sends 204 No Content automatically


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)


# Exercise:
# 1. Add GET /posts/author/{author_name} that returns all posts by a specific author.
# 2. Add a PATCH /posts/{id}/publish endpoint that sets published=True without
#    needing a full request body.
# 3. Add validation: post titles must be at least 3 characters long. Return 422 if not.
#    Hint: use Pydantic field validators in CreatePostRequest.
# 4. Add GET /posts/search?q=keyword that returns posts where the keyword appears
#    in the title or content (case-insensitive).
# 5. What happens if you try to DELETE /posts/999 (an ID that doesn't exist)?
#    What HTTP status code do you get?
