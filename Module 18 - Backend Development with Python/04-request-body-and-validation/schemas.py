"""
Module 18.04 — Pydantic Schemas
Request and response models for the API.
Pydantic validates all data at the boundary — bad data never enters your business logic.
"""

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator, computed_field
from typing import Optional
from datetime import datetime
import re


# ─── User Schemas ─────────────────────────────────────────────────────────────

class CreateUserRequest(BaseModel):
    """
    Schema for creating a new user.
    Pydantic validates all fields automatically before your handler runs.
    If validation fails, FastAPI returns 422 with a clear error message.
    """

    # str with min/max length constraints
    name: str = Field(
        ...,                          # ... means required (no default)
        min_length=2,
        max_length=50,
        description="The user's full name",
        examples=["Alice Smith"],
    )

    # EmailStr validates that the value is a valid email address format.
    # Requires: pip install pydantic[email]
    email: EmailStr = Field(
        ...,
        description="Must be a valid email address",
        examples=["alice@example.com"],
    )

    # int with minimum and maximum value constraints
    age: int = Field(
        ...,
        ge=13,     # ge = greater than or equal to (minimum age 13)
        le=120,    # le = less than or equal to (maximum age 120)
        description="User's age (must be 13 or older)",
    )

    # Optional field — defaults to None if not provided
    bio: Optional[str] = Field(
        default=None,
        max_length=500,
        description="Optional user biography",
    )

    # A field with a regex pattern validator
    username: str = Field(
        ...,
        min_length=3,
        max_length=20,
        pattern=r'^[a-zA-Z0-9_]+$',   # Only letters, numbers, underscores
        description="Username: letters, numbers, and underscores only",
        examples=["alice_123"],
    )

    # Custom field validator — runs after the built-in type check
    @field_validator('name')
    @classmethod
    def name_must_contain_space(cls, v: str) -> str:
        """Validate that the name contains at least a first and last name."""
        if ' ' not in v.strip():
            raise ValueError('Full name must contain at least a first and last name')
        return v.strip()

    @field_validator('username')
    @classmethod
    def username_not_reserved(cls, v: str) -> str:
        """Reject reserved usernames."""
        reserved = {'admin', 'root', 'system', 'moderator', 'staff'}
        if v.lower() in reserved:
            raise ValueError(f"'{v}' is a reserved username")
        return v.lower()  # Normalize to lowercase


class UserResponse(BaseModel):
    """
    Schema for the user data returned in API responses.
    Note: no password field! We never return passwords in responses.
    """
    id: int
    name: str
    email: str
    username: str
    age: int
    bio: Optional[str]
    created_at: datetime

    # Computed field — derived from other fields, not stored in the database
    @computed_field
    @property
    def is_adult(self) -> bool:
        """True if the user is 18 or older."""
        return self.age >= 18

    class Config:
        # This allows Pydantic to read data from ORM objects (SQLAlchemy models)
        from_attributes = True


# ─── Post Schemas ─────────────────────────────────────────────────────────────

class CreatePostRequest(BaseModel):
    """Schema for creating a new post."""

    title: str = Field(
        ...,
        min_length=5,
        max_length=200,
        description="Post title",
        examples=["My First Post About Python"],
    )

    content: str = Field(
        ...,
        min_length=10,
        max_length=10_000,
        description="Post content (Markdown supported)",
    )

    # Optional list of tags — defaults to empty list
    tags: list[str] = Field(
        default_factory=list,    # Use factory so each instance gets its own list
        max_length=10,           # Maximum 10 tags
        description="List of tags",
    )

    published: bool = Field(
        default=False,
        description="Whether the post is publicly visible",
    )

    # Multi-field validator — can check relationships between fields
    @model_validator(mode='after')
    def check_published_has_content(self) -> 'CreatePostRequest':
        """Published posts must have meaningful content."""
        if self.published and len(self.content) < 50:
            raise ValueError("Published posts must have at least 50 characters of content")
        return self

    @field_validator('tags')
    @classmethod
    def validate_tags(cls, tags: list[str]) -> list[str]:
        """Normalize tags: lowercase, strip whitespace, remove duplicates."""
        normalized = list({tag.strip().lower() for tag in tags if tag.strip()})
        # Validate individual tag format
        for tag in normalized:
            if not re.match(r'^[a-z0-9-]+$', tag):
                raise ValueError(f"Tag '{tag}' may only contain lowercase letters, numbers, and hyphens")
        return sorted(normalized)  # Sort for consistency


class PostResponse(BaseModel):
    """Schema for post data returned in API responses."""
    id: int
    title: str
    content: str
    tags: list[str]
    published: bool
    author_id: int
    author_name: str
    created_at: datetime
    updated_at: Optional[datetime]

    @computed_field
    @property
    def preview(self) -> str:
        """First 150 characters of content as a preview snippet."""
        if len(self.content) <= 150:
            return self.content
        return self.content[:147] + "..."

    @computed_field
    @property
    def read_time_minutes(self) -> int:
        """Estimated reading time (average 200 words per minute)."""
        word_count = len(self.content.split())
        return max(1, round(word_count / 200))

    class Config:
        from_attributes = True


# ─── Pagination Schema ────────────────────────────────────────────────────────

class PaginationParams(BaseModel):
    """Reusable pagination parameters."""
    page: int = Field(default=1, ge=1, description="Page number (1-indexed)")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page (max 100)")

    @computed_field
    @property
    def offset(self) -> int:
        """Database offset for this page."""
        return (self.page - 1) * self.page_size


class PaginatedResponse(BaseModel):
    """Generic paginated response wrapper."""
    items: list           # The actual data (typed more specifically in real usage)
    total: int            # Total items across all pages
    page: int
    page_size: int
    total_pages: int

    @computed_field
    @property
    def has_next(self) -> bool:
        return self.page < self.total_pages

    @computed_field
    @property
    def has_previous(self) -> bool:
        return self.page > 1
