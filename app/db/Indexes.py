from motor.motor_asyncio import AsyncIOMotorDatabase
from app.db.Collections import Collections


async def create_indexes(db: AsyncIOMotorDatabase) -> None:
    """
    Create all MongoDB indexes at application startup.
    Indexes improve query performance and ensure data uniqueness.
    """

    # ──────────────────────────────────────────────
    # USERS
    # ──────────────────────────────────────────────
    await db[Collections.USERS].create_index(
        "user_email", unique=True    # one account per email
    )
    await db[Collections.USERS].create_index(
        "company_id"                 # fast lookup of users by company
    )

    # ──────────────────────────────────────────────
    # COMPANIES
    # ──────────────────────────────────────────────
    await db[Collections.COMPANIES].create_index(
        "email", unique=True, sparse=True   # unique only when email is set
    )
    await db[Collections.COMPANIES].create_index(
        "name"                       # fast search by company name
    )

    # ──────────────────────────────────────────────
    # EMAIL VERIFICATIONS
    # ──────────────────────────────────────────────
    await db[Collections.EMAIL_VERIFICATIONS].create_index(
        "user_id"                    # fast lookup by user
    )
    await db[Collections.EMAIL_VERIFICATIONS].create_index(
        "expires_at",                # auto-delete expired OTP codes
        expireAfterSeconds=0
    )

    # ──────────────────────────────────────────────
    # STORES
    # ──────────────────────────────────────────────
    await db[Collections.STORES].create_index(
        "company_id"                 # fast lookup of stores by company
    )
    await db[Collections.STORES].create_index(
        "google_location_id"         # fast lookup by Google Business ID
    )

    # ──────────────────────────────────────────────
    # REVIEWS
    # ──────────────────────────────────────────────
    await db[Collections.REVIEWS].create_index(
        "store_id"                   # fast lookup of reviews by store
    )
    await db[Collections.REVIEWS].create_index(
        "google_review_id", unique=True  # no duplicate reviews from Google
    )
    await db[Collections.REVIEWS].create_index(
        "review_date"                # fast sorting by date
    )

    # ──────────────────────────────────────────────
    # REVIEW ANALYSIS
    # ──────────────────────────────────────────────
    await db[Collections.REVIEW_ANALYSIS].create_index(
        "review_id", unique=True     # one analysis per review
    )

    # ──────────────────────────────────────────────
    # STORE SUMMARY
    # ──────────────────────────────────────────────
    await db[Collections.STORE_SUMMARY].create_index(
        "store_id", unique=True      # one summary per store
    )

    # ──────────────────────────────────────────────
    # AI CONVERSATIONS
    # ──────────────────────────────────────────────
    await db[Collections.AI_CONVERSATIONS].create_index(
        "user_id"                    # fast lookup of conversations by user
    )

    print("✅ All MongoDB indexes created successfully")