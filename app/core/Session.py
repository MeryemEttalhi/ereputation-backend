from typing import Optional
import redis

from app.core.Config import settings


_redis = redis.from_url(settings.REDIS_URL, decode_responses=True)

SESSION_TTL = 600  # 10 minutes — durée du flow d'inscription


def create_session(session_token: str, user_id: str) -> None:
    """
    Save user_id in memory after step 1.
    session_token is returned to frontend to identify the session.
    """
    _redis.setex(session_token, SESSION_TTL, user_id)
    print(f"✅ Session created for user {user_id}")


def get_session(session_token: str) -> Optional[str]:
    """
    Get user_id from session using session_token.
    Returns user_id if found, None if session does not exist.
    """
    return _redis.get(session_token)


def delete_session(session_token: str) -> None:
    """
    Delete session after step 4 (registration complete).
    """
    _redis.delete(session_token)
    print(f"✅ Session deleted : {session_token}")
