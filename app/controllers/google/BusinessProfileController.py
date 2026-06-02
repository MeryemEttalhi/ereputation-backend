import logging

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.ErrorCodes import GoogleErrorCode, google_error_response
from app.core.exceptions import (
    GoogleAPIError,
    GoogleAuthError,
    GoogleTokenNotFoundError,
    GoogleTokenExpiredError,
    MultipleGoogleTokensFoundError,
)
from app.models.enums.google import GoogleConnectionType
from app.models.User import UserModel
from app.repositories.StoreRepository import StoreRepository
from app.repositories.ReviewRepository import ReviewRepository
from app.services.google.TokenService import TokenService
from app.services.google.GoogleHttpClient import GoogleHttpClient
from app.services.google.LocationService import fetch_business_locations
from app.services.google.ReviewService import fetch_reviews_for_location
from app.dto.google.BusinessProfileDto import BusinessProfileSyncResponse

logger = logging.getLogger(__name__)


class BusinessProfileController:

    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def sync(self, current_user: UserModel, token_id: str) -> BusinessProfileSyncResponse:
        company_id = str(current_user.company_id)

        # ── Get valid access token (auto-refresh if expired) ──
        try:
            valid_token = await TokenService(self.db).get_valid_token(
                company_id=company_id,
                connection_type=GoogleConnectionType.BUSINESS_PROFILE,
                token_id=token_id,
            )
        except GoogleTokenNotFoundError as e:
            raise google_error_response(GoogleErrorCode.TOKEN_NOT_FOUND, 404, str(e))
        except GoogleTokenExpiredError as e:
            raise google_error_response(GoogleErrorCode.TOKEN_EXPIRED_NO_REFRESH, 400, str(e))
        except MultipleGoogleTokensFoundError as e:
            raise google_error_response(GoogleErrorCode.MULTIPLE_TOKENS_FOUND, 400, str(e))
        except GoogleAuthError as e:
            raise google_error_response(GoogleErrorCode.TOKEN_REFRESH_FAILED, 502, str(e))

        if not valid_token.google_account_name:
            raise google_error_response(GoogleErrorCode.ACCOUNT_NOT_CONFIGURED, 400)

        client = GoogleHttpClient(valid_token.access_token)
        account_name = valid_token.google_account_name
        store_repo = StoreRepository(self.db)
        review_repo = ReviewRepository(self.db)
        stores_synced = 0
        reviews_synced = 0

        # ── Fetch and upsert locations ──────────────────────────────────────
        try:
            stores = await fetch_business_locations(
                client=client,
                account_name=account_name,
                company_id=company_id,
                google_token_id=ObjectId(valid_token.token_id),
            )
        except GoogleAPIError as e:
            raise google_error_response(GoogleErrorCode.GOOGLE_API_ERROR, 502, str(e))

        for store in stores:
            existing = await store_repo.find_by_token_and_location(
                token_id=valid_token.token_id,
                location_id=store.google_location_id,
            )
            if existing is None:
                await store_repo.create(store)
                store_id = store._id
                stores_synced += 1
            else:
                store_id = existing._id

            # ── Fetch and deduplicate reviews for this location ──────────────
            try:
                reviews = await fetch_reviews_for_location(
                    client, account_name, store.google_location_id, store_id
                )
            except GoogleAPIError as e:
                logger.warning(
                    "Failed to fetch reviews for store '%s' (%s): %s",
                    store.name, store.google_location_id, e,
                )
                continue

            for review in reviews:
                if not await review_repo.google_review_id_exists(review.google_review_id):
                    await review_repo.create(review)
                    reviews_synced += 1

        return BusinessProfileSyncResponse(
            message="Sync completed successfully",
            token_id=valid_token.token_id,
            google_account_name=valid_token.google_account_name,
            google_account_email=valid_token.google_account_email,
            stores_synced=stores_synced,
            reviews_synced=reviews_synced,
        )
