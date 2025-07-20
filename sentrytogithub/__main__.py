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
        print("Usage: python -m sentrytogithub [--help | -h]")
        print("Run the Quart application.")
        sys.exit(0)

    logger.info("Starting Sentry-To-GitHub application...")

    if "--test" in sys.argv or "-t" in sys.argv:
        logger.debug(f"Running tests...")

        from app_test import run_tests, run_black, run_ruff

        run_tests()
        run_black()
        run_ruff()

    else:
        logger.info(f"Running in {Config.ENVIRONMENT} mode.")

        app.run(
            debug=Config.QUART_DEBUG,
            host=Config.QUART_HOST,
            port=int(Config.QUART_PORT),
        )
