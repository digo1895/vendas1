from cryptography.fernet import Fernet

from app.config import settings

_fernet: Fernet | None = None


def _get_fernet() -> Fernet:
    global _fernet
    if _fernet is None:
        key = settings.api_key_encryption_key.encode()
        _fernet = Fernet(key)
    return _fernet


def encrypt_value(plaintext: str) -> bytes:
    return _get_fernet().encrypt(plaintext.encode())


def decrypt_value(encrypted: bytes) -> str:
    return _get_fernet().decrypt(encrypted).decode()
