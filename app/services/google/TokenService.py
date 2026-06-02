import logging
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.exceptions import (
    GoogleAuthError,
    GoogleTokenNotFoundError,
    GoogleTokenExpiredError,
    MultipleGoogleTokensFoundError,
)
from app.models.enums.google import GoogleConnectionType, GoogleTokenStatus
from app.repositories.GoogleTokenRepository import GoogleTokenRepository
from app.services.google.OauthService import refresh_access_token

logger = logging.getLogger(__name__)


@dataclass
class ValidToken:
    token_id: str
    access_token: str
    google_account_name: str | None
    google_account_email: str | None


class TokenService:

    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def get_valid_token(
        self,
        company_id: str,
        connection_type: GoogleConnectionType,
        token_id: str | None = None,
    ) -> ValidToken:
        """
        Return a valid, ready-to-use token for the given company and connection type.

        Token resolution strategy
        ─────────────────────────
        • token_id provided  → fetch that exact token. Raises GoogleTokenNotFoundError
          if not found, if it belongs to a different company (same error — no information
          leakage), or if its connection_type does not match.

        • token_id = None, 1 active token found  → that token is returned automatically.

        • token_id = None, multiple active tokens found  → raises
          MultipleGoogleTokensFoundError. The caller must specify which account to use.

        • token_id = None, no active token found  → raises GoogleTokenNotFoundError.

        Status guard
        ────────────
        Tokens with status REVOKED, DISCONNECTED, or ERROR are treated as non-existent
        from the caller's perspective — GoogleTokenNotFoundError is raised so the caller
        knows the user must re-authenticate.

        Expiry and refresh
        ──────────────────
        If the token is ACTIVE but expired:
        • No refresh_token → status set to EXPIRED in DB, raises GoogleTokenExpiredError.
        • refresh_token present → transparent refresh via OauthService. On success,
          update_tokens (resets status to ACTIVE) and update_last_used_at are called.
          On failure, status is set to ERROR with last_error populated, then
          GoogleAuthError is re-raised.

        Side effects
        ────────────
        • update_last_used_at is called on every successful return (fresh or refreshed).
        • update_status(EXPIRED) is called when the token is expired with no refresh_token.
        • update_status(ERROR) is called when a refresh attempt fails.
        • update_tokens is called after a successful refresh (also resets status to ACTIVE).

        Raises
        ──────
        GoogleTokenNotFoundError        — no usable token found (see cases above).
        GoogleTokenExpiredError         — expired, no refresh_token available.
        MultipleGoogleTokensFoundError  — multiple active tokens, caller must specify token_id.
        GoogleAuthError                 — Google refresh call failed (propagated as-is).
        """
        repo = GoogleTokenRepository(self.db)

        # ── Step 1: Resolve the token ──────────────────────────────────────────

        if token_id is not None:
            token = await repo.find_by_id(token_id)

            # Multi-tenant guard: same error shape whether token is missing or belongs
            # to another company — avoids leaking that the token exists elsewhere.
            if (
                token is None
                or str(token.company_id) != company_id
                or token.connection_type != connection_type
            ):
                raise GoogleTokenNotFoundError(
                    f"No {connection_type.value} token found with id {token_id} "
                    f"for company {company_id}."
                )
        else:
            tokens = await repo.find_active_by_company_and_type(company_id, connection_type)

            if len(tokens) == 0:
                raise GoogleTokenNotFoundError(
                    f"No active {connection_type.value} token found for company {company_id}. "
                    "Please connect a Google account first."
                )
            if len(tokens) > 1:
                raise MultipleGoogleTokensFoundError(
                    f"Multiple active {connection_type.value} tokens found for this company. "
                    "Please specify which one via token_id parameter."
                )
            token = tokens[0]

        # ── Step 2: Status guard ───────────────────────────────────────────────

        if token.status in (
            GoogleTokenStatus.REVOKED,
            GoogleTokenStatus.DISCONNECTED,
            GoogleTokenStatus.ERROR,
        ):
            raise GoogleTokenNotFoundError(
                f"Token {token._id} is {token.status.value} and cannot be used. "
                "Please re-authenticate."
            )

        # ── Step 3: Expiry check and transparent refresh ───────────────────────

        if token.is_usable():
            await repo.update_last_used_at(str(token._id))
            return ValidToken(
                token_id=str(token._id),
                access_token=token.access_token,
                google_account_name=token.google_account_name,
                google_account_email=token.google_account_email,
            )

        # Token is ACTIVE but expired — attempt refresh
        if not token.refresh_token:
            await repo.update_status(str(token._id), GoogleTokenStatus.EXPIRED)
            raise GoogleTokenExpiredError(
                "Token expired and no refresh token available. Please re-authenticate."
            )

        try:
            new_tokens = await refresh_access_token(token.refresh_token)
        except GoogleAuthError as e:
            logger.error("Token refresh failed for token %s: %s", token._id, e)
            await repo.update_status(
                str(token._id),
                GoogleTokenStatus.ERROR,
                last_error=str(e),
            )
            raise

        expires_at = datetime.now(timezone.utc) + timedelta(seconds=new_tokens["expires_in"])
        await repo.update_tokens(str(token._id), new_tokens["access_token"], expires_at)
        await repo.update_last_used_at(str(token._id))
        logger.info("Refreshed access_token for token %s", token._id)

        return ValidToken(
            token_id=str(token._id),
            access_token=new_tokens["access_token"],
            google_account_name=token.google_account_name,
            google_account_email=token.google_account_email,
        )
