import json
from unittest.mock import AsyncMock
from services.azure_search import a_query   
import aiohttp
from tests.mock_logging import MockLogger, set_mock_logger_builder
import azure.functions as func
from search import a_search as search_endpoint
import pytest
from models.apis.search_request import SearchRequest
from models.configurations.search import SearchSettings
from models.apis.search_response import SearchResponse
from tests.mock_aiohttp import MockClientResponse, MockClientSession
from unittest.mock import AsyncMock, patch
from pydantic import ValidationError

def set_mock_env(monkeypatch):
    monkeypatch.setenv("APPLICATIONINSIGHTS_CONNECTION_STRING" , "myAPPLICATIONINSIGHTS_CONNECTION_STRING")
    monkeypatch.setenv("AZURE_MISTRALAI_ENDPOINT" , "myAZURE_MISTRALAI_ENDPOINT")
    monkeypatch.setenv("AZURE_MISTRALAI_KEY" , "myAZURE_MISTRALAI_KEY")
    monkeypatch.setenv("AZURE_MISTRALAI_TEMPERATURE" , "0")
    monkeypatch.setenv("AZURE_MISTRALAI_TOKENS" , "2000")
    monkeypatch.setenv("AZURE_MISTRALAI_MODEL" , "myAZURE_MISTRALAI_MODEL")
    monkeypatch.setenv("AZURE_OPENAI_API_VERSION" , "myAZURE_OPENAI_API_VERSION")
    monkeypatch.setenv("AZURE_OPENAI_COMPLETION_TOKENS" , "2000")
    monkeypatch.setenv("AZURE_OPENAI_COMPLETION_ENDPOINT" , "myAZURE_OPENAI_COMPLETION_ENDPOINT")
    monkeypatch.setenv("AZURE_OPENAI_COMPLETION_TEMPERATURE" , "0")
    monkeypatch.setenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT_MODEL" , "myAZURE_OPENAI_EMBEDDING_DEPLOYMENT_MODEL")
    monkeypatch.setenv("AZURE_OPENAI_EMBEDDING_ENDPOINT" , "myAZURE_OPENAI_EMBEDDING_ENDPOINT")
    monkeypatch.setenv("AZURE_OPENAI_DEPLOYMENT_MODEL" , "myAZURE_OPENAI_DEPLOYMENT_MODEL")
    monkeypatch.setenv("AZURE_OPENAI_EMBEDDING_KEY" , "myKey")
    monkeypatch.setenv("AZURE_OPENAI_KEY" , "myAZURE_OPENAI_KEY")
    monkeypatch.setenv("AZURE_SEARCH_API_VERSION" , "myAZURE_SEARCH_API_VERSION")
    monkeypatch.setenv("AZURE_SEARCH_ENDPOINT" , "myAZURE_SEARCH_ENDPOINT")
    monkeypatch.setenv("AZURE_SEARCH_INDEX" , "myAZURE_SEARCH_INDEX")
    monkeypatch.setenv("AZURE_SEARCH_INDEX_SEMANTIC_CONFIGURATION" , "myAZURE_SEARCH_INDEX_SEMANTIC_CONFIGURATION")
    monkeypatch.setenv("AZURE_SEARCH_K" , "0")
    
    monkeypatch.setenv("AZURE_SEARCH_KEY" , "myAZURE_SEARCH_KEY")
    monkeypatch.setenv("ENRICHMENT_ENDPOINT" , "myENRICHMENT_ENDPOINT")
    monkeypatch.setenv("QUERY_ENDPOINT" , "myQUERY_ENDPOINT")
    monkeypatch.setenv("CQA_Endpoint" , "myCQA_Endpoint")
    monkeypatch.setenv("CQA_KeyCredential" , "myCQA_KeyCredential")
    monkeypatch.setenv("CQA_KnowledgeBaseProject" , "myCQA_KnowledgeBaseProject")
    monkeypatch.setenv("CQA_Deployment" , "myCQA_Deployment")
    monkeypatch.setenv("CQA_DefaultNoResultAnswer" , "Nessuna risposta trovata")
    monkeypatch.setenv("CQA_ConfidenceThreshold" , "0.25")
    monkeypatch.setenv("Enrichment_SystemTemplatePath" , "myEnrichment_SystemTemplatePath")
    monkeypatch.setenv("Enrichment_UserTemplatePath" , "myEnrichment_UserTemplatePath")
    monkeypatch.setenv("Enrichment_TagsFilePath" , "myEnrichment_TagsFilePath")
    monkeypatch.setenv("STORAGE_CONNECTION_STRING" , "mySTORAGE_CONNECTION_STRING")
    monkeypatch.setenv("STORAGE_PROMPT_CONTAINER" , "mySTORAGE_PROMPT_CONTAINER")
    monkeypatch.setenv('DOCUMENT_INTELLIGENCE_KEY', 'key')
    monkeypatch.setenv('DOCUMENT_INTELLIGENCE_ENDPOINT', 'endpoint')
    monkeypatch.setenv("AZURE_KEY_VAULT_SECRET_MAP_CONTAINER_NAME","container")
    monkeypatch.setenv("AZURE_KEY_VAULT_SECRET_MAP_FILE_NAME","file")
    monkeypatch.setenv("AZURE_KEY_VAULT_URL","url")
    
