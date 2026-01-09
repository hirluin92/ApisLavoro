import json
from unittest.mock import AsyncMock, patch
from exceptions.custom_validation_error import CustomValidationError
from exceptions.jinja2_rendering_error import Jinja2RenderingError
from models.apis.prompt_response import OpenAIModelParameters, PromptEditorResponseBody
from models.apis.template_resolve_response import TemplateResolveResponse
from models.services.mssql_openai_prompt_message import MsSqlLlmMessage
from tests.mock_aioodbc import MockPool
from tests.mock_logging import set_mock_logger_builder
import azure.functions as func
from prompt import a_prompt_with_latest_version, a_prompt_with_version, a_prompts, a_resolve_template
import pytest
import json
from unittest.mock import AsyncMock, patch
from exceptions.custom_validation_error import CustomValidationError
from exceptions.jinja2_rendering_error import Jinja2RenderingError
from models.apis.prompt_response import OpenAIModelParameters, PromptEditorResponseBody
from models.apis.template_resolve_response import TemplateResolveResponse
from models.services.mssql_openai_prompt_message import MsSqlLlmMessage
from tests.mock_aioodbc import MockPool
from tests.mock_logging import set_mock_logger_builder


def set_mock_env(monkeypatch):
    monkeypatch.setenv("APPLICATIONINSIGHTS_CONNECTION_STRING",
                       "myAPPLICATIONINSIGHTS_CONNECTION_STRING")
    monkeypatch.setenv("AZURE_MISTRALAI_ENDPOINT",
                       "myAZURE_MISTRALAI_ENDPOINT")
    monkeypatch.setenv("AZURE_MISTRALAI_KEY", "myAZURE_MISTRALAI_KEY")
    monkeypatch.setenv("AZURE_MISTRALAI_TEMPERATURE", "0")
    monkeypatch.setenv("AZURE_MISTRALAI_TOKENS", "2000")
    monkeypatch.setenv("AZURE_MISTRALAI_MODEL", "myAZURE_MISTRALAI_MODEL")
    monkeypatch.setenv("AZURE_OPENAI_API_VERSION",
                       "myAZURE_OPENAI_API_VERSION")
    monkeypatch.setenv("AZURE_OPENAI_COMPLETION_TOKENS", "2000")
    monkeypatch.setenv("AZURE_OPENAI_COMPLETION_ENDPOINT",
                       "myAZURE_OPENAI_COMPLETION_ENDPOINT")
    monkeypatch.setenv("AZURE_OPENAI_COMPLETION_TEMPERATURE", "0")
    monkeypatch.setenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT_MODEL",
                       "myAZURE_OPENAI_EMBEDDING_DEPLOYMENT_MODEL")
    monkeypatch.setenv("AZURE_OPENAI_EMBEDDING_ENDPOINT",
                       "myAZURE_OPENAI_EMBEDDING_ENDPOINT")
    monkeypatch.setenv("AZURE_OPENAI_DEPLOYMENT_MODEL",
                       "myAZURE_OPENAI_DEPLOYMENT_MODEL")
    monkeypatch.setenv("AZURE_OPENAI_EMBEDDING_KEY", "myKey")
    monkeypatch.setenv("AZURE_OPENAI_KEY", "myAZURE_OPENAI_KEY")
    monkeypatch.setenv("AZURE_SEARCH_API_VERSION",
                       "myAZURE_SEARCH_API_VERSION")
    monkeypatch.setenv("AZURE_SEARCH_ENDPOINT", "myAZURE_SEARCH_ENDPOINT")
    monkeypatch.setenv("AZURE_SEARCH_INDEX", "myAZURE_SEARCH_INDEX")
    monkeypatch.setenv("AZURE_SEARCH_INDEX_SEMANTIC_CONFIGURATION",
                       "myAZURE_SEARCH_INDEX_SEMANTIC_CONFIGURATION")
    monkeypatch.setenv("AZURE_SEARCH_K", "0")

    monkeypatch.setenv("AZURE_SEARCH_KEY", "myAZURE_SEARCH_KEY")
    monkeypatch.setenv("ENRICHMENT_ENDPOINT", "myENRICHMENT_ENDPOINT")
    monkeypatch.setenv("QUERY_ENDPOINT", "myQUERY_ENDPOINT")
    monkeypatch.setenv("CQA_Endpoint", "myCQA_Endpoint")
    monkeypatch.setenv("CQA_KeyCredential", "myCQA_KeyCredential")
    monkeypatch.setenv("CQA_KnowledgeBaseProject",
                       "myCQA_KnowledgeBaseProject")
    monkeypatch.setenv("CQA_Deployment", "myCQA_Deployment")
    monkeypatch.setenv("CQA_DefaultNoResultAnswer", "Nessuna risposta trovata")
    monkeypatch.setenv("CQA_ConfidenceThreshold", "0.25")
    monkeypatch.setenv("Enrichment_SystemTemplatePath",
                       "myEnrichment_SystemTemplatePath")
    monkeypatch.setenv("Enrichment_UserTemplatePath",
                       "myEnrichment_UserTemplatePath")
    monkeypatch.setenv("Enrichment_TagsFilePath", "myEnrichment_TagsFilePath")
    monkeypatch.setenv("STORAGE_CONNECTION_STRING",
                       "mySTORAGE_CONNECTION_STRING")
    monkeypatch.setenv("STORAGE_PROMPT_CONTAINER",
                       "mySTORAGE_PROMPT_CONTAINER")
    monkeypatch.setenv('DOCUMENT_INTELLIGENCE_KEY', 'key')
    monkeypatch.setenv('DOCUMENT_INTELLIGENCE_ENDPOINT', 'endpoint')
    monkeypatch.setenv(
        "AZURE_KEY_VAULT_SECRET_MAP_CONTAINER_NAME", "container")
    monkeypatch.setenv("AZURE_KEY_VAULT_SECRET_MAP_FILE_NAME", "file")
    monkeypatch.setenv("AZURE_KEY_VAULT_URL", "url")
    monkeypatch.setenv("AZURE_SQL_CONNECTION_STRING", "connection_string")
    monkeypatch.setenv("PROMPT_CACHE_TIME", "300")


