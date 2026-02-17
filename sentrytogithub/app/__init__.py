import sys
from quart import Quart

from .config import Config
from .database import database


def create_app() -> Quart:
    """Create and configure the Quart application."""

    app = Quart(__name__, static_folder=None, template_folder=None)

    app.config.from_object(Config)
    app.config["PREFERRED_URL_SCHEME"] = "https"

    from api import webhook

    app.register_blueprint(webhook.blueprint)

    @app.before_serving
    async def _():
        """
        Make sure the database has an index on the webhook_id field for efficient lookups and no duplicates.
        """

        if not Config.DATABASE_URI:
            sys.exit(1)

        await database["webhooks"].create_index("webhook_id", unique=True)
        print("Database connection established and index ensured.")

    return app
