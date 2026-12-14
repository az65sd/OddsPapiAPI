import httpx

from oddspapi.core.config import ODDSPAPI_API_KEY, ODDSPAPI_BASE_URL


class OddsPapiClient:

    def __init__(self, timeout: int = 30):
        self.client = httpx.Client(
            base_url=ODDSPAPI_BASE_URL,
            timeout=timeout,
            params={"apiKey": ODDSPAPI_API_KEY}
        )

    def get(self, endpoint: str, params: dict | None = None):
        response = self.client.get(endpoint, params=params)
        response.raise_for_status()
        return response.json()

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()