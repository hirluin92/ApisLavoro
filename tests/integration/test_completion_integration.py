"""
Test di integrazione per l'API Completion con connessione reale al database SQL.

Questi test richiedono:
1. Un database SQL Server configurato e accessibile
2. La variabile d'ambiente TEST_AZURE_SQL_CONNECTION_STRING configurata
3. Un prompt valido nel database con ID noto
4. Key Vault configurato (o mockato) per a_get_secret_key
5. OpenAI/MistralAI endpoint configurati (o mockati) per le chiamate reali

Per eseguire solo questi test:
    pytest tests/integration/test_completion_integration.py -v -m integration

Per eseguire tutti i test tranne quelli di integrazione:
    pytest -v -m "not integration"
"""
import json
import pytest
import azure.functions as func
from completion import a_completion as completion_endpoint
from tests.mock_logging import set_mock_logger_builder
from unittest.mock import AsyncMock, patch


@pytest.mark.integration
@pytest.mark.asyncio
async def test_completion_with_real_prompt_from_sql(mocker, integration_test_env):
    """
    Test di integrazione: verifica che completion recuperi un prompt da SQL e restituisca una risposta.
    
    PREREQUISITI:
    - Deve esistere un prompt con ID valido nel database
    - Il prompt deve avere almeno una versione
    - Key Vault deve essere configurato (o mockato)
    - OpenAI/MistralAI devono essere configurati (o mockati)
    """
    # Arrange
    set_mock_logger_builder(mocker)
    
    # ID di prompt reale presente nel database (usa lo stesso degli altri test)
    test_prompt_id = "117FF88D-E403-4A3F-9177-135175099B44"
    
    req_body = {
        "prompt_id": test_prompt_id,
        "llm_model_id": "OPENAI",
        "placeholder_values": {
            "soggetto": "Test Integration",
            "luogo": "Test Environment"
        }
    }
    
    req = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'caller-service': 'test-service'
        },
        body=bytes(json.dumps(req_body), "utf-8"),
        url='/api/completion'
    )
    
    mock_trace_context = mocker.Mock()
    
    # Mock a_get_secret_key (Key Vault può essere mockato per semplicità)
    mock_secret_key = "mocked_secret_key_for_integration"
    with patch('completion.a_get_secret_key', new_callable=AsyncMock) as mock_a_get_secret_key:
        mock_a_get_secret_key.return_value = mock_secret_key
        
        # Mock OpenAI service per evitare chiamate reali (opzionale, rimuovi se vuoi testare anche OpenAI)
        mock_language_service = mocker.AsyncMock()
        mock_result = mocker.Mock()
        mock_result.response = [{"text": "Test response from integration test"}]
        mock_language_service.a_execute = mocker.AsyncMock(return_value=mock_result)
        
        mocker.patch(
            "completion.CompletionServiceFactory.get_instance",
            return_value=mock_language_service
        )
        
        # Act
        func_call = completion_endpoint.build().get_user_function()
        response = await func_call(req, mock_trace_context)
        
        # Assert
        # Il test verifica che:
        # 1. Il prompt viene recuperato correttamente da SQL (non mockato)
        # 2. La validazione funziona
        # 3. Il servizio viene chiamato correttamente
        assert response.status_code == 200, f"Expected 200 but got {response.status_code}. Response: {response.get_body().decode('utf-8') if response.get_body() else 'No body'}"
        body = json.loads(response.get_body().decode('utf-8'))
        assert 'response' in body or 'answer' in body or isinstance(body, list)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_completion_prompt_not_found_integration(mocker, integration_test_env):
    """
    Test di integrazione: verifica gestione errore quando il prompt non esiste nel database.
    """
    # Arrange
    set_mock_logger_builder(mocker)
    
    # ID che sicuramente non esiste
    non_existent_prompt_id = "00000000-0000-0000-0000-000000000000"
    
    req_body = {
        "prompt_id": non_existent_prompt_id,
        "llm_model_id": "OPENAI"
    }
    
    req = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'caller-service': 'test-service'
        },
        body=bytes(json.dumps(req_body), "utf-8"),
        url='/api/completion'
    )
    
    mock_trace_context = mocker.Mock()
    
    mock_secret_key = "mocked_secret_key"
    with patch('completion.a_get_secret_key', new_callable=AsyncMock) as mock_a_get_secret_key:
        mock_a_get_secret_key.return_value = mock_secret_key
        
        # Act
        func_call = completion_endpoint.build().get_user_function()
        response = await func_call(req, mock_trace_context)
        
        # Assert
        # Dovrebbe restituire 400 o 500 quando il prompt non viene trovato
        assert response.status_code in [400, 500], f"Expected 400 or 500 but got {response.status_code}"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_completion_validation_error_integration(mocker, integration_test_env):
    """
    Test di integrazione: verifica validazione input con database reale.
    """
    # Arrange
    set_mock_logger_builder(mocker)
    
    # Body senza prompt_id (dovrebbe fallire la validazione)
    req_body = {
        "llm_model_id": "OPENAI"
        # Manca prompt_id
    }
    
    req = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'caller-service': 'test-service'
        },
        body=bytes(json.dumps(req_body), "utf-8"),
        url='/api/completion'
    )
    
    mock_trace_context = mocker.Mock()
    
    mock_secret_key = "mocked_secret_key"
    with patch('completion.a_get_secret_key', new_callable=AsyncMock) as mock_a_get_secret_key:
        mock_a_get_secret_key.return_value = mock_secret_key
        
        # Act
        func_call = completion_endpoint.build().get_user_function()
        response = await func_call(req, mock_trace_context)
        
        # Assert
        # Dovrebbe restituire 422 per errore di validazione
        assert response.status_code == 422, f"Expected 422 but got {response.status_code}"



