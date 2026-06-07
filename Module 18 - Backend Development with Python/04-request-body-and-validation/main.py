"""
Module 18.04 — Request Body and Validation
Full FastAPI example using Pydantic models for validated request/response bodies.
"""

from fastapi import FastAPI, HTTPException, status
from datetime import datetime
from schemas import (
    CreateUserRequest,
    UserResponse,
    CreatePostRequest,
    PostResponse,
    PaginationParams,
)
import uvicorn

app = FastAPI(
    title="Validation Demo API",
    description="Demonstrates Pydantic request/response validation",
    version="1.0.0",
)

# ─── In-memory "database" ─────────────────────────────────────────────────────

users_db: dict[int, dict] = {}
posts_db: dict[int, dict] = {}
user_id_counter = 1
post_id_counter = 1


# ─── User Endpoints ───────────────────────────────────────────────────────────

@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: CreateUserRequest):
    """
    Create a new user.

    FastAPI automatically:
    1. Parses the JSON request body
    2. Validates it against CreateUserRequest (field lengths, email format, regex)
    3. Runs field validators (@field_validator)
    4. If validation fails → returns 422 with details
    5. If validation passes → calls this function with validated data

    The 'bad data never enters your business logic' principle in action.
    """
    global user_id_counter

    # Check for duplicate email (business logic validation)
    for user in users_db.values():
        if user["email"] == user_data.email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Email '{user_data.email}' is already registered",
            )

    # Check for duplicate username
    for user in users_db.values():
        if user["username"] == user_data.username:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Username '{user_data.username}' is already taken",
            )

    # At this point, data is already validated. We trust it.
    new_user = {
        "id": user_id_counter,
        "name": user_data.name,
        "email": user_data.email,
        "username": user_data.username,
        "age": user_data.age,
        "bio": user_data.bio,
        "created_at": datetime.utcnow(),
    }
    users_db[user_id_counter] = new_user
    user_id_counter += 1

    # UserResponse.model_validate() would be used with ORM objects.
    # Here we return the dict directly — FastAPI validates it matches UserResponse.
    return new_user


@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    """Get a user by ID."""
    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )
    return users_db[user_id]


# ─── Post Endpoints ───────────────────────────────────────────────────────────

@app.post("/users/{user_id}/posts", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(user_id: int, post_data: CreatePostRequest):
    """
    Create a post for a specific user.
    Demonstrates: path parameter + request body together.
    """
    global post_id_counter

    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )

    author = users_db[user_id]
    now = datetime.utcnow()

    new_post = {
        "id": post_id_counter,
        "title": post_data.title,
        "content": post_data.content,
        "tags": post_data.tags,
        "published": post_data.published,
        "author_id": user_id,
        "author_name": author["name"],
        "created_at": now,
        "updated_at": None,
    }
    posts_db[post_id_counter] = new_post
    post_id_counter += 1
    return new_post


@app.get("/posts", response_model=list[PostResponse])
async def list_posts(page: int = 1, page_size: int = 20):
    """
    List all posts with pagination.
    Query params are validated by FastAPI using their type annotations.
    """
    # Validate pagination params using Pydantic
    params = PaginationParams(page=page, page_size=page_size)

    all_posts = list(posts_db.values())
    start = params.offset
    end = start + params.page_size
    return all_posts[start:end]


# ─── Validation Error Demo ────────────────────────────────────────────────────

@app.get("/validation-demo")
async def validation_demo():
    """
    Shows what happens when you send bad data.
    Try POST /users with these bad request bodies to see the 422 responses:

    Missing required field:
    {"email": "alice@example.com", "age": 25, "username": "alice"}

    Invalid email:
    {"name": "Alice Smith", "email": "not-an-email", "age": 25, "username": "alice"}

    Age too low:
    {"name": "Alice Smith", "email": "alice@example.com", "age": 5, "username": "alice"}

    Invalid username (has special chars):
    {"name": "Alice Smith", "email": "alice@example.com", "age": 25, "username": "alice!"}

    Reserved username:
    {"name": "Alice Smith", "email": "alice@example.com", "age": 25, "username": "admin"}

    Name without space:
    {"name": "Alice", "email": "alice@example.com", "age": 25, "username": "alice"}
    """
    return {"message": "Check the docstring for examples"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)


# Exercise:
# 1. Add a PATCH /users/{id} endpoint that accepts an UpdateUserRequest schema
#    where all fields are Optional (partial update).
# 2. Add a field to CreateUserRequest: password (str, min_length=8) and
#    confirm_password (str). Add a model_validator that checks they match.
# 3. Add a search endpoint: GET /posts/search?q=keyword that finds posts
#    where the keyword appears in title or content.
# 4. Add a response schema that includes a 'links' object with pagination
#    URLs (next_page, previous_page, first_page, last_page).
