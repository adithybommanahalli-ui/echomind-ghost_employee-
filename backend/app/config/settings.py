from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB: str = "echomind"

    GROQ_API_KEY: str = ""
    HINDSIGHT_API_KEY: str = ""

    GROQ_FAST_MODEL: str = "qwen/qwen3-32b"
    GROQ_SMART_MODEL: str = "openai/gpt-oss-120b"

    JWT_SECRET: str = "echomind-secret-change-in-prod"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    DAILY_TOKEN_BUDGET: int = 50000
    CASCADE_COMPLEXITY_THRESHOLD: float = 0.65

    def validate_required(self) -> None:
        missing = []
        if not self.GROQ_API_KEY:
            missing.append("GROQ_API_KEY")
        if not self.HINDSIGHT_API_KEY:
            missing.append("HINDSIGHT_API_KEY")
        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}. "
                "Copy .env.example to .env and set your API keys."
            )


settings = Settings()
