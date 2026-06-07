# Request Body and Validation

## What You'll Learn
- Pydantic BaseModel for typed request and response schemas
- Field validators: min_length, max_length, ge, le, pattern
- Optional fields and default values
- Custom field validators with @field_validator
- Multi-field validation with @model_validator
- Computed fields with @computed_field
- How FastAPI returns 422 errors on invalid input

---

## Explanation

### The Core Principle: Validate at the Boundary

The most important rule in backend development:

> **Bad data must never enter your business logic.**

Pydantic is FastAPI's validation engine. Every request body is parsed and validated by Pydantic **before** your handler function runs. If the data is invalid, FastAPI returns HTTP 422 Unprocessable Entity automatically — your code is never called.

```python
# Without validation (dangerous!)
@app.post("/users")
async def create_user(request: Request):
    body = await request.json()
    age = body.get("age")        # Could be None, a string, negative...
    name = body.get("name")      # Could be empty, too long, None...
    # Your code has to handle all these cases manually

# With Pydantic (safe!)
class CreateUserRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    age: int = Field(..., ge=13, le=120)

@app.post("/users")
async def create_user(user_data: CreateUserRequest):
    # If we get here, name is a str (2-50 chars) and age is an int (13-120)
    # Guaranteed. No need to check.
```

---

### Field Constraints

```python
from pydantic import BaseModel, Field, EmailStr

class UserSchema(BaseModel):
    # String length constraints
    name: str = Field(..., min_length=2, max_length=50)

    # Email validation (requires pip install pydantic[email])
    email: EmailStr

    # Numeric range constraints
    age: int = Field(..., ge=13, le=120)   # ge=>=, le=<=, gt=>, lt=<

    # Regex pattern
    username: str = Field(..., pattern=r'^[a-zA-Z0-9_]+$')

    # Optional field with a default
    bio: Optional[str] = Field(default=None, max_length=500)

    # List with length constraint
    tags: list[str] = Field(default_factory=list, max_length=10)
```

| Constraint | Meaning | Example |
|-----------|---------|---------|
| `min_length` | Minimum string length | `min_length=3` |
| `max_length` | Maximum string length | `max_length=100` |
| `ge` | Greater than or equal (≥) | `ge=0` (non-negative) |
| `le` | Less than or equal (≤) | `le=100` |
| `gt` | Greater than (>) | `gt=0` (strictly positive) |
| `lt` | Less than (<) | `lt=1000` |
| `pattern` | Regex pattern | `pattern=r'^\d{5}$'` |

---

### Custom Validators

Use `@field_validator` for custom validation logic on a single field:

```python
from pydantic import field_validator

class UserSchema(BaseModel):
    username: str

    @field_validator('username')
    @classmethod
    def username_not_reserved(cls, v: str) -> str:
        # v is the value AFTER type coercion
        reserved = {'admin', 'root', 'system'}
        if v.lower() in reserved:
            raise ValueError(f"'{v}' is a reserved username")
        return v.lower()   # Can transform the value — return the transformed version
```

Use `@model_validator` when you need to check multiple fields together:

```python
from pydantic import model_validator

class CreateUserRequest(BaseModel):
    password: str
    confirm_password: str

    @model_validator(mode='after')
    def passwords_match(self) -> 'CreateUserRequest':
        if self.password != self.confirm_password:
            raise ValueError("Passwords do not match")
        return self
```

---

### Optional Fields

```python
from typing import Optional

class UpdateUserRequest(BaseModel):
    # All Optional — client can send any subset of fields
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    bio: Optional[str] = None
```

Use `Optional` when a field might not be provided. The value will be `None` if absent.

---

### Computed Fields

Fields that are calculated from other fields, not stored in the database:

```python
from pydantic import computed_field

class UserResponse(BaseModel):
    age: int
    created_at: datetime

    @computed_field
    @property
    def is_adult(self) -> bool:
        return self.age >= 18

    @computed_field
    @property
    def member_since_year(self) -> int:
        return self.created_at.year
```

---

### Request vs Response Models

Use **different** schemas for requests and responses:

```python
# Request — what the client sends
class CreateUserRequest(BaseModel):
    name: str
    email: EmailStr
    password: str       # Client sends password

# Response — what we return
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime
    # NO password field — we NEVER return passwords in responses!
```

This separation is critical for security. Always explicitly define what data you return.

---

### What a 422 Error Looks Like

When validation fails, FastAPI returns:

```json
HTTP/1.1 422 Unprocessable Entity
Content-Type: application/json

{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "name"],
      "msg": "String should have at least 2 characters",
      "input": "A",
      "ctx": {"min_length": 2}
    },
    {
      "type": "value_error",
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "input": "not-an-email"
    }
  ]
}
```

The `loc` field tells the client exactly which field failed and where in the request it came from.

---

## Key Concepts

| Concept | Definition |
|---------|-----------|
| Pydantic | Python library for data validation using type hints |
| BaseModel | Base class for all Pydantic schemas |
| Field() | Metadata and constraints for a field |
| EmailStr | Pydantic type that validates email format |
| @field_validator | Custom validation for a single field |
| @model_validator | Custom validation across multiple fields |
| @computed_field | A property that appears in the schema output |
| 422 Unprocessable | HTTP status when request body validation fails |

---

## Try It

1. Run the server and go to `/docs`
2. Try `POST /users` with a valid body — it should succeed
3. Try `POST /users` with age=5 — observe the 422 error and the `loc` field
4. Try `POST /users` with username="admin" — observe the custom validator message
5. Try `POST /users` with just a first name (no space) — observe the custom validator

---

## Summary

Pydantic validates request data at the boundary — before your handler runs. Use `Field()` for constraints, `@field_validator` for custom field logic, and `@model_validator` for cross-field validation. Always use separate request and response schemas — never return sensitive fields like passwords. FastAPI automatically returns 422 with detailed error messages when validation fails.
