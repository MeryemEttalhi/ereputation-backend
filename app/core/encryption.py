from cryptography.fernet import Fernet, MultiFernet

from app.core.Config import settings


def _get_fernet() -> MultiFernet:
    # MultiFernet with a single key behaves identically to bare Fernet.
    # Using it now makes key rotation trivial later: add the new key as
    # the first element and keep the old one(s) for decryption of legacy data.
    return MultiFernet([Fernet(settings.FERNET_KEY.encode())])


def encrypt_value(plaintext: str) -> str:
    """Encrypt a string using Fernet symmetric encryption. Returns a URL-safe base64 token."""
    return _get_fernet().encrypt(plaintext.encode()).decode()


def decrypt_value(ciphertext: str) -> str:
    """Decrypt a Fernet token. Returns the original plaintext string."""
    return _get_fernet().decrypt(ciphertext.encode()).decode()
