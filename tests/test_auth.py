from unittest.mock import AsyncMock

from aiohttp import encode_basic_auth

from pykmtronic.auth import Auth


class FakeSession:
    def __init__(self):
        self.calls = []
        self.response = object()

    async def request(self, method, url, headers):
        self.calls.append((method, url, headers))
        return self.response


async def test_request_sends_basic_auth_header_and_spaces_requests(monkeypatch):
    sleep = AsyncMock()
    monkeypatch.setattr("pykmtronic.auth.asyncio.sleep", sleep)
    session = FakeSession()
    auth = Auth(session, "http://relay.local", "admin", "secret")

    response = await auth.request("status.xml")

    assert response is session.response
    assert session.calls == [
        (
            "GET",
            "http://relay.local/status.xml",
            {"Authorization": encode_basic_auth("admin", "secret")},
        )
    ]
    sleep.assert_awaited_once_with(0.1)
