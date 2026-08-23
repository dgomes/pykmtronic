from pykmtronic.hub import KMTronicHubAPI


class FakeResponse:
    def __init__(self, body):
        self.body = body
        self.raise_for_status_called = False

    def raise_for_status(self):
        self.raise_for_status_called = True

    async def text(self):
        return self.body


class FakeAuth:
    host = "http://relay.local"

    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []

    async def request(self, path):
        self.requests.append(path)
        return self.responses.pop(0)


def status_xml(relay1, relay2):
    return f"""
    <response>
      <id>KMTronic</id>
      <relay1>{relay1}</relay1>
      <relay2>{relay2}</relay2>
    </response>
    """


async def test_async_get_status_parses_relay_states():
    response = FakeResponse(status_xml("1", "0"))
    hub = KMTronicHubAPI(FakeAuth([response]))

    status = await hub.async_get_status()

    assert status == {1: True, 2: False}
    assert hub.auth.requests == ["status.xml"]
    assert response.raise_for_status_called


async def test_async_get_relays_and_update_relays():
    auth = FakeAuth(
        [
            FakeResponse(status_xml("1", "0")),
            FakeResponse(status_xml("0", "1")),
        ]
    )
    hub = KMTronicHubAPI(auth)

    relays = await hub.async_get_relays()

    assert [relay.id for relay in relays] == [1, 2]
    assert [relay.is_energised for relay in relays] == [True, False]

    await hub.async_update_relays()

    assert [relay.is_energised for relay in relays] == [False, True]
    assert auth.requests == ["status.xml", "status.xml"]
