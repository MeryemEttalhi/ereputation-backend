from pydantic import BaseModel, ConfigDict


class OauthConsentUrlResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    auth_url: str
    state: str


class ConnectedAccount(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    token_id: str
    google_account_name: str
    google_account_email: str | None = None
    was_reactivated: bool


class OauthCallbackResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    message: str
    connected_accounts: list[ConnectedAccount]
    total_accounts: int
