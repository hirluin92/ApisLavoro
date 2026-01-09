import json
import os
from langchain_mistralai import ChatMistralAI
from langchain_openai import AzureChatOpenAI
import pytest
from logics.completion_service_factory import CompletionServiceFactory
from models.apis.completion_request import CompletionRequest
from models.apis.completion_response import CompletionResponse
from models.apis.prompt_response import PromptEditorResponseBody, PromptMessage
from services.completion_service_mistralai import CompletionServiceMistralAI
from services.completion_service_openai import CompletionServiceOpenAI
from tests.mock_logging import MockLogger, set_mock_logger_builder
import azure.functions as func
from completion import a_completion as completion_endpoint
from unittest.mock import AsyncMock, patch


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
    monkeypatch.setenv("AZURE_OPENAI_EMBEDDING_KEY" , "myKey")
    monkeypatch.setenv("AZURE_OPENAI_DEPLOYMENT_MODEL" , "myAZURE_OPENAI_DEPLOYMENT_MODEL")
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
    monkeypatch.setenv("AZURE_KEY_VAULT_SECRET_MAP_CONTAINER_NAME","container")
    monkeypatch.setenv("AZURE_KEY_VAULT_SECRET_MAP_FILE_NAME","file")
    monkeypatch.setenv("AZURE_KEY_VAULT_URL","url")
    
@pytest.fixture
def mock_azure_chat_openai(mocker):
    mock = mocker.patch.object(AzureChatOpenAI, "invoke")
    mock_message = mocker.Mock()
    mock_message.content = '{"response": []}'
    mock_message.json.return_value = '{"response": []}'
    mock.return_value = mock_message
    return mock

@pytest.fixture
def mock_azure_chat_mistralai(mocker):
    mock = mocker.patch.object(ChatMistralAI, "invoke")
    mock_message = mocker.Mock()
    mock_message.content = '{"response": "Paris", "StandaloneQuestion": "standalone question", "EndConversation": false }'
    mock_message.json.return_value = '{"response": "Paris", "StandaloneQuestion": "standalone question", "EndConversation": false }'
    mock.return_value = mock_message
    return mock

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
                           url='/api/completion')

    mock_trace_context = mocker.Mock()
    
    mock_secret_key = "mocked_secret_key"
    with patch('completion.a_get_secret_key', new_callable=AsyncMock) as mock_a_get_secret_key:
        mock_a_get_secret_key.return_value = mock_secret_key
        
        # Act
        func_call = completion_endpoint.build().get_user_function()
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
                           url='/api/completion')
    mock_trace_context = mocker.Mock()
    # Act
    func_call = completion_endpoint.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    # Assert
    assert response.status_code == 422
    
@pytest.mark.asyncio    
async def test_query_success_mistral(mocker, monkeypatch):
    
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    mock_trace_context = mocker.AsyncMock()
    
    mock_result = mocker.AsyncMock()
    mock_result.return_value = {"response": [{"k1":"v1","k2":"v2","k3":"v3"}]}

    mock_language_service = mocker.AsyncMock()
    mock_language_service.execute.return_value = mock_result
    
    mocker.patch(
        "completion.CompletionServiceFactory.get_instance",
         return_value=mock_language_service
    )
    
    req_body = {
        "prompt_id" : "prompt di test",
        "llm_model_id" : "MISTRALAI",
        "placeholder_values": {
            "soggetto": "Il sole",
            "luogo": "mare"
        }
    }

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service' 
                           },
                           body=bytes(json.dumps(req_body), "utf-8"),
                           url='/api/completion')
    
    mock_secret_key = "mocked_secret_key"
    with patch('completion.a_get_secret_key', new_callable=AsyncMock) as mock_a_get_secret_key:
        mock_a_get_secret_key.return_value = mock_secret_key
    
        # Act
        func_call = completion_endpoint.build().get_user_function()
        response = await func_call(req, mock_trace_context)
        # Assert
        assert response.status_code == 422
    
@pytest.mark.asyncio    
async def test_query_success_openai(mocker, monkeypatch):
    
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    mock_trace_context = mocker.AsyncMock()
    
    mock_result = mocker.AsyncMock()
    mock_result.return_value = {"response": [{"k1":"v1","k2":"v2","k3":"v3"}]}

    mock_language_service = mocker.AsyncMock()
    mock_language_service.execute.return_value = mock_result
    
    mocker.patch(
        "completion.CompletionServiceFactory.get_instance",
         return_value=mock_language_service
    )
    
    req_body = {
        "prompt_id" : "prompt di test",
        "llm_model_id" : "OPENAI",
        "placeholder_values": {
            "soggetto": "Il sole",
            "luogo": "mare"
        }
    }

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service' 
                           },
                           body=bytes(json.dumps(req_body), "utf-8"),
                           url='/api/completion')
    # Act
    func_call = completion_endpoint.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    # Assert
    assert response.status_code == 422
    
