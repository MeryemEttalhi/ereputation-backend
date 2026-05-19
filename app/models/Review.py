from datetime import datetime
from typing import Optional
from bson import ObjectId


class SentimentLabel(str):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class ReviewModel:
    """
    MongoDB Collection : reviews
    Represents a single Google review for a Store.
    google_review_id is the key to sync with Google Business API later.
    sentiment_label and is_analyzed are filled in Week 3 (AI analysis).
    """

    def __init__(
        self,
        store_id: ObjectId,
        google_review_id: str,
        author_name: str,
        rating: float,
        author_photo: Optional[str] = None,
        comment: Optional[str] = None,
        review_date: Optional[datetime] = None,
        language: Optional[str] = None,
        nb_likes: int = 0,
        company_reply_text: Optional[str] = None,
        reply_date: Optional[datetime] = None,
        sentiment_label: Optional[str] = None,      # filled in Week 3
        is_analyzed: bool = False,                   # True after AI analysis
        created_at: Optional[datetime] = None,
        _id: Optional[ObjectId] = None,
    ):
        self._id = _id or ObjectId()
        self.store_id = store_id
        self.google_review_id = google_review_id    # Phase 2 : Google Business link
        self.author_name = author_name
        self.author_photo = author_photo
        self.rating = rating
        self.comment = comment
        self.review_date = review_date or datetime.utcnow()
        self.language = language
        self.nb_likes = nb_likes
        self.company_reply_text = company_reply_text
        self.reply_date = reply_date
        self.sentiment_label = sentiment_label
        self.is_analyzed = is_analyzed
        self.created_at = created_at or datetime.utcnow()

    def to_dict(self) -> dict:
        """Convert ReviewModel to dictionary to save in MongoDB"""
        return {
            "_id": self._id,
            "store_id": self.store_id,
            "google_review_id": self.google_review_id,
            "author_name": self.author_name,
            "author_photo": self.author_photo,
            "rating": self.rating,
            "comment": self.comment,
            "review_date": self.review_date,
            "language": self.language,
            "nb_likes": self.nb_likes,
            "company_reply_text": self.company_reply_text,
            "reply_date": self.reply_date,
            "sentiment_label": self.sentiment_label,
            "is_analyzed": self.is_analyzed,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ReviewModel":
        """Convert MongoDB dictionary to ReviewModel"""
        return cls(
            _id=data.get("_id"),
            store_id=data["store_id"],
            google_review_id=data["google_review_id"],
            author_name=data["author_name"],
            author_photo=data.get("author_photo"),
            rating=data["rating"],
            comment=data.get("comment"),
            review_date=data.get("review_date"),
            language=data.get("language"),
            nb_likes=data.get("nb_likes", 0),
            company_reply_text=data.get("company_reply_text"),
            reply_date=data.get("reply_date"),
            sentiment_label=data.get("sentiment_label"),
            is_analyzed=data.get("is_analyzed", False),
            created_at=data.get("created_at"),
        )
