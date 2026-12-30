from unittest.mock import AsyncMock, Mock

import pytest
from aiohttp import ClientConnectionError, ClientResponseError

from pykmtronic.relay import Relay


class FakeResponse:
    def __init__(self):
        self.raise_for_status_called = False

    def raise_for_status(self):
        self.raise_for_status_called = True


class FakeAuth:
    def __init__(self):
        self.requests = []
        self.responses = []

    async def request(self, path):
        response = FakeResponse()
        self.requests.append(path)
        self.responses.append(response)
        return response


async def test_relay_commands_call_expected_paths_and_update_state():
    auth = FakeAuth()
    relay = Relay(2, False, auth)

    await relay.energise()
    await relay.de_energise()
    await relay.toggle()

    assert auth.requests == ["FF0201", "FF0200", "relays.cgi?relay=2"]
    assert [response.raise_for_status_called for response in auth.responses]
    assert relay.is_energised is True


class FakeDevice:
    """Device that answers switch commands with an error status."""

    def __init__(self, status, switches=True):
        self.status = status
        self.switches = switches
        self.energised = False
        self.requests = []

    async def request(self, path):
        self.requests.append(path)
        response = Mock()
        if path == "status.xml":
            response.text = AsyncMock(
                return_value=f"<response><relay0>0</relay0><relay2>{self.energised:d}</relay2></response>"
            )
            return response
        if self.switches:
            self.energised = path.endswith("01")
        response.raise_for_status.side_effect = ClientResponseError(
            Mock(), (), status=self.status
        )
        return response


async def test_404_does_not_wait_for_the_status_check():
    device = FakeDevice(404)
    relay = Relay(2, False, device)

    await relay.energise()

    assert relay.is_energised is True
    assert device.requests == ["FF0201"]

    await relay._status_check
    assert relay.is_energised is True
    assert device.requests == ["FF0201", "status.xml"]


async def test_404_state_is_corrected_when_the_relay_did_not_switch():
    relay = Relay(2, False, FakeDevice(404, switches=False))

    await relay.energise()
    await relay._status_check

    assert relay.is_energised is False


async def test_new_command_cancels_the_status_check():
    relay = Relay(2, False, FakeDevice(404))

    await relay.energise()
    first_check = relay._status_check
    await relay.de_energise()
    await relay._status_check

    assert first_check.cancelled()
    assert relay.is_energised is False


async def test_failed_status_check_is_logged(caplog):
    device = FakeDevice(404)
    relay = Relay(2, False, device)

    await relay.energise()
    device.request = AsyncMock(side_effect=ClientConnectionError)
    await relay._status_check

    assert "Could not check the state of relay2" in caplog.text


async def test_other_errors_are_raised_without_checking_the_state():
    device = FakeDevice(401)
    relay = Relay(2, False, device)

    with pytest.raises(ClientResponseError):
        await relay.energise()

    assert device.requests == ["FF0201"]
