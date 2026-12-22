from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    #gneral
    app_env: str="development"
    dry_run:bool=True

    # Secrets (required: no default, so a missing value crashes at startup)
    gemini_api_key: SecretStr
    database_url: SecretStr
    groq_api_key: SecretStr
    tavily_api_key: SecretStr

    # Models (change here, not in the graph)

    text_model: str = "openai/gpt-oss-20b"
    vision_model: str = "gemini-3.5-flash"
    text_provider: str = "groq"
    vision_provider: str = "google_genai"

    #Rag
    chroma_dir: str = "data/chroma"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    rag_top_k: int = 4


    # Limits from our graph design
    max_typed_recipients: int = 5
    max_ask_user_attempts: int = 3
    max_guardrail_retries: int = 3
    max_revision_rounds: int = 3
    max_planner_tool_calls: int=3
    max_writer_tool_calls: int =3
    max_llm_retries: int=3

    # Recipients
    max_recipients_per_send: int = 200
    upload_dir: str = "data/uploads"
    recipient_store_dir: str = "data/recipient_lists"


settings = Settings()