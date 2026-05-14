import os
from pathlib import Path
from dotenv import load_dotenv

# ──────────────────────────────────────────────
# Détection de l'environnement
# ──────────────────────────────────────────────
APP_ENV = os.getenv("APP_ENV", "local")  # local | dev | prod

# Chemin vers le bon fichier .env
BASE_DIR = Path(__file__).resolve().parent.parent.parent  # racine du projet
ENV_FILE = BASE_DIR / "envs" / f".env.{APP_ENV}"

# Chargement du bon fichier .env
if ENV_FILE.exists():
    load_dotenv(dotenv_path=ENV_FILE, override=False)
else:
    # Fallback : .env à la racine (sécurité)
    load_dotenv(override=False)


class Settings:
    # ──────────────────────────────────────────────
    # Application
    # ──────────────────────────────────────────────
    APP_NAME: str = "E-Reputation API"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = APP_ENV
    DEBUG: bool = APP_ENV != "prod"

    # ──────────────────────────────────────────────
    # MongoDB
    # ──────────────────────────────────────────────
    MONGO_URL: str = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    DB_NAME: str = os.getenv("DB_NAME", "ereputation")

    # ──────────────────────────────────────────────
    # JWT
    # ──────────────────────────────────────────────
    SECRET_KEY: str = os.getenv("SECRET_KEY", "")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

    # ──────────────────────────────────────────────
    # Redis
    # ──────────────────────────────────────────────
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")

    # ──────────────────────────────────────────────
    # Gmail SMTP
    # ──────────────────────────────────────────────
    MAIL_USERNAME: str = os.getenv("MAIL_USERNAME", "")
    MAIL_PASSWORD: str = os.getenv("MAIL_PASSWORD", "")
    MAIL_FROM: str = os.getenv("MAIL_FROM", "")
    MAIL_FROM_NAME: str = os.getenv("MAIL_FROM_NAME", "E-Reputation")
    MAIL_PORT: int = int(os.getenv("MAIL_PORT", "587"))
    MAIL_SERVER: str = os.getenv("MAIL_SERVER", "smtp.gmail.com")
    MAIL_STARTTLS: bool = os.getenv("MAIL_STARTTLS", "True") == "True"
    MAIL_SSL_TLS: bool = os.getenv("MAIL_SSL_TLS", "False") == "True"

    def __post_init__(self):
        # Validation critique en prod
        if self.APP_ENV == "prod" and not self.SECRET_KEY:
            raise ValueError("SECRET_KEY must be set in production")


# Single instance used across the entire application
settings = Settings()