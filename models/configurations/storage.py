from pydantic_settings import BaseSettings, SettingsConfigDict

class BlobStorageSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix='STORAGE_')
    
    connection_string: str
    prompt_container: str
    