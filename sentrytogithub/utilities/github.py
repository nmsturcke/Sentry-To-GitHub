from utilities.common import new_logger

GITHUB_API_PATH = "https://api.github.com"
logger = new_logger(__name__)


async def create_github_issue(repository: str, issue_data: dict):
    """
    Create a GitHub issue based on the parsed event data.

    :param repository: The GitHub repository where the issue will be created.
    :type repository: str
    :param issue_data: The data for the issue to be created.
    :type issue_data: dict
    """

    logger.info(f"Creating GitHub issue in repository: {repository}")