@pytest.mark.asyncio
async def test_prompt_with_latest_version(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps(
                               {
                                   "id": "14584bb1-4e16-4363-9d72-4d0ba6b577e0"
                               }
                           ), "utf-8"),
                           url='/api/prompts',
                           route_params={
                               'prompt_id': '14584bb1-4e16-4363-9d72-4d0ba6b577e0'},
                           params={'resolveJinja': 'true'})

    mock_trace_context = mocker.Mock()
    model_params = OpenAIModelParameters(0.9, 0.1, 1000, "")
    promptResponseMock = PromptEditorResponseBody(
        version="1.0", id="guid", llm_model="OPENAI", prompt=[], parameters=[], model_parameters=model_params, label="", validation_messages=[])

    with patch("prompt.a_get_prompt_by_id", new_callable=AsyncMock) as mock_a_get_prompt, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompt.return_value = promptResponseMock
        # Mock a_get_prompts_from_sql per sicurezza (nel caso il mock di a_get_prompt_by_id non funzioni)
        mock_a_get_prompts_from_sql.return_value = [promptResponseMock]

        # Act
        func_call = a_prompt_with_latest_version.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        if response.status_code != 200:
            # Debug: stampa il body per vedere l'errore
            try:
                body_bytes = response.get_body() if hasattr(response, 'get_body') else None
                if body_bytes:
                    body = body_bytes.decode('utf-8') if isinstance(body_bytes, bytes) else str(body_bytes)
                    print(f"\n=== ERROR BODY (status {response.status_code}) ===\n{body}\n")
                else:
                    print(f"\n=== ERROR (status {response.status_code}) ===\n{response}\n")
            except Exception as e:
                print(f"\n=== ERROR getting body: {e} ===\n{response}\n")
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_prompt_with_version(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps(
                               {
                                   "id": "14584bb1-4e16-4363-9d72-4d0ba6b577e0",
                                   "version": "1.0"
                               }
                           ), "utf-8"),
                           url='/api/prompts',
                           params={'resolveJinja': 'true'},
                           route_params={'prompt_id': '14584bb1-4e16-4363-9d72-4d0ba6b577e0',
                                         'prompt_version': '1.0'})

    mock_trace_context = mocker.Mock()

    promptResponseMock = PromptEditorResponseBody(
        version="1.0", llm_model="OPENAI", prompt=[], parameters=[], model_parameters=None, label=None, id="guid", validation_messages=[])

    with patch("services.prompt_service.a_get_prompt_by_id", new_callable=AsyncMock) as mock_a_get_prompt:
        mock_a_get_prompt.return_value = promptResponseMock

        # Act
        func_call = a_prompt_with_version.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_prompt_with_version_no_caller(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json'
                           },
                           body=None,
                           url='/api/prompts',
                           params={'resolveJinja': 'true'},
                           route_params={'prompt_id': '14584bb1'})

    mock_trace_context = mocker.Mock()

    # Act
    func_call = a_prompt_with_latest_version.build().get_user_function()
    response = await func_call(req, mock_trace_context)

    # Assert
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_prompt_with_latest_version_malformed_prompt_id(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=None,
                           url='/api/prompts',
                           params={'resolveJinja': 'true'},
                           route_params={'prompt_id': '14584bb1'})

    mock_trace_context = mocker.Mock()

    # Act
    func_call = a_prompt_with_latest_version.build().get_user_function()
    response = await func_call(req, mock_trace_context)

    # Assert
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_prompt_with_version_malformed_prompt_id(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=None,
                           url='/api/prompts',
                           params={'resolveJinja': 'true'},
                           route_params={'prompt_id': '14584bb1', 'prompt_version': '1.0'})

    mock_trace_context = mocker.Mock()

    # Act
    func_call = a_prompt_with_version.build().get_user_function()
    response = await func_call(req, mock_trace_context)

    # Assert
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_prompt_with_latest_version_prompt_id_not_present(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps(
                               {
                                   "id": "14584bb1-4e16-4363-9d72-4d0ba6b577e0"
                               }
                           ), "utf-8"),
                           url='/api/prompts',
                           params={'resolveJinja': 'true'},
                           route_params={'prompt_id': '14584bb1-4e16-4363-9d72-4d0ba6b577e0'})

    mock_trace_context = mocker.Mock()

    with patch("prompt.a_get_prompt_by_id", new_callable=AsyncMock) as mock_a_get_prompt, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompt.side_effect = CustomValidationError(
            1, "label", "prompt id not present")
        mock_a_get_prompts_from_sql.return_value = []

        # Act
        func_call = a_prompt_with_latest_version.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 400


