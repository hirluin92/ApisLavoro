"""
Configurazione pytest per test di integrazione con database reale.
"""
import pytest
import os
from typing import Optional


def pytest_configure(config):
    """Registra marker personalizzati per pytest."""
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests (requires real database)"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests (uses mocks)"
    )


def pytest_collection_modifyitems(config, items):
    """
    Aggiunge automaticamente il marker 'unit' ai test che non hanno marker.
    I test di integrazione devono essere esplicitamente marcati con @pytest.mark.integration
    """
    for item in items:
        # Se il test non ha marker, assume che sia un test unitario
        if not any(item.iter_markers()):
            item.add_marker(pytest.mark.unit)


@pytest.fixture(scope="session")
def integration_db_connection_string() -> Optional[str]:
    """
    Fixture per ottenere la connection string del database di test.
    
    Cerca la variabile d'ambiente TEST_AZURE_SQL_CONNECTION_STRING.
    Se non è presente, i test di integrazione verranno saltati.
    
    Returns:
        Connection string del database di test o None se non configurata
    """
    connection_string = os.getenv("TEST_AZURE_SQL_CONNECTION_STRING")
    
    if not connection_string:
        pytest.skip(
            "TEST_AZURE_SQL_CONNECTION_STRING non configurata. "
            "Imposta questa variabile d'ambiente per eseguire i test di integrazione."
        )
    
    return connection_string


@pytest.fixture(scope="function")
def integration_test_env(monkeypatch, integration_db_connection_string):
    """
    Configura l'ambiente per i test di integrazione con connessione reale al database.
    
    Args:
        monkeypatch: Fixture pytest per modificare variabili d'ambiente
        integration_db_connection_string: Connection string del database di test
    
    Returns:
        Dict con le configurazioni applicate
    """
    # Configura tutte le variabili d'ambiente necessarie
    env_vars = {
        "APPLICATIONINSIGHTS_CONNECTION_STRING": "InstrumentationKey=test",
        "AZURE_MISTRALAI_ENDPOINT": "test_endpoint",
        "AZURE_MISTRALAI_KEY": "test_key",
        "AZURE_MISTRALAI_TEMPERATURE": "0",
        "AZURE_MISTRALAI_TOKENS": "2000",
        "AZURE_MISTRALAI_MODEL": "test_model",
        "AZURE_OPENAI_API_VERSION": "test_version",
        "AZURE_OPENAI_COMPLETION_TOKENS": "2000",
        "AZURE_OPENAI_COMPLETION_ENDPOINT": "test_endpoint",
        "AZURE_OPENAI_COMPLETION_TEMPERATURE": "0",
        "AZURE_OPENAI_EMBEDDING_DEPLOYMENT_MODEL": "test_model",
        "AZURE_OPENAI_EMBEDDING_ENDPOINT": "test_endpoint",
        "AZURE_OPENAI_DEPLOYMENT_MODEL": "test_model",
        "AZURE_OPENAI_EMBEDDING_KEY": "test_key",
        "AZURE_OPENAI_KEY": "test_key",
        "AZURE_SEARCH_API_VERSION": "test_version",
        "AZURE_SEARCH_ENDPOINT": "test_endpoint",
        "AZURE_SEARCH_INDEX": "test_index",
        "AZURE_SEARCH_INDEX_SEMANTIC_CONFIGURATION": "test_config",
        "AZURE_SEARCH_K": "0",
        "AZURE_SEARCH_KEY": "test_key",
        "ENRICHMENT_ENDPOINT": "test_endpoint",
        "QUERY_ENDPOINT": "test_endpoint",
        "CQA_Endpoint": "test_endpoint",
        "CQA_KeyCredential": "test_key",
        "CQA_KnowledgeBaseProject": "test_project",
        "CQA_Deployment": "test_deployment",
        "CQA_DefaultNoResultAnswer": "Nessuna risposta trovata",
        "CQA_ConfidenceThreshold": "0.25",
        "Enrichment_SystemTemplatePath": "test_path",
        "Enrichment_UserTemplatePath": "test_path",
        "Enrichment_TagsFilePath": "test_path",
        "STORAGE_CONNECTION_STRING": "test_connection_string",
        "STORAGE_PROMPT_CONTAINER": "test_container",
        "DOCUMENT_INTELLIGENCE_KEY": "test_key",
        "DOCUMENT_INTELLIGENCE_ENDPOINT": "test_endpoint",
        "AZURE_KEY_VAULT_SECRET_MAP_CONTAINER_NAME": "test_container",
        "AZURE_KEY_VAULT_SECRET_MAP_FILE_NAME": "test_file",
        "AZURE_KEY_VAULT_URL": "test_url",
        # IMPORTANTE: Usa la connection string reale per i test di integrazione
        "AZURE_SQL_CONNECTION_STRING": integration_db_connection_string,
        "PROMPT_CACHE_TIME": "0",  # Disabilita cache per test più deterministici
        "READ_FROM_STORAGE": "false",  # Usa solo SQL per i test di integrazione
    }
    
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)
    
    return env_vars

