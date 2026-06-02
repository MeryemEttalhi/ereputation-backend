import httpx


class GoogleHttpClient:
    def __init__(self, access_token: str):
        self._headers = {"Authorization": f"Bearer {access_token}"}

    async def get(self, url: str, params: dict = None) -> httpx.Response:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self._headers, params=params)
        return response
