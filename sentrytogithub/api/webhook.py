from api import blueprint
from quart import jsonify, request

from app.database import database
from utilities.parser import sentry_event_parser
from utilities.github import create_github_issue


@blueprint.route("/webhook/<webhook_id>", methods=["POST"])
async def execute_webhook(webhook_id: str):
    """
    Handle incoming webhook requests.

    :param webhook_id: The ID of the webhook.
    :type webhook_id: str
    :return: A response indicating the status of the webhook processing.
    """

    if not webhook_id:
        return jsonify({"status": "error", "message": "Webhook ID is required"}), 400

    try:
        data = await request.get_json()

    except Exception:
        return jsonify({"status": "error", "message": "Invalid JSON data"}), 400

    if not data:
        return jsonify({"status": "error", "message": "No data provided"}), 400

    found_webhook = await database["webhooks"].find_one({"webhook_id": webhook_id})
    if not found_webhook:
        return jsonify({"status": "error", "message": "Webhook not found"}), 404

    try:
        parsed_event = sentry_event_parser(data, found_webhook)
    except Exception:
        return (
            jsonify({"status": "error", "message": "Failed to parse event data"}),
            400,
        )

    if not parsed_event:
        return jsonify({"status": "error", "message": "No valid event data found"}), 400

    await create_github_issue(
        repository=found_webhook["repository"],
        event_data=parsed_event,
    )

    return jsonify({"status": "success", "webhook_id": webhook_id}), 200
