# MongoDB collection schemas
# Defines all fields for each collection based on the diagram
# These are used as reference and for database initialization


# ──────────────────────────────────────────────
# COMPANIES
# ──────────────────────────────────────────────
COMPANY_SCHEMA = {
    "_id": "ObjectId",           # auto-generated MongoDB ID
    "name": "string",            # company name - required
    "email": "string",           # company email - optional - unique
    "phone": "string",           # company phone - optional
    "address": "string",         # company address - optional
    "country": "string",         # company country - optional
    "logo_url": "string",        # company logo URL - optional
    "created_at": "datetime",    # auto-generated creation date
}


# ──────────────────────────────────────────────
# USERS
# ──────────────────────────────────────────────
USER_SCHEMA = {
    "_id": "ObjectId",           # auto-generated MongoDB ID
    "company_id": "ObjectId",    # reference to companies collection - required
    "first_name": "string",      # user first name - required
    "last_name": "string",       # user last name - required
    "user_email": "string",      # user email - required - unique
    "phone": "string",           # user phone - optional
    "hashed_password": "string", # bcrypt hashed password - required
    "role": "string",            # admin / manager / employee / custom
    "email_verified": "bool",    # False by default, True after OTP verification
    "status": "string",          # pending / active / inactive
    "last_login": "datetime",    # last login date - optional
    "created_at": "datetime",    # auto-generated creation date
    "updated_at": "datetime",    # auto-updated on every change
}


# ──────────────────────────────────────────────
# EMAIL VERIFICATIONS
# ──────────────────────────────────────────────
EMAIL_VERIFICATION_SCHEMA = {
    "_id": "ObjectId",           # auto-generated MongoDB ID
    "user_id": "ObjectId",       # reference to users collection - required
    "verification_code": "string", # 6-digit OTP code - required
    "expires_at": "datetime",    # expiration date (10 minutes after creation)
    "used": "bool",              # False by default, True after verification
    "created_at": "datetime",    # auto-generated creation date
}


# ──────────────────────────────────────────────
# STORES
# ──────────────────────────────────────────────
STORE_SCHEMA = {
    "_id": "ObjectId",           # auto-generated MongoDB ID
    "company_id": "ObjectId",    # reference to companies collection - required
    "name": "string",            # store name - required
    "address": "string",         # store address - optional
    "country": "string",         # store country - optional
    "phone": "string",           # store phone - optional
    "latitude": "float",         # GPS latitude - optional
    "longitude": "float",        # GPS longitude - optional
    "average_rating": "float",   # average Google rating (1-5)
    "total_reviews": "int",      # total number of reviews
    "google_location_id": "string", # Google Business location ID - optional
    "created_at": "datetime",    # auto-generated creation date
}


# ──────────────────────────────────────────────
# REVIEWS
# ──────────────────────────────────────────────
REVIEW_SCHEMA = {
    "_id": "ObjectId",           # auto-generated MongoDB ID
    "store_id": "ObjectId",      # reference to stores collection - required
    "google_review_id": "string", # unique Google review ID - required
    "author_name": "string",     # reviewer name
    "author_photo": "string",    # reviewer photo URL - optional
    "rating": "float",           # rating (1-5) - required
    "comment": "string",         # review text - optional
    "review_date": "datetime",   # date of the review
    "language": "string",        # review language (fr, en, ar...)
    "nb_likes": "int",           # number of likes on the review
    "company_reply_text": "string", # company reply to the review - optional
    "reply_date": "datetime",    # date of the company reply - optional
    "sentiment_label": "string", # positive / negative / neutral
    "is_analyzed": "bool",       # False by default, True after AI analysis
}


# ──────────────────────────────────────────────
# REVIEW ANALYSIS
# ──────────────────────────────────────────────
REVIEW_ANALYSIS_SCHEMA = {
    "_id": "ObjectId",           # auto-generated MongoDB ID
    "review_id": "ObjectId",     # reference to reviews collection - required
    "sentiment": "string",       # positive / negative / neutral
    "sentiment_score": "float",  # sentiment score (0 to 1)
    "summary": "string",         # AI generated summary of the review
    "emotion": "string",         # joy / anger / sadness / surprise...
    "themes": "string",          # detected themes (service, food, price...)
    "analyzed_at": "datetime",   # date of the analysis
}


# ──────────────────────────────────────────────
# STORE SUMMARY
# ──────────────────────────────────────────────
STORE_SUMMARY_SCHEMA = {
    "_id": "ObjectId",           # auto-generated MongoDB ID
    "store_id": "ObjectId",      # reference to stores collection - required
    "global_summary": "string",  # AI generated global summary
    "strengths": "string",       # detected strengths of the store
    "weaknesses": "string",      # detected weaknesses of the store
    "reputation_score": "float", # global reputation score (0 to 10)
    "generated_at": "datetime",  # date the summary was generated
}


# ──────────────────────────────────────────────
# AI CONVERSATIONS
# ──────────────────────────────────────────────
AI_CONVERSATION_SCHEMA = {
    "_id": "ObjectId",           # auto-generated MongoDB ID
    "user_id": "ObjectId",       # reference to users collection - required
    "role": "string",            # user / assistant
    "content": "string",         # message content
    "message_date": "datetime",  # date of the message
}