@pytest.mark.asyncio    
async def test_query_success_openai_default(mocker, monkeypatch):
    
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    mock_trace_context = mocker.AsyncMock()
    
    mock_result = mocker.AsyncMock()
    mock_result.return_value = {"response": [{"k1":"v1","k2":"v2","k3":"v3"}]}

    mock_language_service = mocker.AsyncMock()
    mock_language_service.execute.return_value = mock_result
    
    mocker.patch(
        "completion.CompletionServiceFactory.get_instance",
         return_value=mock_language_service
    )
    
    req_body = {
        "prompt_id" : "prompt di test",
        "llm_model_id" : "XXXXX",
        "placeholder_values": {
            "soggetto": "Il sole",
            "luogo": "mare"
        }
    }

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service' 
                           },
                           body=bytes(json.dumps(req_body), "utf-8"),
                           url='/api/completion')
    # Act
    func_call = completion_endpoint.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    # Assert
    assert response.status_code == 422
   
@pytest.mark.asyncio    
async def test_completion_service_openai(mocker, monkeypatch, mock_azure_chat_openai):

    set_mock_env(monkeypatch)
    # Mock config per SQL-only mode
    mocker.patch.dict(os.environ, {"READ_FROM_STORAGE": "false"})

    mock_logger = MockLogger()

    # Preparo la request    
    json_str = '''{
        "prompt_id" : "prompt di test",
        "llm_model_id" : "OPENAI",
        "placeholder_values": {
            "soggetto": "Il sole",
            "luogo": "mare"
        }
    }'''
    data = json.loads(json_str)
    request = CompletionRequest.model_validate(data)

    # Mock _retrieve_prompt_with_migration per SQL-only mode
    mock_prompt_data_openai = PromptEditorResponseBody(
        id="test-uuid-openai",
        label="completion",
        version="1.0.0",
        llm_model="OPENAI",
        prompt=[
            PromptMessage(role="system", content="Sei un assistente"),
            PromptMessage(role="user", content="Test question")
        ],
        parameters=[],
        model_parameters={"temperature": 0.7, "max_length": 2000},
        validation_messages=[]
    )
    mock_retrieve = mocker.patch.object(
        CompletionServiceOpenAI,
        '_retrieve_prompt_with_migration',
        new_callable=AsyncMock
    )
    mock_retrieve.return_value = (mock_prompt_data_openai, "sql", True)
    
    mock_azure_chat_openai.content =  '{"response": []}'

     # Mock chain.ainvoke
    mock_chain_ainvoke = mocker.patch('services.completion_service_openai.AzureChatOpenAI.ainvoke')
    mock_chain_ainvoke.return_value = mocker.Mock(content='{"response": []}')

    # Creo un'istanza del servizio
    service = CompletionServiceFactory().get_instance("OPENAI")
    
    result = await service.a_execute(request= request, logger= mock_logger,secret="secret")
    assert result
    assert isinstance(result, CompletionResponse)

@pytest.mark.asyncio    
async def test_completion_service_mistralai(mocker, monkeypatch, mock_azure_chat_mistralai):

    set_mock_env(monkeypatch)
    # Mock config per SQL-only mode
    mocker.patch.dict(os.environ, {"READ_FROM_STORAGE": "false"})

    mock_logger = MockLogger()

    # Preparo la request    
    json_str = '''{
        "prompt_id" : "prompt di test",
        "llm_model_id" : "MISTRALAI",
        "placeholder_values": {
            "soggetto": "Il sole",
            "luogo": "mare"
        }
    }'''
    data = json.loads(json_str)
    request = CompletionRequest.model_validate(data)

    # Mock _retrieve_prompt_with_migration per SQL-only mode
    mock_prompt_data_mistral = PromptEditorResponseBody(
        id="test-uuid-mistral",
        label="completion",
        version="1.0.0",
        llm_model="MISTRALAI",
        prompt=[
            PromptMessage(role="system", content="Sei un assistente"),
            PromptMessage(role="user", content="Test question")
        ],
        parameters=[],
        model_parameters={"temperature": 0.7, "max_length": 2000},
        validation_messages=[]
    )
    mock_retrieve = mocker.patch.object(
        CompletionServiceMistralAI,
        '_retrieve_prompt_with_migration',
        new_callable=AsyncMock
    )
    mock_retrieve.return_value = (mock_prompt_data_mistral, "sql", True)
    
    mock_azure_chat_mistralai.content =  '{"response": []}'

    # Mock chain.ainvoke
    mock_chain_ainvoke = mocker.patch('services.completion_service_mistralai.ChatMistralAI.ainvoke')
    mock_chain_ainvoke.return_value = mocker.Mock(content='{"response": []}')

    # Creo un'istanza del servizio
    service = CompletionServiceFactory().get_instance("MISTRALAI")
    
    result = await service.a_execute(request= request, logger= mock_logger, secret= "secret")
    assert result
    assert isinstance(result, CompletionResponse)

