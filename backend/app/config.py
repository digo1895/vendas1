from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://vendas1:devpassword@db:5432/vendas1"

    # Redis
    redis_url: str = "redis://redis:6379/0"

    # JWT
    jwt_secret_key: str = "devsecretkey_change_in_production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # Encryption
    api_key_encryption_key: str = "dGVzdGtleV9mb3JfZGV2ZWxvcG1lbnRfb25seQ=="

    # CORS
    backend_cors_origins: str = "http://localhost:3000"

    # App
    debug: bool = True
    app_name: str = "Vendas1 Trading Platform"

    # Trading safety limits (hardcoded caps)
    max_leverage_cap: int = 20
    max_position_size_pct_cap: float = 20.0

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
