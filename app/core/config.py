from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    #App settings
    APP_NAME: str = "Customer Agent Analysis"
    ENVIROMENT = "development"
    LOG_LEVEL: str = "INFO"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "A tool for analyzing customer interactions in WhatsApp."

    #Database settings
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/whatsapp_analysis"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str = "user"
    DB_PASSWORD: str = "password"
    DB_NAME: str = "whatsapp_analysis"

    #REDIS settings
    REDIS_HOST: str = "redis://localhost:6379"

    #SECURITY settings
    JWT_SECRET_KEY: str = "your_secret_key"
    JWT_ALGORITHM: str = "HS256"
    JWT_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days

    #API KEY settings
    API_KEY_PREFLIX_LIVE: str = "Sk_live"
    API_KEY_PREFLIX_TEST: str = "Sk_live"

    #FILE UPLOAD settings
    MAX_FILE_SIZE_BYTES: int = 10 * 1024 * 1024  # 10 MB

    #OPTIONAL SERVICES
    SENTRY_DSN: str = ""
    STRIPE_API_KEY: str = ""

    model_config = SettingsConfigDict(
        env_file=".env", 
        case_sensitive=False,
        env_file_encoding="utf-8",
        extra = "ignore"
        )
    
settings = Settings()
