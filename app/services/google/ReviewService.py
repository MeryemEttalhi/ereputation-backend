from typing import Optional
from bson import ObjectId

from app.models.Review import ReviewModel
from app.services.google.GoogleHttpClient import GoogleHttpClient
from app.services.google.google_helpers import _extract_id, _parse_date, _STAR_RATING
from app.core.exceptions import GoogleAPIError

_REVIEWS_API = "https://mybusiness.googleapis.com/v4"


async def fetch_reviews_for_location(
    client: GoogleHttpClient,
    account_name: str,
    location_name: str,
    store_id: ObjectId,
) -> list[ReviewModel]:
    """
    Fetch all reviews for a single location (paginated, pageSize=50).
    Maps each review to a ReviewModel. Star ratings converted ONE–FIVE → float.
    account_name:  e.g. 'accounts/111111111'
    location_name: e.g. 'locations/222222222'
    GET https://mybusiness.googleapis.com/v4/accounts/{id}/locations/{id}/reviews
    """
    account_id = _extract_id(account_name)
    location_id = _extract_id(location_name)
    base_url = f"{_REVIEWS_API}/accounts/{account_id}/locations/{location_id}/reviews"

    reviews: list[ReviewModel] = []
    page_token: Optional[str] = None

    while True:
        params: dict = {"pageSize": 50}
        if page_token:
            params["pageToken"] = page_token

        response = await client.get(base_url, params=params)

        if response.status_code != 200:
            raise GoogleAPIError(f"Failed to list reviews: {response.text}")

        data = response.json()

        for r in data.get("reviews", []):
            reviewer = r.get("reviewer", {})
            reply = r.get("reviewReply", {})
            star = r.get("starRating", "ONE")

            reviews.append(ReviewModel(
                store_id=store_id,
                google_review_id=r["reviewId"],
                author_name=reviewer.get("displayName", "Anonymous"),
                author_photo=reviewer.get("profilePhotoUrl"),
                rating=_STAR_RATING.get(star, 1.0),
                comment=r.get("comment"),
                review_date=_parse_date(r.get("createTime")),
                nb_likes=0,
                company_reply_text=reply.get("comment"),
                reply_date=_parse_date(reply.get("updateTime")) if reply else None,
            ))

        page_token = data.get("nextPageToken")
        if not page_token:
            break

    return reviews
