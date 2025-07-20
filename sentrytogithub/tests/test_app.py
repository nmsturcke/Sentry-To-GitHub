from quart import Quart

from app import create_app


def test_app_initialization():
    app = create_app()

    assert app is not None, "Application is not running."
    assert isinstance(app, Quart), "Application is not a Quart instance."
