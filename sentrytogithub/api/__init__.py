from quart import Blueprint

blueprint = Blueprint("api", __name__, url_prefix="/api")


def register_paths():
    from . import webhook as webhook


register_paths()
