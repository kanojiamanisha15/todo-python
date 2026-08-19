from pydantic_settings import BaseSettings, SettingsConfigDict      #pydantic_settings in FastAPI app to load config values from .env files

class Settings(BaseSettings):               #BaseSettings automatically reads values from env files
    DATABASE_URL: str
    TEST_DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    SEND_EMAILS: bool = True

    UPLOAD_DIR: str = 'uploads'         #this is the file path of uploads folder

    MAX_FILE_SIZE: int              # 5 MB
    MAX_FILES_PER_TASK: int

    CORS_ORIGINS: str = "http://localhost:8501"
    ENVIRONMENT: str = "development"

    model_config = SettingsConfigDict(          #SettingsConfigDict defines the configurations for Settings class and configure how BaseSettings behave
        env_file=".env",
        extra="ignore"
    )

settings = Settings()