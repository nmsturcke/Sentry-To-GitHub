import asyncio
import os
import sys

from app import create_app
from app.config import Config
from utilities.common import new_logger

sys.path.insert(0, os.path.dirname(__file__))
app = create_app()
logger = new_logger(__name__)

if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print(
            "Usage: python -m sentrytogithub [--help | -h] [--test | -t] [--auth <repository> | -a <repository>]"
        )
        print("Run the Quart application.")
        sys.exit(0)

    logger.info("Starting Sentry-To-GitHub application...")

    if "--test" in sys.argv or "-t" in sys.argv:
        logger.debug("Running tests...")

        from app_test import run_tests, run_black, run_ruff

        run_tests()
        run_black()
        run_ruff()

    elif "--auth" in sys.argv or "-a" in sys.argv:
        logger.info("Running authentication flow...")

        entity_or_repository = sys.argv[2] if len(sys.argv) > 2 else None

        if not entity_or_repository:
            logger.error("Repository argument is required for authentication flow.")
            print("Usage: python -m sentrytogithub --auth <entity/repository>")
            sys.exit(1)

        from app.auth import get_or_create_auth_client

        asyncio.run(get_or_create_auth_client(entity_or_repository))

    else:
        logger.info(f"Running in {Config.ENVIRONMENT} mode.")

        app.run(
            debug=Config.QUART_DEBUG,
            host=Config.QUART_HOST,
            port=int(Config.QUART_PORT),
        )
