from quart import render_template

from frontend import blueprint


@blueprint.route("/")
async def index():
    """
    Handle the root URL and return a welcome message.

    :return: A JSON response with a welcome message.
    """

    return await render_template("index.html")
