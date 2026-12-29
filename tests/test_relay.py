from unittest.mock import AsyncMock, Mock

import pytest
from aiohttp import ClientResponseError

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

    def __init__(self, status, switches=True, outdated=0):
        self.status = status
        self.switches = switches
        self.outdated = outdated  # status requests that show the old state
        self.energised = False
        self.requests = []

    async def request(self, path):
        self.requests.append(path)
        response = Mock()
        if path == "status.xml":
            shown = self.energised
            if self.outdated:
                self.outdated -= 1
                shown = not shown
            response.text = AsyncMock(
                return_value=f"<response><relay0>0</relay0><relay2>{shown:d}</relay2></response>"
            )
            return response
        if self.switches:
            self.energised = path.endswith("01")
        response.raise_for_status.side_effect = ClientResponseError(
            Mock(), (), status=self.status
        )
        return response


@pytest.fixture(autouse=True)
def no_wait(monkeypatch):
    monkeypatch.setattr("pykmtronic.relay.STATUS_CHECK_INTERVAL", 0)


async def test_404_is_accepted_when_the_relay_switched():
    device = FakeDevice(404)
    relay = Relay(2, False, device)

    await relay.energise()
    assert relay.is_energised is True

    await relay.de_energise()
    assert relay.is_energised is False
    assert device.requests == ["FF0201", "status.xml", "FF0200", "status.xml"]


async def test_404_waits_for_the_device_to_report_the_new_state():
    relay = Relay(2, False, FakeDevice(404, outdated=2))

    await relay.energise()

    assert relay.is_energised is True


async def test_404_is_raised_when_the_relay_did_not_switch():
    relay = Relay(2, False, FakeDevice(404, switches=False))

    with pytest.raises(ClientResponseError):
        await relay.energise()

    assert relay.is_energised is False


async def test_other_errors_are_raised_without_checking_the_state():
    device = FakeDevice(401)
    relay = Relay(2, False, device)

    with pytest.raises(ClientResponseError):
        await relay.energise()

    assert device.requests == ["FF0201"]
