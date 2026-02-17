from quart import Blueprint

blueprint = Blueprint(
    "frontend", __name__, template_folder="templates", static_folder="static"
)


def register_paths():
    from . import index as index
    from . import create as create


register_paths()
