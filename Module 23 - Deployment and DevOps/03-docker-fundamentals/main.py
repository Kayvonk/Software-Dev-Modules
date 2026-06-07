import os
from fastapi import FastAPI

app = FastAPI(title="Docker Demo App")


@app.get("/")
def root():
    return {
        "message": "Hello from Docker!",
        "python_version": os.sys.version,
        "environment": os.getenv("DEBUG", "false"),
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/env")
def show_env():
    return {
        "debug": os.getenv("DEBUG"),
        "database_url": "set" if os.getenv("DATABASE_URL") else "not set",
    }
