from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    gemini_api_key: str = "your_gemini_api_key_here"
    gemini_model: str = "gemini-4-helium"
    database_url: str = "sqlite:///./inquiries.db"
    frontend_origin: str = "http://localhost:5173"
    llm_timeout_seconds: int = 20
    llm_force_fallback: bool = False

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

settings = Settings()
