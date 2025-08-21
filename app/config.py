from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str
    OPENROUTER_API_KEY: str
    OPENROUTER_MODEL: str = "google/gemini-flash-1.5" # Default value

    class Config:
        env_file = ".env"

settings = Settings()
