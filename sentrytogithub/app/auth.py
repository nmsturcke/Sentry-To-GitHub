from utilities.auth import Auth
from utilities.common import new_logger


logger = new_logger(__name__)


# Map of entities (users/organizations) to their GitHub auth clients
auth_clients: dict[str, Auth] = {}


async def get_or_create_auth_client(repository_or_entity: str) -> Auth:
    """
    Get or create an authentication client for the specified repository or "entity" (user/organization).

    :param repository_or_entity: The repository or "entity" (user/organization) name.
    :type repository_or_entity: str
    :returns Auth: The authentication client for the specified repository or "entity" (user/organization).
    """

    if "/" in repository_or_entity:
        entity = repository_or_entity.split("/")[0]
    else:
        entity = repository_or_entity

    existing = auth_clients.get(entity)

    if existing:
        if existing.access_token_has_expired:
            await existing.reauthenticate()

        return existing

    new_auth_client = Auth(entity)

    await new_auth_client.authenticate()

    auth_clients[entity] = new_auth_client

    return new_auth_client