@pytest.mark.asyncio    
async def test_query_no_body(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service' 
                           },
                           body=None,
                           url='/api/search')

    mock_trace_context = mocker.Mock()

    mock_secret_key = "mocked_secret_key"
    with patch('search.a_get_secret_key', new_callable=AsyncMock) as mock_a_get_secret_key:
        mock_a_get_secret_key.return_value = mock_secret_key

        # Act
        func_call = search_endpoint.build().get_user_function()
        response = await func_call(req, mock_trace_context)
        # Assert
        assert response.status_code == 500
   
@pytest.mark.asyncio    
async def test_query_missing_body_value_question(mocker,
                                           monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req_body = {
        "tags": []
    }
    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service' 
                           },
                           body=bytes(json.dumps(req_body), "utf-8"),
                           url='/api/search')
    mock_trace_context = mocker.Mock()
    


    # Act
    func_call = search_endpoint.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    # Assert
    assert response.status_code == 422
    
@pytest.mark.asyncio    
async def test_query_success_fulltext(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)
    mock_trace_context = mocker.Mock()

    mocker.patch("services.search_service_azure_no_emb.a_azuresearch_query", return_value="{}")

    req_body = {
        "query_type": "fulltext",
        "query_text": "assegno unico",
        "select_fields": "chunk_id,chunk_text,blob_name,tags",
        "filter": "tags/any(t: search.in(t, 'auu'))",
        "top": 5,
        "index": "data-prestazioni-index",
        "provider_id": "AZURESEARCH_NE",
        "extended_properties": {
            "embedding_model_id": "OPENAI",
            "semanticConfiguration": "data-prestazioni-semantic-configuration",
            "semanticK": "5"
        }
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

    mock_response_json_answer = {
        "key": "key",
        "text": "text",
        "highlights": "highlights",
        "score": 1
    }
    mock_response_json_value = {
        "@search.score": 1,
        "@search.rerankerScore": 2,
        "@search.captions": [{"text": "text", "highlights": "highlights"}],
        "chunk_id": "chunk_id",
        "chunk_text": "chunk_text",
        "filename": "filename",
        "tags": ["tag"],
    }
    response_data = {
        "@odata.context": "context",
        "@odata.count": 1,
        "@search.answers": [mock_response_json_answer],
        "value": [mock_response_json_value]
    }
    mock_response = MockClientResponse(response_data, 200)
    mock_session = MockClientSession(mock_response)

    mock_secret_key = "mocked_secret_key"
    with patch('search.a_get_secret_key', new_callable=AsyncMock) as mock_a_get_secret_key:
        mock_a_get_secret_key.return_value = mock_secret_key

        # Act
        func_call = search_endpoint.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 200
     
    
@pytest.mark.asyncio
async def test_a_query(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    mock_logger = MockLogger()

    embedding = [0.1, 0.2, 0.3]
    request = SearchRequest(
        query_text="test query",
        filter="a,b",
        select_fields="a,b",
        top=5,
        extended_properties={
            "semantic_configuration": "config",
            "semanticK": "5",
            "searchMode": "all",
            "vector_queries_fields": "fields"
        },
        query_type="semantic",
        provider_id = "providerid",
        index= ""
    )

    mock_response_json_answer = {
        "key": "key",
        "text": "text",
        "highlights": "highlights",
        "score": 1
    }
    mock_response_json_value = {
        "@search.score": 1,
        "@search.rerankerScore": 2,
        "@search.captions": [{"text": "text", "highlights": "highlights"}],
        "chunk_id": "chunk_id",
        "chunk_text": "chunk_text",
        "filename": "filename",
        "tags": ["tag"],
    }
    response_data = {
        "@odata.context": "context",
        "@odata.count": 1,
        "@search.answers": [mock_response_json_answer],
        "value": [mock_response_json_value]
    }
    mock_response = MockClientResponse(response_data, 200)
    mock_session = MockClientSession(mock_response)

    # Act
    result = await a_query(embedding, request, mock_logger, mock_session)

    # Assert
    assert result["@odata.count"] == 1
    def test_search_settings_valid_authentication_method():
        settings = SearchSettings(
            api_version="2021-04-30-Preview",
            endpoint="https://example.search.windows.net",
            key="example_key",
            authentication_method="APIKey"
        )
        assert settings.authentication_method == "APIKey"

def test_search_settings_invalid_authentication_method():
    with pytest.raises(ValueError):
        settings = SearchSettings(
            api_version="2021-04-30-Preview",
            endpoint="https://example.search.windows.net",
            key="example_key",
            authentication_method="InvalidMethod"
        )

        SearchSettings.validate_search_method("test")
