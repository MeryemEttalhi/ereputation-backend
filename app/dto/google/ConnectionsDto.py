from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ConnectionResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    token_id: str
    connection_type: str
    status: str
    google_account_name: str | None
    google_account_email: str | None
    scopes: list[str]
    created_at: datetime
    updated_at: datetime
    last_used_at: datetime | None
    is_usable: bool


class ConnectionsListResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    total: int
    connections: list[ConnectionResponse]


class DisconnectResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    message: str
    token_id: str
    new_status: str
