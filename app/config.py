import os


def load_config():
    version = os.getenv("APP_VERSION", "1.0.0")

    if not version.strip():
        raise ValueError("APP_VERSION cannot be empty")

    port_value = os.getenv("APP_PORT", "8000")

    try:
        port = int(port_value)
    except ValueError:
        raise ValueError("APP_PORT must be an integer")

    if not 1 <= port <= 65535:
        raise ValueError("APP_PORT must be between 1 and 65535")

    health_mode = os.getenv("HEALTH_MODE", "healthy")

    if health_mode not in ("healthy", "fail"):
        raise ValueError("Invalid HEALTH_MODE")

    return {
        "VERSION": version,
        "PORT": port,
        "HEALTH_MODE": health_mode
    }