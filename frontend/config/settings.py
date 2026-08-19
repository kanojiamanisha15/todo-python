#config file is used for api configuration

import os

from dotenv import load_dotenv

load_dotenv()

class Settings:
    API_BASE_URL:str = os.getenv("API_BASE_URL", "http://localhost:8000")
    API_TIMEOUT: int = int(os.getenv("API_TIMEOUT","30"))
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

settings = Settings()