@pytest.mark.asyncio
async def test_prompt_with_latest_version_current_version_not_present(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=None,
                           url='/api/prompts',
                           params={'resolveJinja': 'true'},
                           route_params={'prompt_id': '14584bb1'})

    mock_trace_context = mocker.Mock()

    with patch("prompt.a_get_prompt_by_id", new_callable=AsyncMock) as mock_a_get_prompt, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompt.side_effect = CustomValidationError(
            1, "label", "Current version for prompt  not found")
        mock_a_get_prompts_from_sql.return_value = []

        # Act
        func_call = a_prompt_with_latest_version.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 400


@pytest.mark.asyncio
async def test_prompts(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps([
                               {
                                   "id": "DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517",
                                   "version": "1.0"
                               },
                               {
                                   "id": "DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517"
                               }
                           ]), "utf-8"),
                           url='/api/prompts')

    mock_trace_context = mocker.Mock()

    promptResponseMock = [PromptEditorResponseBody(
        version="1.0", llm_model="OPENAI", id="guid", prompt=[], parameters=[], model_parameters=None, label=None, validation_messages=[])]

    with patch("prompt.a_get_prompts_by_ids", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql_real, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompts_from_sql.return_value = promptResponseMock
        mock_a_get_prompts_from_sql_real.return_value = promptResponseMock

        # Act
        func_call = a_prompts.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_prompts_with_malformed_prompt_id(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps([
                               {
                                   "id": "wrong",
                                   "version": "1.0"
                               },
                               {
                                   "id": "DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517"
                               }
                           ]), "utf-8"),
                           url='/api/prompts')

    mock_trace_context = mocker.Mock()

    with patch("prompt.a_get_prompts_by_ids", new_callable=AsyncMock) as mock_a_get_prompt, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompt.side_effect = Exception("no valid uuid")
        mock_a_get_prompts_from_sql.return_value = []
        # Act
        func_call = a_prompts.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 500


@pytest.mark.asyncio
async def test_prompts_with_wrong_request(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps(
                               {
                                   "id": "DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517",
                                   "version": "1.0"
                               }), "utf-8"),
                           url='/api/prompts')

    mock_trace_context = mocker.Mock()

    # Act
    func_call = a_prompts.build().get_user_function()
    response = await func_call(req, mock_trace_context)

    # Assert
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_prompts_with_no_data(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps([
                               {
                                   "id": "DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517",
                                   "version": "1.0"
                               },
                               {
                                   "id": "DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517"
                               }
                           ]), "utf-8"),
                           url='/api/prompts')

    mock_trace_context = mocker.Mock()

    with patch("prompt.a_get_prompts_by_ids", new_callable=AsyncMock) as mock_a_get_prompt, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompt.side_effect = CustomValidationError(1, "", "error")
        mock_a_get_prompts_from_sql.return_value = []

        # Act
        func_call = a_prompts.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 400


