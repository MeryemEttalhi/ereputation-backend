import logging
from datetime import datetime, timezone, timedelta

from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.ErrorCodes import GoogleErrorCode, google_error_response
from app.core.exceptions import GoogleAuthError, GoogleInvalidStateError, GoogleAPIError
from app.models.GoogleToken import GoogleTokenModel
from app.models.enums.google import GoogleConnectionType, GoogleTokenStatus
from app.models.User import UserModel
from app.repositories.UserRepository import UserRepository
from app.repositories.GoogleTokenRepository import GoogleTokenRepository
from app.services.google.OauthService import (
    build_consent_url,
    exchange_authorization_code,
    fetch_google_userinfo,
    SCOPES,
)
from app.services.google.GoogleHttpClient import GoogleHttpClient
from app.services.google.AccountService import fetch_business_accounts
from app.dto.google.OauthDto import OauthConsentUrlResponse, OauthCallbackResponse, ConnectedAccount

logger = logging.getLogger(__name__)


class OauthController:

    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def consent_url(self, current_user: UserModel) -> OauthConsentUrlResponse:
        # TODO: catch specific exceptions (RedisError, etc.) instead of bare Exception
        try:
            url, state = await build_consent_url(user_id=str(current_user._id))
        except Exception as e:
            raise google_error_response(GoogleErrorCode.CONSENT_URL_FAILED, 500, str(e))
        return OauthConsentUrlResponse(auth_url=url, state=state)

    async def handle_callback(self, code: str, state: str) -> OauthCallbackResponse:
        # ── 1. Exchange authorization code for tokens ──────────────────────────
        try:
            token_data = await exchange_authorization_code(code, state)
        except GoogleInvalidStateError as e:
            raise google_error_response(GoogleErrorCode.INVALID_CSRF_STATE, 400, str(e))
        except GoogleAuthError as e:
            raise google_error_response(GoogleErrorCode.OAUTH_EXCHANGE_FAILED, 502, str(e))

        # ── 2. Recover user to get company_id ─────────────────────────────────
        user = await UserRepository(self.db).find_by_id(token_data["user_id"])
        if user is None:
            raise google_error_response(GoogleErrorCode.USER_NOT_FOUND, 401)

        # ── 3. Fetch Google user info (email) — non-blocking failure ──────────
        google_email: str | None = None
        try:
            user_info = await fetch_google_userinfo(token_data["access_token"])
            google_email = user_info.email
        except GoogleAPIError as e:
            logger.warning("Failed to fetch Google userinfo: %s", e)

        # ── 4. Fetch Business Profile accounts ────────────────────────────────
        try:
            accounts = await fetch_business_accounts(GoogleHttpClient(token_data["access_token"]))
        except GoogleAPIError as e:
            raise google_error_response(GoogleErrorCode.GOOGLE_API_ERROR, 502, str(e))

        if not accounts:
            raise google_error_response(GoogleErrorCode.NO_BUSINESS_PROFILE, 400)

        # ── 5. Upsert one token per Business Profile account ──────────────────
        repo = GoogleTokenRepository(self.db)
        expires_at = datetime.now(timezone.utc) + timedelta(seconds=token_data["expires_in"])
        connected_accounts: list[ConnectedAccount] = []

        for account in accounts:
            account_name: str = account["name"]

            existing = await repo.find_by_company_account_and_type(
                company_id=str(user.company_id),
                google_account_name=account_name,
                connection_type=GoogleConnectionType.BUSINESS_PROFILE,
            )

            if existing is None:
                token = GoogleTokenModel(
                    company_id=user.company_id,
                    user_id=user._id,
                    connection_type=GoogleConnectionType.BUSINESS_PROFILE,
                    status=GoogleTokenStatus.ACTIVE,
                    access_token=token_data["access_token"],
                    refresh_token=token_data.get("refresh_token"),
                    token_type="Bearer",
                    expires_at=expires_at,
                    google_account_name=account_name,
                    google_account_email=google_email,
                    scopes=SCOPES,
                    created_at=datetime.now(timezone.utc),
                    updated_at=datetime.now(timezone.utc),
                )
                await repo.create(token)
                connected_accounts.append(ConnectedAccount(
                    token_id=str(token._id),
                    google_account_name=account_name,
                    google_account_email=google_email,
                    was_reactivated=False,
                ))
            else:
                # Preserve the existing refresh_token if Google did not issue a new one.
                new_refresh_token = token_data.get("refresh_token") or existing.refresh_token
                await repo.update_full(
                    token_id=str(existing._id),
                    access_token=token_data["access_token"],
                    refresh_token=new_refresh_token,
                    expires_at=expires_at,
                    google_account_email=google_email,
                    scopes=SCOPES,
                )
                connected_accounts.append(ConnectedAccount(
                    token_id=str(existing._id),
                    google_account_name=account_name,
                    google_account_email=google_email,
                    was_reactivated=existing.status != GoogleTokenStatus.ACTIVE,
                ))

        # ── 6. Return response ────────────────────────────────────────────────
        return OauthCallbackResponse(
            message=f"{len(connected_accounts)} Google Business account(s) connected successfully",
            connected_accounts=connected_accounts,
            total_accounts=len(connected_accounts),
        )
