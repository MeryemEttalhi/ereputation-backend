from datetime import datetime, timedelta
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.Review import ReviewModel
from app.repositories.ReviewRepository import ReviewRepository

# ──────────────────────────────────────────────
# Fake reviews used to seed and test without Google API
# Phase 2 : replace with GoogleBusinessService
# ──────────────────────────────────────────────

MOCK_REVIEWS_TEMPLATE = [
    {
        "google_review_id": "mock-review-001",
        "author_name": "Sophie Martin",
        "author_photo": "https://lh3.googleusercontent.com/a/mock001",
        "rating": 5.0,
        "comment": "Accueil très professionnel, service impeccable. Je recommande vivement !",
        "language": "fr",
        "nb_likes": 3,
        "days_ago": 2,
    },
    {
        "google_review_id": "mock-review-002",
        "author_name": "Karim Benali",
        "author_photo": None,
        "rating": 2.0,
        "comment": "Attente trop longue, personnel peu attentif. Déçu de ma visite.",
        "language": "fr",
        "nb_likes": 1,
        "days_ago": 5,
    },
    {
        "google_review_id": "mock-review-003",
        "author_name": "Emma Dupont",
        "author_photo": "https://lh3.googleusercontent.com/a/mock003",
        "rating": 4.0,
        "comment": "Bonne expérience globale, quelques petits détails à améliorer.",
        "language": "fr",
        "nb_likes": 0,
        "days_ago": 10,
    },
    {
        "google_review_id": "mock-review-004",
        "author_name": "James Wright",
        "author_photo": "https://lh3.googleusercontent.com/a/mock004",
        "rating": 5.0,
        "comment": "Excellent service, very friendly staff. Will definitely come back!",
        "language": "en",
        "nb_likes": 7,
        "days_ago": 15,
    },
    {
        "google_review_id": "mock-review-005",
        "author_name": "Nadia Okafor",
        "author_photo": None,
        "rating": 3.0,
        "comment": "Service correct mais sans plus. Rien d'exceptionnel.",
        "language": "fr",
        "nb_likes": 0,
        "days_ago": 20,
    },
]


def _build_reviews(store_id: str) -> list[ReviewModel]:
    """Build mock ReviewModel objects for a given store"""
    now = datetime.utcnow()
    reviews = []

    for i, data in enumerate(MOCK_REVIEWS_TEMPLATE):
        review = ReviewModel(
            store_id=ObjectId(store_id),
            google_review_id=f"{data['google_review_id']}-{store_id[:6]}",
            author_name=data["author_name"],
            author_photo=data.get("author_photo"),
            rating=data["rating"],
            comment=data.get("comment"),
            review_date=now - timedelta(days=data["days_ago"]),
            language=data.get("language"),
            nb_likes=data.get("nb_likes", 0),
            is_analyzed=False,
        )
        reviews.append(review)

    return reviews


async def seed_mock_reviews(store_id: str, db: AsyncIOMotorDatabase) -> list[ReviewModel]:
    """
    Insert mock reviews for a store if none exist yet.
    Called once during development to populate the database.
    """
    review_repo = ReviewRepository(db)

    existing = await review_repo.find_by_store(store_id)
    if existing:
        return existing

    reviews = _build_reviews(store_id)
    await review_repo.create_many(reviews)
    return reviews


async def get_reviews(store_id: str, db: AsyncIOMotorDatabase) -> list[ReviewModel]:
    """Return all reviews for a store"""
    review_repo = ReviewRepository(db)
    return await review_repo.find_by_store(store_id)


async def get_review(review_id: str, db: AsyncIOMotorDatabase) -> ReviewModel | None:
    """Return a single review by ID"""
    review_repo = ReviewRepository(db)
    return await review_repo.find_by_id(review_id)
