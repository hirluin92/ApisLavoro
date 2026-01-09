from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator


class PromptRetrievalSettings(BaseSettings):
    """
    Configurazione migrazione prompt.
    
    READ_FROM_STORAGE (valore si legge da local.settings.json o Azure):
    - true/"true"/"True"/1: Migrazione soft (Storage PRIMARIO, SQL fallback)
    - false/"false"/"False"/0: Solo SQL (migrazione completa, no Storage)
    
    Il valore True qui sotto è solo il DEFAULT usato se la variabile
    manca completamente da local.settings.json e Azure App Settings.
    
    Il valore nel JSON/Azure ha SEMPRE priorità su questo default.
    """
    
    model_config = SettingsConfigDict(
        env_prefix="",  # Nessun prefisso, cerca direttamente READ_FROM_STORAGE
        case_sensitive=False  # Case-insensitive: READ_FROM_STORAGE = read_from_storage
    )
    
    read_from_storage: bool = True
    
    @field_validator('read_from_storage', mode='before')
    @classmethod
    def convert_bool(cls, v):
        """Converte stringhe "true"/"false" in boolean."""
        if isinstance(v, str):
            return v.lower() in ('true', '1', 'yes', 'on')
        return bool(v)


