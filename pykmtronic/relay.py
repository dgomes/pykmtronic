"""Representation of a single relay."""
import asyncio
import logging

from aiohttp import ClientResponseError
from lxml import etree

from pykmtronic.auth import Auth

logger = logging.getLogger(__name__)

STATUS_CHECKS = 3
STATUS_CHECK_INTERVAL = 0.5


class Relay:
    """Relay Object."""

    def __init__(self, number: int, status: bool, auth: Auth):
        """Relay constructor."""
        self._relay = number
        self.auth = auth
        self.is_energised = status  # True means energised/ON

    @property
    def id(self) -> int:
        """Id of the relay, position of the relay in the device."""
        return self._relay

    @property
    def is_energised(self):
        """Wether the relay is energised (ON/True) or not (OFF/False)."""
        return self._is_energised

    @is_energised.setter
    def is_energised(self, b):
        """Set state variable _is_energised."""
        logger.debug(
            f"Relay{self._relay} is now {'Energised' if b else 'De-energised'}"
        )
        self._is_energised = b

    async def _read_status(self) -> bool:
        """Read the state of this relay from the device."""
        resp = await self.auth.request("status.xml")
        resp.raise_for_status()
        response_xml = etree.fromstring(await resp.text())
        return response_xml.findtext(f"relay{self._relay}") == "1"

    async def _switch(self, energise: bool):
        """Switch the relay.

        Some devices execute the command but answer it with 404. In that case the
        state reported by the device decides whether the command succeeded.
        """
        command = f"FF{self._relay:02}{energise:02}"
        logger.debug(f"Sending ... {command}")
        resp = await self.auth.request(command)
        try:
            resp.raise_for_status()
        except ClientResponseError as err:
            if err.status != 404:
                raise
            for _ in range(STATUS_CHECKS):
                if await self._read_status() is energise:
                    break
                await asyncio.sleep(STATUS_CHECK_INTERVAL)
            else:
                raise
        self.is_energised = energise

    async def energise(self):
        """Energises the relay connecting COM to NO."""
        await self._switch(True)

    async def de_energise(self):
        """De-energises the relay connecting COM to NO."""
        await self._switch(False)

    async def toggle(self):
        """Toggle the relay."""
        logger.debug(f"Calling relays.cgi?relay={self._relay}")
        resp = await self.auth.request(f"relays.cgi?relay={self._relay}")
        resp.raise_for_status()
        self.is_energised = not self.is_energised
