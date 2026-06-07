import json
import logging
import sys
import time
from datetime import datetime


class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if hasattr(record, "extra_fields"):
            log_data.update(record.extra_fields)
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_data)


def setup_logging(level=logging.INFO):
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())

    root = logging.getLogger()
    root.addHandler(handler)
    root.setLevel(level)
    return logging.getLogger("myapp")


def log_with_context(logger, level, message, **context):
    record = logging.LogRecord(
        name=logger.name,
        level=getattr(logging, level.upper()),
        pathname="",
        lineno=0,
        msg=message,
        args=(),
        exc_info=None,
    )
    record.extra_fields = context
    logger.handle(record)


def simulate_request(logger, method, path, status_code, duration_ms):
    log_with_context(
        logger, "info",
        f"{method} {path} → {status_code}",
        method=method,
        path=path,
        status_code=status_code,
        duration_ms=duration_ms,
    )


def simulate_app():
    logger = setup_logging()

    logger.info("Application starting...")
    logger.info("Database connection established")

    print("\n--- Request Log ---")
    simulate_request(logger, "GET", "/", 200, 12.3)
    simulate_request(logger, "POST", "/api/users", 201, 45.7)
    simulate_request(logger, "GET", "/api/users/999", 404, 8.1)
    simulate_request(logger, "DELETE", "/api/posts/1", 403, 6.2)

    print("\n--- Warning Log ---")
    log_with_context(logger, "warning", "High memory usage detected", memory_percent=87.4)
    log_with_context(logger, "warning", "Rate limit approaching for user", user_id=42, requests=95)

    print("\n--- Error Log ---")
    try:
        result = 1 / 0
    except ZeroDivisionError:
        logger.error("Division by zero in calculation", exc_info=True)

    print("\n--- Log Levels Demo ---")
    debug_logger = logging.getLogger("myapp.debug")
    debug_logger.setLevel(logging.DEBUG)
    for handler in logging.getLogger().handlers:
        debug_logger.addHandler(handler)

    debug_logger.debug("This is a DEBUG message — very verbose")
    debug_logger.info("This is an INFO message — normal operations")
    debug_logger.warning("This is a WARNING — something unexpected")
    debug_logger.error("This is an ERROR — something failed")
    debug_logger.critical("This is CRITICAL — app may be going down")

    print("\n--- Health Check Data ---")
    health = {
        "status": "ok",
        "version": "1.0.0",
        "uptime_seconds": 3600,
        "checks": {
            "database": "ok",
            "cache": "ok",
            "external_api": "ok",
        },
    }
    print(json.dumps(health, indent=2))


if __name__ == "__main__":
    simulate_app()
