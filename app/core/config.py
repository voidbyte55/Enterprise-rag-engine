from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    OPENAI_API_KEY: str
    DATABASE_URL: str = "postgresql://rag_user:rag_secret@localhost:5432/rag_db"
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_SIMILARITY_THRESHOLD: float = 0.92
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    LLM_MODEL: str = "gpt-4o-mini"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()