from quart import render_template

from frontend import blueprint
from app.config import Config


@blueprint.route("/create")
async def create():
    return await render_template(
        "create.html", github_application_slug=Config.GITHUB_APPLICATION_SLUG
    )
