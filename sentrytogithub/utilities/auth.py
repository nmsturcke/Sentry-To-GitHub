import aiohttp
import os
import time
import jwt

from dateutil.parser import parse

from app.config import Config
from utilities.common import new_logger, ServerError, NotFound

logger = new_logger(__name__)


class AuthError(ServerError):
    default_message = "An error occurred during the authentication process."


class Auth:
    """
    Class to handle GitHub authentication using JWT and installation access tokens.

    This stores the JWT in cache and handles all functions related to GitHub authentication.
    """

    def __init__(
        self,
        entity: str,
        *,
        jwt_token: str | None = None,
        installation_id: int | None = None,
        access_token: str | None = None,
    ):
        """
        Initialize the Auth class with an optional JWT token.

        :param jwt_token: The JWT token for GitHub authentication.
        """

        self.entity = entity
        self.jwt_token = jwt_token
        self.installation_id = installation_id
        self.access_token = access_token

        self._jwt_expires_at: float | None = None
        self._access_token_expires_at: float | None = None

    def generate_jwt(self) -> str:
        """
        Generate a JWT for GitHub authentication.

        :returns str: The generated JWT token.
        """

        logger.info("Generating JWT for GitHub authentication...")

        if (
            not Config.GITHUB_CLIENT_ID
            or not Config.GITHUB_CLIENT_SECRET
            or not Config.GITHUB_PRIVATE_KEY_PATH
        ):
            logger.error(
                "GitHub client ID and secret must be set in the environment variables."
            )

            raise

        private_key_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), Config.GITHUB_PRIVATE_KEY_PATH
        )

        logger.debug(f"Using private key from: {private_key_path}")

        if not os.path.exists(private_key_path):
            logger.error(
                f"Private key file not found at {private_key_path}. Please check the path and try again."
            )
            raise AuthError(
                f"Private key file not found at {private_key_path}. Please check the path and try again."
            )

        private_key = open(private_key_path, "r").read()

        now = int(time.time())
        payload = {
            "iat": now,
            "exp": now + 600,  # Token valid for 10 minutes
            "iss": Config.GITHUB_CLIENT_ID,
        }

        logger.debug("Creating JWT token for GitHub authentication...")

        jwt_token = jwt.encode(
            payload,
            private_key,
            algorithm="RS256",
        )

        logger.info("JWT token created successfully.")
        logger.debug(f"JWT Token: {jwt_token}")

        # Cache the JWT token
        self.jwt_token = jwt_token
        self._jwt_expires_at = now + 600

        return jwt_token

    def get_or_generate_jwt(self) -> str:
        """
        Get the JWT token, generating it if it does not exist or has expired.

        :returns str: The JWT token.
        """

        if (
            self.jwt_token
            and self._jwt_expires_at
            and time.time() < self._jwt_expires_at
        ):
            logger.info("Using cached JWT token.")
            return self.jwt_token

        logger.info("JWT token is either not set or has expired. Generating a new one.")
        return self.generate_jwt()

    async def get_all_installations(self) -> list:
        """
        Get all GitHub installations using the provided JWT token.

        :param jwt_token: The JWT token for authentication.
        :returns list: A list of installations.
        """

        if not self.jwt_token:
            logger.error("JWT token is not set. Please generate a JWT token first.")
            raise AuthError("JWT token is not set. Please generate a JWT token first.")

        logger.info("Fetching all GitHub installations...")

        headers = {
            "Authorization": f"Bearer {self.jwt_token}",
            "Accept": "application/vnd.github.v3+json",
        }

        url = "https://api.github.com/app/installations"

        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as response:
                if response.status != 200:
                    logger.error(f"Failed to fetch installations: {response.status}")
                    raise AuthError("Failed to fetch installations.")

                installations = await response.json()

                logger.info(f"Fetched {len(installations)} installations successfully.")
                return installations

    def get_installation_id(self, installations: list) -> int:
        """
        Get the installation ID for a specific entity (user/organization).

        :param installations: List of installations.
        :type installations: list
        :returns int: The installation ID if found, otherwise None.
        """

        if self.installation_id:
            logger.info(f"Using cached installation ID: {self.installation_id}")
            return self.installation_id

        logger.info(f"Searching for installation ID for entity: {self.entity}")

        for installation in installations:
            if installation["account"]["login"] == self.entity:
                logger.info(
                    f"Found installation ID {installation['id']} for entity {self.entity}"
                )
                self.installation_id = installation["id"]

                return installation["id"]

        logger.warning(f"No installation found for entity {self.entity}")

        raise NotFound()

    async def get_installation_access_token(self) -> str:
        """
        Get the installation access token for a specific installation ID.

        :returns str: The installation access token.
        """

        if not self.jwt_token:
            self.get_or_generate_jwt()

        if not self.installation_id:
            installations = await self.get_all_installations()
            if not installations:
                logger.error("No installations found. Cannot fetch access token.")
                raise AuthError("No installations found. Cannot fetch access token.")

            self.get_installation_id(installations)

        logger.info(
            f"Fetching access token for installation ID: {self.installation_id}"
        )

        headers = {
            "Authorization": f"Bearer {self.jwt_token}",
            "Accept": "application/vnd.github.v3+json",
        }

        url = f"https://api.github.com/app/installations/{self.installation_id}/access_tokens"

        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers) as response:
                if response.status != 201:
                    logger.error(f"Failed to fetch access token: {response.status}")
                    raise AuthError("Failed to fetch access token.")

                data = await response.json()
                access_token = data["token"]

                logger.info("Access token fetched successfully.")
                logger.debug(f"Response data: {data}")

                self.access_token = access_token
                self._access_token_expires_at = (
                    parse(data.get("expires_at", "")).timestamp()
                    if data.get("expires_at")
                    else time.time() + 3600
                )

                logger.debug(
                    f"Access token expires at: {self._access_token_expires_at} (from {'expires_at' if data.get('expires_at') else 'default 1 hour'})"
                )

                return access_token

    async def authenticate(self) -> None:
        """
        Authenticate with GitHub using the provided entity (user/organization).
        """

        logger.info(f"Starting authentication for entity: {self.entity}")

        # Generate JWT token
        self.jwt_token = self.generate_jwt()

        # Get all installations
        installations = await self.get_all_installations()

        # Get installation ID for the specified repository
        self.installation_id = self.get_installation_id(installations)

        # Get installation access token
        self.access_token = await self.get_installation_access_token()

        logger.info("Authentication completed successfully.")

    @property
    def access_token_has_expired(self) -> bool:
        """
        Check if the access token has expired.

        :returns bool: True if the access token has expired, False otherwise.
        """

        if not self._access_token_expires_at:
            return True

        return time.time() >= self._access_token_expires_at

    @property
    def jwt_token_has_expired(self) -> bool:
        """
        Check if the JWT token has expired.

        :returns bool: True if the JWT token has expired, False otherwise.
        """

        if not self._jwt_expires_at:
            return True

        return time.time() >= self._jwt_expires_at

    async def reauthenticate(self) -> None:
        """
        Reauthorize the authentication client by generating a new JWT and access token.
        """

        logger.info(f"Reauthorizing authentication for entity: {self.entity}")

        if self.jwt_token_has_expired:
            logger.info("JWT token has expired. Generating a new one.")
            self.jwt_token = self.generate_jwt()
            self._jwt_expires_at = time.time() + 600

        if self.access_token_has_expired:
            logger.info("Access token has expired. Fetching a new one.")
            self.access_token = await self.get_installation_access_token()
            self._access_token_expires_at = time.time() + 3600

        logger.info("Reauthorization completed successfully.")
