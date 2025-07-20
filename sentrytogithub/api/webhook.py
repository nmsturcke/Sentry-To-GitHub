from api import blueprint
from quart import Response, jsonify


@blueprint.route("/webhook/<webhook_id>", methods=["POST"])
async def execute_webhook(webhook_id: str):
    """
    Handle incoming webhook requests.

    :param webhook_id: The ID of the webhook.
    :type webhook_id: str
    :return: A response indicating the status of the webhook processing.
    """

    return jsonify({"status": "success", "webhook_id": webhook_id}), 200
