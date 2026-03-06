import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.encryption import decrypt_value, encrypt_value
from app.core.exceptions import BadRequestError, NotFoundError
from app.models.api_key import ApiKey
from app.schemas.api_key import ApiKeyCreate, ApiKeyResponse


async def create_api_key(db: AsyncSession, user_id: uuid.UUID, data: ApiKeyCreate) -> ApiKeyResponse:
    api_key = ApiKey(
        user_id=user_id,
        label=data.label,
        encrypted_key=encrypt_value(data.api_key),
        encrypted_secret=encrypt_value(data.api_secret),
        is_testnet=data.is_testnet,
    )
    db.add(api_key)
    await db.flush()

    return _to_response(api_key, data.api_key)


async def list_api_keys(db: AsyncSession, user_id: uuid.UUID) -> list[ApiKeyResponse]:
    result = await db.execute(select(ApiKey).where(ApiKey.user_id == user_id).order_by(ApiKey.created_at.desc()))
    keys = result.scalars().all()
    responses = []
    for key in keys:
        decrypted = decrypt_value(key.encrypted_key)
        responses.append(_to_response(key, decrypted))
    return responses


async def delete_api_key(db: AsyncSession, user_id: uuid.UUID, key_id: uuid.UUID) -> None:
    result = await db.execute(select(ApiKey).where(ApiKey.id == key_id, ApiKey.user_id == user_id))
    key = result.scalar_one_or_none()
    if not key:
        raise NotFoundError("API key not found")
    await db.delete(key)


async def get_decrypted_keys(db: AsyncSession, user_id: uuid.UUID) -> tuple[str, str] | None:
    """Get decrypted API key and secret for trading engine use."""
    result = await db.execute(
        select(ApiKey).where(ApiKey.user_id == user_id, ApiKey.is_active == True).limit(1)
    )
    key = result.scalar_one_or_none()
    if not key:
        return None
    return decrypt_value(key.encrypted_key), decrypt_value(key.encrypted_secret)


def _to_response(key: ApiKey, decrypted_key: str) -> ApiKeyResponse:
    masked = decrypted_key[:4] + "..." + decrypted_key[-4:] if len(decrypted_key) > 8 else "****"
    return ApiKeyResponse(
        id=key.id,
        label=key.label,
        masked_key=masked,
        is_testnet=key.is_testnet,
        is_active=key.is_active,
        permissions=key.permissions,
        last_validated=key.last_validated,
        created_at=key.created_at,
    )
