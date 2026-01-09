from functools import lru_cache
from models.configurations.mssql import MsSqlSettings

@lru_cache
def get_mssql_settings():
    return MsSqlSettings()
