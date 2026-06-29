from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "sn-ai-recommendations"
    app_env: str = "dev"
    app_api_key: str = "change-me-strong-key"
    allow_origins: str = "http://localhost:3000"

    sn_instance_url: str
    sn_username: str
    sn_password: str
    sn_interaction_table: str = "interaction"
    sn_incident_table: str = "incident"
    sn_query_limit: int = 10000

    embed_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    vector_db_path: str = "./data/chroma"
    vector_collection: str = "ticket_knowledge"

    llm_provider: str = "ollama"
    llm_timeout_seconds: int = 180
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "phi3:mini"

    top_k: int = 5
    cache_ttl_seconds: int = 120


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[arg-type]
