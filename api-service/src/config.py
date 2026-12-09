from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    API_ID: int
    API_HASH: str
    SESSION_STRING: str
    
    TARGET_USERNAME: str
    TARGET_ID: int

    ENABLE_PROXY: bool | None
    PROXY_SERVER: str | None
    PROXY_PORT: int | None
    PROXY_SECRET: str | None

    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings() # type: ignore
