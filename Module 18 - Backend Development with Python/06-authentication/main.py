"""
Module 18.06 — Authentication
Complete auth flow: register, login, protected routes with JWT.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from jose import JWTError
import uvicorn

from auth import hash_password, verify_password, create_access_token, verify_token

app = FastAPI(title="Auth Demo API", version="1.0.0")

# ─── In-memory user store ─────────────────────────────────────────────────────
# In a real app this would be a database.
# Key: username, Value: user dict with hashed password
users_db: dict[str, dict] = {}

# ─── Pydantic Schemas ─────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, description="At least 8 characters")
    full_name: str = Field(..., min_length=2, max_length=100)


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 1800  # 30 minutes in seconds


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    created_at: datetime


# ─── OAuth2 Setup ─────────────────────────────────────────────────────────────
# OAuth2PasswordBearer tells FastAPI:
# 1. There is a token-based auth scheme
# 2. Tokens come from POST /token
# 3. The token should be in the Authorization header as: "Bearer <token>"
#
# When you use Depends(oauth2_scheme), FastAPI extracts the token from the header
# and passes it to your function. It returns 401 if no token is present.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


# ─── Auth Dependency ──────────────────────────────────────────────────────────

async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """
    FastAPI dependency that validates a JWT and returns the current user.

    Usage:
        @app.get("/me")
        async def get_me(user = Depends(get_current_user)):
            return user

    FastAPI calls this before your route handler. If the token is invalid,
    it returns 401 Unauthorized and your handler never runs.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},  # Standard header for 401 responses
    )

    try:
        payload = verify_token(token)
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    # Look up the user by username
    user = users_db.get(username)
    if user is None:
        raise credentials_exception

    return user


async def get_current_active_user(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Builds on get_current_user — additionally checks the user isn't deactivated.
    Chain dependencies like this to add more checks.
    """
    if not current_user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated",
        )
    return current_user


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: RegisterRequest):
    """
    Register a new user.

    Steps:
    1. Check if username/email is already taken
    2. Hash the password with bcrypt
    3. Store the user (with hashed password, never plain text)
    4. Return the user (without the password)
    """
    if user_data.username in users_db:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already taken",
        )

    # Check for duplicate email
    for existing_user in users_db.values():
        if existing_user["email"] == user_data.email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )

    # CRITICAL: Never store the plain-text password!
    hashed = hash_password(user_data.password)

    user = {
        "id": len(users_db) + 1,
        "username": user_data.username,
        "email": user_data.email,
        "full_name": user_data.full_name,
        "hashed_password": hashed,
        "is_active": True,
        "created_at": datetime.utcnow(),
    }
    users_db[user_data.username] = user

    # Return user data — the hashed_password field is excluded because
    # it's not in UserResponse
    return user


@app.post("/token", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Login endpoint — returns a JWT access token.

    Uses OAuth2PasswordRequestForm which accepts form data (not JSON):
    - username: string
    - password: string

    Steps:
    1. Find the user by username
    2. Verify the password against the stored hash
    3. If valid, create and return a JWT token
    4. If invalid, return 401 (always the same error — don't reveal if username exists)
    """
    # Always use the same error message — don't tell attackers whether the
    # username exists or just the password was wrong. This prevents username enumeration.
    invalid_credentials = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect username or password",
        headers={"WWW-Authenticate": "Bearer"},
    )

    user = users_db.get(form_data.username)
    if not user:
        raise invalid_credentials

    if not verify_password(form_data.password, user["hashed_password"]):
        raise invalid_credentials

    # Create a JWT token with the username as the "subject" claim
    access_token = create_access_token(data={"sub": user["username"]})

    return TokenResponse(access_token=access_token)


@app.post("/login", response_model=TokenResponse)
async def login_json(credentials: LoginRequest):
    """
    JSON-body login alternative (same logic, different request format).
    Some clients prefer JSON over form data.
    """
    invalid_credentials = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect username or password",
    )

    user = users_db.get(credentials.username)
    if not user or not verify_password(credentials.password, user["hashed_password"]):
        raise invalid_credentials

    access_token = create_access_token(data={"sub": user["username"]})
    return TokenResponse(access_token=access_token)


@app.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_active_user)):
    """
    Protected route — returns the currently authenticated user's profile.

    'Depends(get_current_active_user)' means:
    1. FastAPI extracts the Authorization: Bearer <token> header
    2. Calls get_current_user to validate the JWT
    3. Calls get_current_active_user to check the user is active
    4. Only if all that succeeds, calls this function with the user object

    If no token is provided → 401 Unauthorized
    If token is invalid/expired → 401 Unauthorized
    If user is deactivated → 403 Forbidden
    """
    return current_user


@app.get("/admin-only")
async def admin_route(current_user: dict = Depends(get_current_active_user)):
    """
    Demonstrate role-based access control.
    Only users with is_admin=True can access this.
    """
    if not current_user.get("is_admin", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return {"message": "Welcome, admin!", "user": current_user["username"]}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)


# Exercise:
# 1. Add a POST /logout endpoint. (Note: JWTs are stateless — you can't truly
#    invalidate them server-side without a blocklist. Implement a Redis blocklist.)
# 2. Add a refresh token. The login endpoint returns both an access_token (30 min)
#    and a refresh_token (7 days). Add POST /refresh that accepts a refresh token
#    and returns a new access token.
# 3. Add rate limiting to the login endpoint: max 5 failed attempts per IP per minute.
# 4. Add email verification: after registration, set is_verified=False and send
#    a verification token. Add GET /verify/{token} to activate the account.
