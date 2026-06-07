"""
Module 18.02 — FastAPI Setup
A minimal FastAPI application demonstrating the basics.
"""

from fastapi import FastAPI
import uvicorn

# Create the FastAPI application instance.
# The title, description, and version appear in the auto-generated /docs page.
app = FastAPI(
    title="My First FastAPI App",
    description="A minimal example demonstrating FastAPI setup",
    version="1.0.0",
)


# GET / — The root endpoint. Returns basic app information.
# The return value is automatically serialized to JSON.
@app.get("/")
async def root():
    """Return basic information about this API."""
    return {
        "app": "My First FastAPI App",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }


# GET /health — A health check endpoint.
# Load balancers and monitoring tools ping this to confirm the app is running.
# Always return HTTP 200 with a simple status message.
@app.get("/health")
async def health_check():
    """Health check endpoint — returns 200 if the server is running."""
    return {"status": "healthy"}


# Entry point for running directly with `python main.py`
# Normally you run with: uvicorn main:app --reload
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)


# Exercise:
# 1. Add a GET /version endpoint that returns the Python version (import sys).
# 2. Add a GET /info endpoint that returns the current date and time.
# 3. Add a startup event that prints "Server started!" to the console.
#    Hint: use @app.on_event("startup") or a lifespan context manager.
# 4. Visit http://localhost:8000/docs — explore the auto-generated UI.
#    Try each endpoint directly from the browser.
