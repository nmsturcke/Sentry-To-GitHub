from quart import Quart
from werkzeug.middleware.proxy_fix import ProxyFix

from .config import Config


def create_app(asgi: bool = False) -> Quart:
    """Create and configure the Quart application."""

    app = Quart(__name__, static_folder=None, template_folder=None)

    if asgi:
        app.asgi_app = ProxyFix(app.asgi_app, x_proto=1, x_host=1)  # type: ignore

    app.config.from_object(Config)
    app.config["PREFERRED_URL_SCHEME"] = "https"

    from api import webhook

    app.register_blueprint(webhook.blueprint)

    return app
