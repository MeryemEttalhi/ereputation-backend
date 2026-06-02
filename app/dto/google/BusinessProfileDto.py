from pydantic import BaseModel, ConfigDict


class BusinessProfileSyncResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    message: str
    token_id: str
    google_account_name: str
    google_account_email: str | None = None
    stores_synced: int
    reviews_synced: int
