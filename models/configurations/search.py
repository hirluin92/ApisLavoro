from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator


class SearchSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix='AZURE_SEARCH_')
    api_version: str
    endpoint: str
    key: str
    authentication_method: str = "APIKey"

    @classmethod
    @field_validator("authentication_method")
    def validate_search_method(cls, v):
        if v not in ["APIKey", "RBAC"]:
            raise ValueError("Invalid authentication_method value")
        return v
