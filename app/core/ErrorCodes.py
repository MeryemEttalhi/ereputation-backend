from enum import Enum


class GoogleErrorCode(str, Enum):
    # OAuth
    CONSENT_URL_FAILED = "CONSENT_URL_FAILED"
    INVALID_CSRF_STATE = "INVALID_CSRF_STATE"
    OAUTH_EXCHANGE_FAILED = "OAUTH_EXCHANGE_FAILED"
    USER_NOT_FOUND = "USER_NOT_FOUND"
    NO_BUSINESS_PROFILE = "NO_BUSINESS_PROFILE"
    GOOGLE_API_ERROR = "GOOGLE_API_ERROR"
    # Token
    TOKEN_NOT_FOUND = "TOKEN_NOT_FOUND"
    TOKEN_EXPIRED_NO_REFRESH = "TOKEN_EXPIRED_NO_REFRESH"
    TOKEN_UNUSABLE = "TOKEN_UNUSABLE"
    TOKEN_REFRESH_FAILED = "TOKEN_REFRESH_FAILED"
    MULTIPLE_TOKENS_FOUND = "MULTIPLE_TOKENS_FOUND"
    ACCOUNT_NOT_CONFIGURED = "ACCOUNT_NOT_CONFIGURED"
    # Connections
    CONNECTION_NOT_FOUND = "CONNECTION_NOT_FOUND"
    ALREADY_DISCONNECTED = "ALREADY_DISCONNECTED"


GOOGLE_ERROR_MESSAGES = {
    GoogleErrorCode.CONSENT_URL_FAILED: "Impossible de générer l'URL de connexion Google. Réessayez.",
    GoogleErrorCode.INVALID_CSRF_STATE: "Session de connexion invalide ou expirée. Recommencez le flow OAuth.",
    GoogleErrorCode.OAUTH_EXCHANGE_FAILED: "L'échange du code d'autorisation avec Google a échoué. Réessayez.",
    GoogleErrorCode.USER_NOT_FOUND: "Utilisateur introuvable. Reconnectez-vous à l'application.",
    GoogleErrorCode.NO_BUSINESS_PROFILE: "Aucun Google Business Profile trouvé pour ce compte Google. Créez-en un sur business.google.com ou connectez un autre compte.",
    GoogleErrorCode.GOOGLE_API_ERROR: "L'API Google Business est temporairement indisponible. Réessayez dans quelques minutes.",
    GoogleErrorCode.TOKEN_NOT_FOUND: "Connexion Google introuvable. Veuillez reconnecter votre compte Google.",
    GoogleErrorCode.TOKEN_EXPIRED_NO_REFRESH: "Session Google expirée et non renouvelable. Veuillez vous reconnecter via Google.",
    GoogleErrorCode.TOKEN_UNUSABLE: "Ce compte Google est révoqué ou déconnecté. Veuillez le reconnecter.",
    GoogleErrorCode.TOKEN_REFRESH_FAILED: "Impossible de renouveler la session Google. Veuillez vous reconnecter.",
    GoogleErrorCode.MULTIPLE_TOKENS_FOUND: "Plusieurs comptes Google sont connectés. Précisez lequel utiliser via token_id.",
    GoogleErrorCode.ACCOUNT_NOT_CONFIGURED: "Ce compte Google n'est pas correctement configuré. Veuillez vous reconnecter.",
    GoogleErrorCode.CONNECTION_NOT_FOUND: "Connexion Google introuvable.",
    GoogleErrorCode.ALREADY_DISCONNECTED: "Ce compte Google est déjà déconnecté.",
}


def google_error_response(code: GoogleErrorCode, status_code: int, detail: str = None):
    from fastapi import HTTPException
    return HTTPException(
        status_code=status_code,
        detail={
            "error_code": code.value,
            "message": GOOGLE_ERROR_MESSAGES[code],
            "debug": detail or "",
        },
    )
