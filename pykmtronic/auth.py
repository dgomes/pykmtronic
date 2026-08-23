import asyncio
from aiohttp import ClientSession, ClientResponse, encode_basic_auth


class Auth:
    """Class to make authenticated requests."""

    def __init__(self, websession: ClientSession, host: str, user: str, password: str):
        """Initialize the auth."""
        self.websession = websession
        self.host = host
        self._auth_header = encode_basic_auth(user, password)
        self.lock = asyncio.Lock()

    async def request(self, path: str) -> ClientResponse:
        """Make a request."""
        async with self.lock:
            response = await self.websession.request(
                "GET",
                f"{self.host}/{path}",
                headers={"Authorization": self._auth_header},
            )
            await asyncio.sleep(0.1)
            return response
