from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Union, Any
from pydantic import field_validator

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: Union[List[int], str, int]
    UPI_ID: str = "test@upi"  # Default to test if missing
    GOOGLE_SHEET_ID: str = ""
    GOOGLE_CREDS_PATH: str = "/etc/secrets/google_creds.json"
    PORT: int = 8080
    MONGODB_URI: str = ""
    USE_MONGODB: bool = False
    
    @field_validator("ADMIN_IDS", mode="before")
    @classmethod
    def parse_admin_ids(cls, v: Any) -> List[int]:
        if isinstance(v, int):
            return [v]
        if isinstance(v, str):
            v = v.strip()
            if not v:
                return []
            if v.startswith("[") and v.endswith("]"):
                import json
                return json.loads(v)
            return [int(i.strip()) for i in v.split(",") if i.strip()]
        return v

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
