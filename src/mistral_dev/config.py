from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    MISTRAL_API_KEY: str = Field(...)
    CLAUDE_API_KEY: str = Field(...)
    EXECUTION_MODE: str = Field("approve")  # dry|approve|auto
    SANDBOX_ROOT: str = Field("./sandbox")
    MISTRAL_MODEL: str = Field("mistral-large-latest")
    CLAUDE_MODEL: str = Field("claude-3-7-sonnet-20250219")
    MAX_TOKENS: int = 2000
    RATE_LIMIT_QPS_CLAUDE: float = 0.8
    RATE_LIMIT_QPS_MISTRAL: float = 0.8

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
