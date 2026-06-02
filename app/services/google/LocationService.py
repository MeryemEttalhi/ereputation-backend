from typing import Optional
from bson import ObjectId

from app.models.Store import StoreModel
from app.services.google.GoogleHttpClient import GoogleHttpClient
from app.services.google.google_helpers import _parse_address
from app.core.exceptions import GoogleAPIError

_LOCATIONS_API = "https://mybusinessbusinessinformation.googleapis.com/v1"


async def fetch_business_locations(
    client: GoogleHttpClient,
    account_name: str,
    company_id: str,
    google_token_id: ObjectId,
) -> list[StoreModel]:
    """
    Fetch all locations for a Google Business account (paginated, pageSize=100).
    Maps each location to a StoreModel. google_token_id is stored on each store
    for multi-account traceability.
    account_name: resource name e.g. 'accounts/111111111'
    GET https://mybusinessbusinessinformation.googleapis.com/v1/{account_name}/locations
    """
    read_mask = "name,title,storefrontAddress,phoneNumbers,latlng"
    stores: list[StoreModel] = []
    page_token: Optional[str] = None

    while True:
        params: dict = {"readMask": read_mask, "pageSize": 100}
        if page_token:
            params["pageToken"] = page_token

        response = await client.get(
            f"{_LOCATIONS_API}/{account_name}/locations",
            params=params,
        )

        if response.status_code != 200:
            raise GoogleAPIError(f"Failed to list locations: {response.text}")

        data = response.json()

        for loc in data.get("locations", []):
            storefront = loc.get("storefrontAddress", {})
            phones = loc.get("phoneNumbers", {})
            latlng = loc.get("latlng", {})

            stores.append(StoreModel(
                company_id=ObjectId(company_id),
                google_token_id=google_token_id,
                name=loc.get("title", ""),
                address=_parse_address(storefront),
                country=storefront.get("regionCode"),
                phone=phones.get("primaryPhone"),
                latitude=latlng.get("latitude"),
                longitude=latlng.get("longitude"),
                google_location_id=loc["name"],
            ))

        page_token = data.get("nextPageToken")
        if not page_token:
            break

    return stores
