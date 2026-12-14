from oddspapi.core.client import OddsPapiClient

def test_connection():
    with OddsPapiClient() as client:
        data = client.get("/sports")

        print(data)

        assert data is not None

if __name__ == "__main__":
    test_connection()