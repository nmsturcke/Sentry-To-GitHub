import aiohttp

from app.auth import get_or_create_auth_client
from utilities.common import new_logger

GITHUB_API_PATH = "https://api.github.com"
logger = new_logger(__name__)


async def create_github_issue(repository: str, event_data: dict):
    """
    Create a GitHub issue based on the provided event data.

    :param repository: The repository where the issue will be created.
    :type repository: str
    :param event_data: The data from the event to be used in the issue.
    :type event_data: dict
    """

    auth_client = await get_or_create_auth_client(repository)

    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"{GITHUB_API_PATH}/repos/{repository}/issues",
            headers={
                "Authorization": f"Bearer {auth_client.access_token}",
                "Accept": "application/vnd.github.v3+json",
            },
            json={
                "title": event_data.get("title", "Issue from webhook"),
                "body": event_data.get("description", "No description provided."),
                "labels": event_data.get("labels", []),
                "assignees": event_data.get("assignees", []),
            },
        ) as response:
            if response.status != 201:
                raise Exception(f"Failed to create issue: {response.status}")
