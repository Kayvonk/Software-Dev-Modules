"""
Module 18.05 — Database Integration
FastAPI app with SQLAlchemy database-backed user and post CRUD.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
import uvicorn

from database import get_db, create_tables
from models import User, Post

# ─── Pydantic Schemas ─────────────────────────────────────────────────────────

class CreateUserRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    name: str = Field(..., min_length=2, max_length=100)
    password: str = Field(..., min_length=8)


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    name: str
    bio: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True  # Allows reading from SQLAlchemy ORM objects


class CreatePostRequest(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    content: str = Field(..., min_length=10)
    published: bool = False


class PostResponse(BaseModel):
    id: int
    title: str
    content: str
    published: bool
    author_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─── App Setup ────────────────────────────────────────────────────────────────

app = FastAPI(title="Database-Backed API", version="1.0.0")


@app.on_event("startup")
def startup():
    """Create database tables on startup if they don't exist."""
    create_tables()


# ─── User Endpoints ───────────────────────────────────────────────────────────

@app.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: CreateUserRequest, db: Session = Depends(get_db)):
    """
    Create a new user.

    'db: Session = Depends(get_db)' is FastAPI's dependency injection.
    FastAPI calls get_db() and passes the result as 'db'.
    When the request finishes, FastAPI calls the cleanup code in get_db() (db.close()).
    """
    # Check for duplicate email
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    # Check for duplicate username
    existing = db.query(User).filter(User.username == user_data.username).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already taken",
        )

    # In a real app, hash the password before storing!
    # We'll cover password hashing in Module 18.06.
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        name=user_data.name,
        hashed_password=f"HASHED:{user_data.password}",  # Placeholder
    )
    db.add(new_user)        # Stage the insert
    db.commit()             # Write to the database
    db.refresh(new_user)    # Reload from DB (to get server-generated values like id, created_at)

    return new_user


@app.get("/users", response_model=list[UserResponse])
def list_users(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    """List users with pagination (offset-based)."""
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get a user by ID."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )
    return user


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """Delete a user and all their posts (cascade delete)."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()


# ─── Post Endpoints ───────────────────────────────────────────────────────────

@app.post("/users/{user_id}/posts", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(user_id: int, post_data: CreatePostRequest, db: Session = Depends(get_db)):
    """Create a post for a user."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    new_post = Post(
        title=post_data.title,
        content=post_data.content,
        published=post_data.published,
        author_id=user_id,
    )
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


@app.get("/posts", response_model=list[PostResponse])
def list_posts(published_only: bool = False, skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    """List posts. Optionally filter to only published posts."""
    query = db.query(Post)
    if published_only:
        query = query.filter(Post.published == True)
    return query.offset(skip).limit(limit).all()


@app.get("/users/{user_id}/posts", response_model=list[PostResponse])
def get_user_posts(user_id: int, db: Session = Depends(get_db)):
    """Get all posts by a specific user."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # SQLAlchemy loads the relationship automatically
    return user.posts


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)


# Exercise:
# 1. Add a PATCH /users/{id} endpoint that updates a user's bio.
# 2. Add a PATCH /posts/{id}/publish endpoint that sets a post's published=True.
# 3. Add a search endpoint: GET /posts?q=keyword that does a case-insensitive
#    search using .filter(Post.title.ilike(f"%{q}%")).
# 4. Add ordering to the list endpoints: GET /posts?order_by=created_at&desc=true
# 5. Look at the generated app.db file with DB Browser for SQLite (free tool).
#    You can see the actual SQL tables and data.
