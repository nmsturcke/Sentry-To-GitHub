from quart import Quart

from .config import Config


def create_app() -> Quart:
    """Create and configure the Quart application."""

    app = Quart(__name__, static_folder=None, template_folder=None)

    app.config.from_object(Config)
    app.config["PREFERRED_URL_SCHEME"] = "https"

    from api import webhook

    app.register_blueprint(webhook.blueprint)

    return app