@pytest.mark.asyncio    
async def test_factory():
        
    result = CompletionServiceFactory.get_instance("OPENAI")
    assert result
    assert isinstance(result, CompletionServiceOpenAI)
    
    result = CompletionServiceFactory.get_instance("MISTRALAI")
    assert result
    assert isinstance(result, CompletionServiceMistralAI)
    
    result = CompletionServiceFactory.get_instance("FAKE")
    assert result
    assert isinstance(result, CompletionServiceOpenAI)


@pytest.mark.asyncio
async def test_migration_soft_storage_primary(mocker):
    """
    READ_FROM_STORAGE=true → Storage è primario
    """
    # Mock config
    mocker.patch.dict(os.environ, {"READ_FROM_STORAGE": "true"})
    
    # Mock Storage (SUCCESSO)
    mock_storage = mocker.patch('services.completion_service_openai.a_read_blob_content', new_callable=AsyncMock)
    mock_storage.return_value = "[System]Test system\n[User]Test user"
    
    # Mock SQL (non dovrebbe essere chiamato)
    mock_sql = mocker.patch('services.completion_service_openai.a_get_prompt_by_id', new_callable=AsyncMock)
    
    # Mock extract_sections
    mock_extract = mocker.patch.object(
        CompletionServiceOpenAI,
        'extract_sections',
        return_value=[
            {'type': 'System', 'content': 'Test system'},
            {'type': 'User', 'content': 'Test user'}
        ]
    )
    
    request = CompletionRequest(
        prompt_id="test_prompt",
        placeholder_values={"var": "value"},
        llm_model_id="OPENAI"
    )
    
    service = CompletionServiceOpenAI()
    prompt_data, method, resolved = await service._retrieve_prompt_with_migration(
        request.prompt_id,
        request.version,
        request.placeholder_values,
        MockLogger()
    )
    
    assert method == "storage"
    assert resolved == False  # Placeholder NON risolti
    mock_storage.assert_called_once()
    mock_sql.assert_not_called()  # SQL non chiamato


@pytest.mark.asyncio
async def test_migration_soft_fallback_to_sql(mocker):
    """
    READ_FROM_STORAGE=true, Storage fallisce → Fallback SQL
    """
    mocker.patch.dict(os.environ, {"READ_FROM_STORAGE": "true"})
    
    # Mock Storage (ERRORE)
    mock_storage = mocker.patch('services.completion_service_openai.a_read_blob_content', new_callable=AsyncMock)
    mock_storage.side_effect = Exception("File not found")
    
    # Mock SQL (SUCCESSO)
    mock_prompt_data = PromptEditorResponseBody(
        id="test-uuid",
        label="test",
        version="1.0.0",
        llm_model="OPENAI",
        prompt=[
            PromptMessage(role="system", content="Test system"),
            PromptMessage(role="user", content="Test user")
        ],
        parameters=[],
        model_parameters={"temperature": 0.7, "max_length": 2000},
        validation_messages=[]
    )
    mock_sql = mocker.patch('services.completion_service_openai.a_get_prompt_by_id', new_callable=AsyncMock)
    mock_sql.return_value = mock_prompt_data
    
    request = CompletionRequest(
        prompt_id="test_prompt",
        placeholder_values={"var": "value"},
        llm_model_id="OPENAI"
    )
    
    service = CompletionServiceOpenAI()
    prompt_data, method, resolved = await service._retrieve_prompt_with_migration(
        request.prompt_id,
        request.version,
        request.placeholder_values,
        MockLogger()
    )
    
    assert method == "sql_fallback"
    assert resolved == True  # Placeholder GIÀ risolti
    mock_storage.assert_called_once()
    mock_sql.assert_called_once()


