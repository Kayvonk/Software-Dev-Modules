"""
Module 18.05 — SQLAlchemy ORM Models
Defines the database tables as Python classes.
Each class maps to a table; each attribute maps to a column.
"""

from sqlalchemy import Column, Integer, String, Boolean, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship, Mapped
from datetime import datetime
from database import Base


class User(Base):
    """
    Maps to the 'users' table.
    Represents a user account in the application.
    """
    __tablename__ = "users"

    # Primary key — auto-incremented integer
    id = Column(Integer, primary_key=True, index=True)

    # String columns with max length
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)

    # Hashed password — we NEVER store plain text passwords
    hashed_password = Column(String(255), nullable=False)

    name = Column(String(100), nullable=False)
    bio = Column(Text, nullable=True)

    # Boolean column with a default value
    is_active = Column(Boolean, default=True, nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)

    # Timestamps — server_default means the database sets the value automatically
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ─── Relationship ─────────────────────────────────────────────────────────
    # This tells SQLAlchemy that a User has many Posts.
    # 'back_populates' links this to the Post.author relationship.
    # 'cascade="all, delete-orphan"' means: if we delete a user, delete their posts too.
    posts = relationship("Post", back_populates="author", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"


class Post(Base):
    """
    Maps to the 'posts' table.
    Represents a blog post or message.
    """
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    published = Column(Boolean, default=False, nullable=False)

    # Index on published helps with the common query: "get all published posts"
    # Index on created_at helps with "get latest posts"
    created_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # ─── Foreign Key ──────────────────────────────────────────────────────────
    # This column holds the ID of the user who wrote this post.
    # ForeignKey("users.id") enforces referential integrity at the database level.
    # If you try to insert a post with an author_id that doesn't exist, the DB rejects it.
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # ─── Relationship ─────────────────────────────────────────────────────────
    # SQLAlchemy can automatically join to the User table when you access post.author.
    # No SQL needed — just post.author.username
    author = relationship("User", back_populates="posts")

    def __repr__(self) -> str:
        return f"<Post id={self.id} title={self.title!r}>"
