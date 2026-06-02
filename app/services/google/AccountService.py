from app.services.google.GoogleHttpClient import GoogleHttpClient
from app.core.exceptions import GoogleAPIError

_ACCOUNTS_API = "https://mybusinessaccountmanagement.googleapis.com/v1"


async def fetch_business_accounts(client: GoogleHttpClient) -> list[dict]:
    """
    List all Google Business Profile accounts linked to the authenticated user.
    Returns each account's resource name (e.g. 'accounts/111111111').
    GET https://mybusinessaccountmanagement.googleapis.com/v1/accounts
    """
    response = await client.get(f"{_ACCOUNTS_API}/accounts")

    if response.status_code != 200:
        raise GoogleAPIError(f"Failed to list Google Business accounts: {response.text}")

    return response.json().get("accounts", [])
