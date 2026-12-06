from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    app_env: str = "development"
    app_secret_key: str = "development-only-change-me"
    database_url: str = "sqlite:///./multichain.db"
    redis_url: str = "redis://localhost:6379/0"
    cors_origins: str = "http://localhost:5173"
    ethereum_rpc_url: str = ""
    bsc_rpc_url: str = ""
    polygon_rpc_url: str = ""
    base_rpc_url: str = ""
    tron_full_node: str = "https://api.trongrid.io"
    tron_api_key: str = ""
    solana_rpc_url: str = "https://api.mainnet-beta.solana.com"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
