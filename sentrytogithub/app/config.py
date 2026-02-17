import os
from dotenv import load_dotenv

ENV_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(ENV_PATH)


class Config:
    """Configuration class for the application."""

    # General settings
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
    LOGGING_LEVEL = os.getenv("LOGGING_LEVEL", "INFO")

    # Database settings
    DATABASE_URI = os.getenv("DATABASE_URI", "")
    DATABASE_NAME = os.getenv("DATABASE_NAME", "sentrytogithub")

    # GitHub auth
    GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID", "")
    GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET", "")
    GITHUB_PRIVATE_KEY_PATH = os.getenv("GITHUB_PRIVATE_KEY_PATH", "")

    # Quart settings
    QUART_DEBUG = os.environ.get("QUART_DEBUG") == "True" or False
    QUART_HOST = os.environ.get("QUART_HOST") or "localhost"
    QUART_PORT = os.environ.get("QUART_PORT") or 5000

    # Optional for frontend
    GITHUB_APPLICATION_SLUG = os.getenv("GITHUB_APPLICATION_SLUG", "sentry-to-github")
