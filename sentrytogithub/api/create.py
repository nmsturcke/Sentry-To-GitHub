import random
import re
import time

from quart import request

from api import blueprint
from app.database import database

REPOSITORY_PATTERN = r"^[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+$"


@blueprint.route("/create", methods=["POST"])
async def create():
    """
    Handle the creation of a new webhook.

    :return: A response indicating the status of the webhook creation.
    """

    data = await request.get_json()

    if not data:
        return {"status": "error", "message": "No data provided"}, 400

    if not data.get("repository"):
        return {"status": "error", "message": "Repository is required"}, 400

    repository = data.get("repository")
    assignees = data.get("assignees", [])
    labels = data.get("labels", [])

    if not isinstance(assignees, list) or not isinstance(labels, list):
        return {"status": "error", "message": "Assignees and labels must be lists"}, 400

    if len(assignees) > 10:
        return {"status": "error", "message": "Too many assignees (max 10)"}, 400

    if len(labels) > 10:
        return {"status": "error", "message": "Too many labels (max 10)"}, 400

    if not re.match(REPOSITORY_PATTERN, repository):
        return {
            "status": "error",
            "message": "Invalid repository format. Expected 'Owner/Repository'",
        }, 400

    # Unfortunately, GitHub does not allow for Copilot to be assigned via the REST API.
    if "copilot" in assignees:
        return {
            "status": "error",
            "message": "GitHub Copilot cannot be assigned via the REST API. Please remove 'copilot' from the assignees list.",
        }, 400

    # This could (and maybe should) use uuid4, but I don't want to :)
    webhook_id = round(time.time() % 152 * random.randint(1, 7584))

    await database["webhooks"].insert_one(
        {
            "webhook_id": str(webhook_id),
            "repository": repository,
            "assignees": assignees,
            "labels": labels,
        }
    )

    return {
        "status": "success",
        "message": "Webhook created successfully",
        "id": webhook_id,
    }, 201
