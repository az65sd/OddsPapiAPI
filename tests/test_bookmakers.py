from oddspapi.core.client import OddsPapiClient


def test_bookmakers():
    with OddsPapiClient() as client:
        data = client.get("/bookmakers")

        print(data)

        assert data is not None


if __name__ == "__main__":
    test_bookmakers()
