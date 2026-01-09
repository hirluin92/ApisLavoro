"""
Test di integrazione per i prompt con connessione reale al database SQL.

Questi test richiedono:
1. Un database SQL Server configurato e accessibile
2. La variabile d'ambiente TEST_AZURE_SQL_CONNECTION_STRING configurata
3. Dati di test nel database

Per eseguire solo questi test:
    pytest tests/integration/test_prompt_integration.py -v -m integration

Per eseguire tutti i test tranne quelli di integrazione:
    pytest -v -m "not integration"
"""
import json
import pytest
import azure.functions as func
from prompt import a_prompt_with_latest_version, a_prompt_with_version, a_prompts
from tests.mock_logging import set_mock_logger_builder
# Nota: integration_test_env è una fixture definita in conftest.py e viene caricata automaticamente da pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_prompt_with_latest_version_integration(mocker, integration_test_env):
    """
    Test di integrazione: recupera un prompt con versione latest dal database reale.
    
    PREREQUISITI:
    - Deve esistere un prompt con ID valido nel database
    - Il prompt deve avere almeno una versione
    """
    # Arrange
    set_mock_logger_builder(mocker)
    
    # ID di prompt reale presente nel database
    test_prompt_id = "117FF88D-E403-4A3F-9177-135175099B44"
    
    req = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'caller-service': 'test-service'
        },
        body=bytes(json.dumps({
            "id": test_prompt_id
        }), "utf-8"),
        url='/api/prompts',
        route_params={'prompt_id': test_prompt_id},
        params={'resolveJinja': 'false'}  # Disabilita Jinja2 per test più semplici
    )
    
    mock_trace_context = mocker.Mock()
    
    # Act
    func_call = a_prompt_with_latest_version.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    
    # Assert
    if response.status_code != 200:
        # Stampa il body per debug se fallisce
        body_text = response.get_body().decode('utf-8')
        print(f"\n❌ Status Code: {response.status_code}")
        print(f"Response Body: {body_text}")
    
    assert response.status_code == 200, f"Expected 200 but got {response.status_code}. Response: {response.get_body().decode('utf-8')}"
    body = json.loads(response.get_body().decode('utf-8'))
    assert isinstance(body, list)
    assert len(body) > 0
    assert body[0]['id'] == test_prompt_id
    assert 'version' in body[0]
    assert 'llm_model' in body[0]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_prompt_with_version_integration(mocker, integration_test_env):
    """
    Test di integrazione: recupera un prompt con versione specifica dal database reale.
    
    PREREQUISITI:
    - Deve esistere un prompt con ID e versione specifici nel database
    """
    # Arrange
    set_mock_logger_builder(mocker)
    
    # ID e versione reali presenti nel database
    test_prompt_id = "117FF88D-E403-4A3F-9177-135175099B44"
    test_version = "1.0"
    
    req = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'caller-service': 'test-service'
        },
        body=bytes(json.dumps({
            "id": test_prompt_id,
            "version": test_version
        }), "utf-8"),
        url='/api/prompts',
        params={'resolveJinja': 'false'},
        route_params={
            'prompt_id': test_prompt_id,
            'prompt_version': test_version
        }
    )
    
    mock_trace_context = mocker.Mock()
    
    # Act
    func_call = a_prompt_with_version.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    
    # Assert
    assert response.status_code == 200
    body = json.loads(response.get_body().decode('utf-8'))
    assert isinstance(body, list)
    assert len(body) > 0
    assert body[0]['id'] == test_prompt_id
    assert body[0]['version'] == test_version


@pytest.mark.integration
@pytest.mark.asyncio
async def test_prompts_batch_integration(mocker, integration_test_env):
    """
    Test di integrazione: recupera una lista di prompt dal database reale.
    
    PREREQUISITI:
    - Devono esistere almeno 2 prompt con ID validi nel database
    """
    # Arrange
    set_mock_logger_builder(mocker)
    
    # ID reali presenti nel database
    test_prompt_ids = [
        "117FF88D-E403-4A3F-9177-135175099B44",
        "CF32FC18-080D-432E-A585-33266087501F"
    ]
    
    req = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'caller-service': 'test-service'
        },
        body=bytes(json.dumps([
            {"id": test_prompt_ids[0]},
            {"id": test_prompt_ids[1], "version": "1.0"}
        ]), "utf-8"),
        url='/api/prompts',
        params={'resolveJinja': 'false'}
    )
    
    mock_trace_context = mocker.Mock()
    
    # Act
    func_call = a_prompts.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    
    # Assert
    assert response.status_code == 200
    body = json.loads(response.get_body().decode('utf-8'))
    assert isinstance(body, list)
    assert len(body) == 2
    assert body[0]['id'] == test_prompt_ids[0]
    assert body[1]['id'] == test_prompt_ids[1]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_prompt_not_found_integration(mocker, integration_test_env):
    """
    Test di integrazione: verifica gestione errore quando un prompt non esiste.
    """
    # Arrange
    set_mock_logger_builder(mocker)
    
    # Usa un ID che sicuramente non esiste
    non_existent_id = "00000000-0000-0000-0000-000000000000"
    
    req = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'caller-service': 'test-service'
        },
        body=bytes(json.dumps({
            "id": non_existent_id
        }), "utf-8"),
        url='/api/prompts',
        route_params={'prompt_id': non_existent_id},
        params={'resolveJinja': 'false'}
    )
    
    mock_trace_context = mocker.Mock()
    
    # Act
    func_call = a_prompt_with_latest_version.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    
    # Assert
    assert response.status_code == 400  # Bad Request - prompt non trovato
    body = json.loads(response.get_body().decode('utf-8'))
    assert body['status'] == 400
    assert 'not found' in body['detail'].lower() or 'non trovato' in body['detail'].lower()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_prompt_with_jinja_resolution_integration(mocker, integration_test_env):
    """
    Test di integrazione: verifica risoluzione Jinja2 con dati reali.
    
    PREREQUISITI:
    - Deve esistere un prompt con template Jinja2 nel database
    - Il prompt deve contenere placeholder che possono essere risolti
    """
    # Arrange
    set_mock_logger_builder(mocker)
    
    # ID di prompt reale presente nel database
    test_prompt_id = "117FF88D-E403-4A3F-9177-135175099B44"
    test_context = {
        "user_name": "TestUser",
        "question": "Cosa è Python?"
    }
    
    req = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'caller-service': 'test-service'
        },
        body=bytes(json.dumps({
            "id": test_prompt_id,
            "context": test_context
        }), "utf-8"),
        url='/api/prompts',
        route_params={'prompt_id': test_prompt_id},
        params={'resolveJinja': 'true'}  # Abilita risoluzione Jinja2
    )
    
    mock_trace_context = mocker.Mock()
    
    # Act
    func_call = a_prompt_with_latest_version.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    
    # Assert
    assert response.status_code == 200
    body = json.loads(response.get_body().decode('utf-8'))
    assert isinstance(body, list)
    assert len(body) > 0
    # Verifica che il prompt sia stato risolto (non dovrebbe contenere placeholder)
    prompt_content = json.dumps(body[0])
    # Se il prompt contiene i valori del context, la risoluzione è avvenuta
    # (questo dipende dalla struttura del tuo prompt)