@pytest.mark.asyncio
async def test_prompts_with_exception(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps([
                               {
                                   "id": "DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517",
                                   "version": "1.0"
                               },
                               {
                                   "id": "DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517"
                               }
                           ]), "utf-8"),
                           url='/api/prompts')

    mock_trace_context = mocker.Mock()

    with patch("prompt.a_get_prompts_by_ids", new_callable=AsyncMock) as mock_a_get_prompt, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompt.side_effect = Exception("error")
        mock_a_get_prompts_from_sql.return_value = []

        # Act
        func_call = a_prompts.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 500


@pytest.mark.asyncio
async def test_prompts_with_jinja_exception(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)

    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps([
                               {
                                   "id": "DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517",
                                   "version": "1.0"
                               },
                               {
                                   "id": "DECE6EC0-ED7A-40FC-9AAB-0E28A9E3C517"
                               }
                           ]), "utf-8"),
                           url='/api/prompts')

    mock_trace_context = mocker.Mock()

    with patch("prompt.a_get_prompts_by_ids", new_callable=AsyncMock) as mock_a_get_prompt, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompt.side_effect = Jinja2RenderingError(
            1, "label", "error")
        mock_a_get_prompts_from_sql.return_value = []

        # Act
        func_call = a_prompts.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 500


@pytest.mark.asyncio
async def test_a_resolve_template_ok(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps(
                               {
                                   "template": "Rispondi a {{question}}",
                                   "context": {
                                       "question": "cosa è auu?"
                                   }
                               }), "utf-8"),
                           url='/api/template/resolve')

    mock_trace_context = mocker.Mock()

    templateResponseMock = TemplateResolveResponse(
        "Rispondi a cosa è auu?", [], [])

    with patch("prompt.a_resolve_template_service", new_callable=AsyncMock) as mock_a_resolve_template_service:
        mock_a_resolve_template_service.return_value = templateResponseMock

        # Act
        func_call = a_resolve_template.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_a_resolve_template_exception(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps(
                               {
                                   "template": "Rispondi a {{question}}",
                                   "context": {
                                       "question": "cosa è auu?"
                                   }
                               }), "utf-8"),
                           url='/api/template/resolve')

    mock_trace_context = mocker.Mock()

    with patch("prompt.a_resolve_template_service", new_callable=AsyncMock) as mock_a_resolve_template_service:
        mock_a_resolve_template_service.side_effect = Exception("error")

        # Act
        func_call = a_resolve_template.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 500


@pytest.mark.asyncio
async def test_a_resolve_template_jinja_exception(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                           headers={
                               'Content-Type': 'application/json',
                               'caller-service': 'test-service'
                           },
                           body=bytes(json.dumps(
                               {
                                   "template": "{% extends \"templates.ENRICHMENT_ANCESTOR\" %",
                                   "context": {
                                       "question": "cosa è auu?"
                                   }
                               }), "utf-8"),
                           url='/api/template/resolve')

    mock_trace_context = mocker.Mock()

    with patch("prompt.a_resolve_template_service", new_callable=AsyncMock) as mock_a_resolve_template_service:
        mock_a_resolve_template_service.side_effect = Jinja2RenderingError(
            1, None, "error jinja")

        # Act
        func_call = a_resolve_template.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 400



@pytest.mark.asyncio
async def test_prompt_with_version(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                            headers={
                                'Content-Type': 'application/json',
                                'caller-service': 'test-service'
                            },
                            body=bytes(json.dumps(
                                {
                                    "id": "14584bb1-4e16-4363-9d72-4d0ba6b577e0",
                                    "version": "1.0"
                                }
                            ), "utf-8"),
                            url='/api/prompts',
                            params={'resolveJinja': 'true'},
                            route_params={'prompt_id': '14584bb1-4e16-4363-9d72-4d0ba6b577e0',
                                            'prompt_version': '1.0'})

    mock_trace_context = mocker.Mock()

    promptResponseMock = PromptEditorResponseBody(
        version="1.0", llm_model="OPENAI", prompt=[], parameters=[], model_parameters=None, label=None, id="guid", validation_messages=[])

    with patch("prompt.a_get_prompt_by_id", new_callable=AsyncMock) as mock_a_get_prompt, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompt.return_value = promptResponseMock
        mock_a_get_prompts_from_sql.return_value = [promptResponseMock]

        # Act
        func_call = a_prompt_with_version.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_prompt_with_version_invalid_prompt_id(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                            headers={
                                'Content-Type': 'application/json',
                                'caller-service': 'test-service'
                            },
                            body=bytes(json.dumps(
                                {
                                    "id": "14584bb1-4e16-4363-9d72-4d0ba6b577e0",
                                    "version": "1.0"
                                }
                            ), "utf-8"),
                            url='/api/prompts',
                            params={'resolveJinja': 'true'},
                            route_params={'prompt_id': 'invalid-uuid',
                                            'prompt_version': '1.0'})

    mock_trace_context = mocker.Mock()

    # Act
    func_call = a_prompt_with_version.build().get_user_function()
    response = await func_call(req, mock_trace_context)

    # Assert
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_prompt_with_version_validation_error(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                            headers={
                                'Content-Type': 'application/json',
                                'caller-service': 'test-service'
                            },
                            body=bytes(json.dumps(
                                {
                                    "invalid_field": "value"
                                }
                            ), "utf-8"),
                            url='/api/prompts',
                            params={'resolveJinja': 'true'},
                            route_params={'prompt_id': '14584bb1-4e16-4363-9d72-4d0ba6b577e0',
                                            'prompt_version': '1.0'})

    mock_trace_context = mocker.Mock()

    # Act
    func_call = a_prompt_with_version.build().get_user_function()
    response = await func_call(req, mock_trace_context)

    # Assert
    assert response.status_code == 500


