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
