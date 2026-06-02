from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.ErrorCodes import GoogleErrorCode, google_error_response
from app.models.User import UserModel
from app.models.enums.google import GoogleTokenStatus
from app.repositories.GoogleTokenRepository import GoogleTokenRepository
from app.dto.google.ConnectionsDto import (
    ConnectionResponse,
    ConnectionsListResponse,
    DisconnectResponse,
)


class ConnectionsController:

    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db

    async def list_connections(self, current_user: UserModel) -> ConnectionsListResponse:
        """
        Return all Google connections for the user's company, regardless of status.
        The UI uses this to display and manage all connected accounts — including
        DISCONNECTED/REVOKED/ERROR so the user can see the full history and reactivate.
        """
        tokens = await GoogleTokenRepository(self.db).find_all_by_company(
            str(current_user.company_id)
        )

        connections = [
            ConnectionResponse(
                token_id=str(t._id),
                connection_type=t.connection_type.value,
                status=t.status.value,
                google_account_name=t.google_account_name,
                google_account_email=t.google_account_email,
                scopes=t.scopes,
                created_at=t.created_at,
                updated_at=t.updated_at,
                last_used_at=t.last_used_at,
                is_usable=t.is_usable(),
            )
            for t in tokens
        ]

        return ConnectionsListResponse(
            total=len(connections),
            connections=connections,
        )

    async def disconnect(
        self,
        current_user: UserModel,
        token_id: str,
    ) -> DisconnectResponse:
        """
        Soft-delete: set status to DISCONNECTED. The token stays in the database
        so the user can reactivate the same Google account via a new OAuth flow
        (OauthController.handle_callback detects the existing record and reactivates it).

        Multi-tenant guard: raises 404 (not 403) if the token belongs to another
        company — avoids leaking that the token_id exists.
        """
        repo = GoogleTokenRepository(self.db)
        token = await repo.find_by_id(token_id)

        if token is None:
            raise google_error_response(GoogleErrorCode.CONNECTION_NOT_FOUND, 404)

        if str(token.company_id) != str(current_user.company_id):
            raise google_error_response(GoogleErrorCode.CONNECTION_NOT_FOUND, 404)

        if token.status == GoogleTokenStatus.DISCONNECTED:
            raise google_error_response(GoogleErrorCode.ALREADY_DISCONNECTED, 400)

        await repo.update_status(
            token_id=token_id,
            status=GoogleTokenStatus.DISCONNECTED,
        )

        return DisconnectResponse(
            message="Connection disconnected successfully",
            token_id=token_id,
            new_status=GoogleTokenStatus.DISCONNECTED.value,
        )
