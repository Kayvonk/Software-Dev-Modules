import os
from dotenv import load_dotenv

load_dotenv()


def demo_basic_env_vars():
    print("=== Basic os.environ Usage ===")

    app_name = os.getenv("APP_NAME", "DefaultApp")
    debug_str = os.getenv("DEBUG", "false")
    debug = debug_str.lower() == "true"
    port = int(os.getenv("PORT", "8000"))

    print(f"App name: {app_name}")
    print(f"Debug: {debug} (from '{debug_str}')")
    print(f"Port: {port} (type: {type(port).__name__})")

    secret = os.getenv("SECRET_KEY")
    if secret:
        masked = secret[:4] + "..." + secret[-4:] if len(secret) > 8 else "****"
        print(f"Secret key: {masked}")
    else:
        print("SECRET_KEY not set")

    print()


def demo_required_vars():
    print("=== Required Variable Check ===")
    required = ["DATABASE_URL", "SECRET_KEY"]
    missing = [var for var in required if not os.getenv(var)]

    if missing:
        print(f"WARNING: Missing required variables: {', '.join(missing)}")
        print("In production, this would raise an error and prevent startup.")
    else:
        print("All required variables present.")
    print()


def demo_environment_detection():
    print("=== Environment Detection ===")
    environment = os.getenv("ENVIRONMENT", "development").lower()

    config = {
        "development": {
            "log_level": "DEBUG",
            "reload": True,
            "workers": 1,
        },
        "staging": {
            "log_level": "INFO",
            "reload": False,
            "workers": 2,
        },
        "production": {
            "log_level": "WARNING",
            "reload": False,
            "workers": 4,
        },
    }.get(environment, {})

    print(f"Environment: {environment}")
    for key, value in config.items():
        print(f"  {key}: {value}")
    print()


def demo_all_env():
    print("=== All App-Specific Variables ===")
    app_vars = {k: v for k, v in os.environ.items()
                if not any(k.startswith(prefix) for prefix in
                           ["PATH", "HOME", "USER", "SHELL", "TERM", "PWD", "LANG", "LC_"])}

    for key, value in sorted(app_vars.items()):
        if "SECRET" in key or "PASSWORD" in key or "KEY" in key:
            display = "****"
        else:
            display = value
        print(f"  {key}={display}")
    print()


if __name__ == "__main__":
    demo_basic_env_vars()
    demo_required_vars()
    demo_environment_detection()
    demo_all_env()