@pytest.mark.asyncio
async def test_prompt_with_version_jinja2_rendering_error(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                            headers={
                                'Content-Type': 'application/json',
                                'caller-service': 'test-service'
                            },
                            body=bytes(json.dumps(
                                {
                                    "id": "14584bb1-4e16-4363-9d72-4d0ba6b577e0",
                                    "version": "1.0"
                                }
                            ), "utf-8"),
                            url='/api/prompts',
                            params={'resolveJinja': 'true'},
                            route_params={'prompt_id': '14584bb1-4e16-4363-9d72-4d0ba6b577e0',
                                            'prompt_version': '1.0'})

    mock_trace_context = mocker.Mock()

    with patch("prompt.a_get_prompt_by_id", new_callable=AsyncMock) as mock_a_get_prompt, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompt.side_effect = Jinja2RenderingError(
            1, "label", "error")
        mock_a_get_prompts_from_sql.return_value = []

        # Act
        func_call = a_prompt_with_version.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 400


@pytest.mark.asyncio
async def test_prompt_with_version_custom_validation_error(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                            headers={
                                'Content-Type': 'application/json',
                                'caller-service': 'test-service'
                            },
                            body=bytes(json.dumps(
                                {
                                    "id": "14584bb1-4e16-4363-9d72-4d0ba6b577e0",
                                    "version": "1.0"
                                }
                            ), "utf-8"),
                            url='/api/prompts',
                            params={'resolveJinja': 'true'},
                            route_params={'prompt_id': '14584bb1-4e16-4363-9d72-4d0ba6b577e0',
                                            'prompt_version': '1.0'})

    mock_trace_context = mocker.Mock()

    with patch("prompt.a_get_prompt_by_id", new_callable=AsyncMock) as mock_a_get_prompt, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompt.side_effect = CustomValidationError(
            1, "label", "error")
        mock_a_get_prompts_from_sql.return_value = []

        # Act
        func_call = a_prompt_with_version.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 400


@pytest.mark.asyncio
async def test_prompt_with_version_internal_server_error(mocker, monkeypatch):
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)

    req = func.HttpRequest(method='POST',
                            headers={
                                'Content-Type': 'application/json',
                                'caller-service': 'test-service'
                            },
                            body=bytes(json.dumps(
                                {
                                    "id": "14584bb1-4e16-4363-9d72-4d0ba6b577e0",
                                    "version": "1.0"
                                }
                            ), "utf-8"),
                            url='/api/prompts',
                            params={'resolveJinja': 'true'},
                            route_params={'prompt_id': '14584bb1-4e16-4363-9d72-4d0ba6b577e0',
                                            'prompt_version': '1.0'})

    mock_trace_context = mocker.Mock()

    with patch("prompt.a_get_prompt_by_id", new_callable=AsyncMock) as mock_a_get_prompt, \
         patch("logics.prompts_service.a_get_prompts_from_sql", new_callable=AsyncMock) as mock_a_get_prompts_from_sql, \
         patch("logics.prompts_service.extract_prompt_from_database", new_callable=AsyncMock) as mock_extract:
        mock_a_get_prompt.side_effect = Exception("error")
        mock_a_get_prompts_from_sql.return_value = []

        # Act
        func_call = a_prompt_with_version.build().get_user_function()
        response = await func_call(req, mock_trace_context)

        # Assert
        assert response.status_code == 500



