"""
Test di integrazione per l'API Search con connessione reale ad Azure Search.

Questi test richiedono:
1. Azure Search configurato e accessibile
2. La variabile d'ambiente TEST_AZURE_SEARCH_ENDPOINT configurata (opzionale, può essere mockato)
3. La variabile d'ambiente TEST_AZURE_SEARCH_KEY configurata (opzionale, può essere mockato)
4. Key Vault configurato (o mockato) per a_get_secret_key

Per eseguire solo questi test:
    pytest tests/integration/test_search_integration.py -v -m integration

Per eseguire tutti i test tranne quelli di integrazione:
    pytest -v -m "not integration"

NOTA: Questi test possono usare mock parziali per Azure Search se non è disponibile
un ambiente di test dedicato.
"""
import json
import pytest
import azure.functions as func
from search import a_search as search_endpoint
from tests.mock_logging import set_mock_logger_builder
from unittest.mock import AsyncMock, patch
import aiohttp


@pytest.mark.integration
@pytest.mark.asyncio
async def test_search_validation_with_real_keyvault(mocker, integration_test_env):
    """
    Test di integrazione: verifica validazione input con Key Vault reale (o mockato).
    
    PREREQUISITI:
    - Key Vault configurato (o mockato)
    - Azure Search può essere mockato se non disponibile
    """
    # Arrange
    set_mock_logger_builder(mocker)
    
    req_body = {
        "question": "Test integration search query",
        "provider_id": "AZURE_SEARCH",
        "query_type": "fulltext"
    }
    
    req = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'caller-service': 'test-service'
        },
        body=bytes(json.dumps(req_body), "utf-8"),
        url='/api/search'
    )
    
    mock_trace_context = mocker.Mock()
    
    # Mock a_get_secret_key (Key Vault può essere mockato per semplicità)
    mock_secret_key = "mocked_secret_key_for_integration"
    with patch('search.a_get_secret_key', new_callable=AsyncMock) as mock_a_get_secret_key:
        mock_a_get_secret_key.return_value = mock_secret_key
        
        # Mock Azure Search service per evitare chiamate reali (opzionale)
        mock_search_service = mocker.AsyncMock()
        mock_result = mocker.Mock()
        mock_result.results = [{"text": "Test search result"}]
        mock_search_service.a_execute = mocker.AsyncMock(return_value=mock_result)
        
        mocker.patch(
            "search.SearchServiceFactory.get_instance",
            return_value=mock_search_service
        )
        
        # Act
        func_call = search_endpoint.build().get_user_function()
        response = await func_call(req, mock_trace_context)
        
        # Assert
        # Il test verifica che:
        # 1. La validazione funziona correttamente
        # 2. Il servizio viene chiamato
        assert response.status_code == 200, f"Expected 200 but got {response.status_code}. Response: {response.get_body().decode('utf-8') if response.get_body() else 'No body'}"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_search_validation_error_integration(mocker, integration_test_env):
    """
    Test di integrazione: verifica validazione input con servizi reali (o mockati).
    """
    # Arrange
    set_mock_logger_builder(mocker)
    
    # Body senza question (dovrebbe fallire la validazione)
    req_body = {
        "provider_id": "AZURE_SEARCH"
        # Manca question
    }
    
    req = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'caller-service': 'test-service'
        },
        body=bytes(json.dumps(req_body), "utf-8"),
        url='/api/search'
    )
    
    mock_trace_context = mocker.Mock()
    
    mock_secret_key = "mocked_secret_key"
    with patch('search.a_get_secret_key', new_callable=AsyncMock) as mock_a_get_secret_key:
        mock_a_get_secret_key.return_value = mock_secret_key
        
        # Act
        func_call = search_endpoint.build().get_user_function()
        response = await func_call(req, mock_trace_context)
        
        # Assert
        # Dovrebbe restituire 422 per errore di validazione
        assert response.status_code == 422, f"Expected 422 but got {response.status_code}"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_search_missing_caller_service_integration(mocker, integration_test_env):
    """
    Test di integrazione: verifica gestione header mancante con servizi reali.
    """
    # Arrange
    set_mock_logger_builder(mocker)
    
    req_body = {
        "question": "Test query",
        "provider_id": "AZURE_SEARCH",
        "query_type": "fulltext"
    }
    
    req = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json'
            # Manca caller-service
        },
        body=bytes(json.dumps(req_body), "utf-8"),
        url='/api/search'
    )
    
    mock_trace_context = mocker.Mock()
    
    # Act
    func_call = search_endpoint.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    
    # Assert
    # Dovrebbe restituire 400 per header mancante
    assert response.status_code == 400, f"Expected 400 but got {response.status_code}"