@pytest.mark.asyncio
async def test_sql_only_mode(mocker):
    """
    READ_FROM_STORAGE=false → Solo SQL, no fallback
    """
    mocker.patch.dict(os.environ, {"READ_FROM_STORAGE": "false"})
    
    # Mock SQL (SUCCESSO)
    mock_prompt_data = PromptEditorResponseBody(
        id="test-uuid",
        label="test",
        version="1.0.0",
        llm_model="OPENAI",
        prompt=[
            PromptMessage(role="system", content="Test system"),
            PromptMessage(role="user", content="Test user")
        ],
        parameters=[],
        model_parameters={"temperature": 0.7, "max_length": 2000},
        validation_messages=[]
    )
    mock_sql = mocker.patch('services.completion_service_openai.a_get_prompt_by_id', new_callable=AsyncMock)
    mock_sql.return_value = mock_prompt_data
    
    # Mock Storage (non dovrebbe essere chiamato)
    mock_storage = mocker.patch('services.completion_service_openai.a_read_blob_content', new_callable=AsyncMock)
    
    request = CompletionRequest(
        prompt_id="uuid-123",
        placeholder_values={"var": "value"},
        llm_model_id="OPENAI"
    )
    
    service = CompletionServiceOpenAI()
    prompt_data, method, resolved = await service._retrieve_prompt_with_migration(
        request.prompt_id,
        request.version,
        request.placeholder_values,
        MockLogger()
    )
    
    assert method == "sql"
    assert resolved == True  # Placeholder GIÀ risolti
    mock_sql.assert_called_once()
    mock_storage.assert_not_called()  # Storage NON chiamato


@pytest.mark.asyncio
async def test_sql_only_failure_no_fallback(mocker):
    """
    READ_FROM_STORAGE=false, SQL fallisce → Errore (no fallback)
    """
    mocker.patch.dict(os.environ, {"READ_FROM_STORAGE": "false"})
    
    # Mock SQL (ERRORE)
    mock_sql = mocker.patch('services.completion_service_openai.a_get_prompt_by_id', new_callable=AsyncMock)
    mock_sql.side_effect = ValueError("Prompt not found")
    
    # Mock Storage (non dovrebbe essere chiamato)
    mock_storage = mocker.patch('services.completion_service_openai.a_read_blob_content', new_callable=AsyncMock)
    
    request = CompletionRequest(
        prompt_id="uuid-123",
        placeholder_values={"var": "value"},
        llm_model_id="OPENAI"
    )
    
    service = CompletionServiceOpenAI()
    
    # Deve sollevare errore
    with pytest.raises(ValueError) as exc_info:
        await service._retrieve_prompt_with_migration(
            request.prompt_id,
            request.version,
            request.placeholder_values,
            MockLogger()
        )
    
    # Verifica messaggio errore
    assert "SQL retrieval failed" in str(exc_info.value)
    assert "Set READ_FROM_STORAGE=true" in str(exc_info.value)
    
    mock_sql.assert_called_once()
    mock_storage.assert_not_called()  # Storage NON chiamato


@pytest.mark.asyncio
async def test_deployment_model_from_header(mocker, monkeypatch):
    """
    Test che verifica che l'header 'deployment-model' viene letto correttamente
    e passato alla CompletionRequest
    """
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)
    
    # Mock del servizio
    mock_service = mocker.patch.object(
        CompletionServiceFactory,
        'get_instance',
        return_value=mocker.AsyncMock()
    )
    mock_service_instance = mock_service.return_value
    mock_service_instance.a_execute = mocker.AsyncMock(return_value=mocker.Mock())
    
    req_body = {
        "prompt_id": "test-prompt",
        "llm_model_id": "OPENAI",
        "placeholder_values": {}
    }
    
    # Test con header deployment-model
    req_with_header = func.HttpRequest(
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'caller-service': 'test-service',
            'deployment-model': 'GPT4.1-mini'
        },
        body=bytes(json.dumps(req_body), "utf-8"),
        url='/api/completion'
    )
    
    mock_trace_context = mocker.AsyncMock()
    mock_secret_key = "mocked_secret_key"
    
    with patch('completion.a_get_secret_key', new_callable=AsyncMock) as mock_a_get_secret_key:
        mock_a_get_secret_key.return_value = mock_secret_key
        
        func_call = completion_endpoint.build().get_user_function()
        response = await func_call(req_with_header, mock_trace_context)
        
        # Verifica che il servizio è stato chiamato
        mock_service_instance.a_execute.assert_called_once()
        # a_execute viene chiamato con: a_execute(request, logger, secret=secret)
        # request è il primo argomento posizionale
        call_args = mock_service_instance.a_execute.call_args
        request_arg = call_args[0][0]  # Primo argomento posizionale
        
        # Verifica che deployment_model è stato impostato dall'header
        assert request_arg.deployment_model == 'GPT4.1-mini', f"Expected 'GPT4.1-mini', got '{request_arg.deployment_model}'"