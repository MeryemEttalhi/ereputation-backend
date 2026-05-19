from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict

from app.models.Review import ReviewModel


# ──────────────────────────────────────────────
# RESPONSE — what the API returns
# Reviews come from Google / mock, never from frontend input
# ──────────────────────────────────────────────

class ReviewResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    store_id: str
    google_review_id: str
    author_name: str
    author_photo: Optional[str]
    rating: float
    comment: Optional[str]
    review_date: datetime
    language: Optional[str]
    nb_likes: int
    company_reply_text: Optional[str]
    reply_date: Optional[datetime]
    sentiment_label: Optional[str]      # None until Week 3 AI analysis
    is_analyzed: bool

    @classmethod
    def from_model(cls, review: ReviewModel) -> "ReviewResponse":
        """Convert ReviewModel to ReviewResponse — ObjectId fields become strings"""
        return cls(
            id=str(review._id),
            store_id=str(review.store_id),
            google_review_id=review.google_review_id,
            author_name=review.author_name,
            author_photo=review.author_photo,
            rating=review.rating,
            comment=review.comment,
            review_date=review.review_date,
            language=review.language,
            nb_likes=review.nb_likes,
            company_reply_text=review.company_reply_text,
            reply_date=review.reply_date,
            sentiment_label=review.sentiment_label,
            is_analyzed=review.is_analyzed,
        )
