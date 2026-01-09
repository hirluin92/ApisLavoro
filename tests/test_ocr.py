import json
import pytest
from tests.mock_logging import set_mock_logger_builder
import azure.functions as func
from ocr import a_ocr as ocr_endpoint

@pytest.fixture
def mock_document_intelligence_client(mocker):
    mock_client = mocker.Mock()
    mock_poller = mocker.Mock()
    mock_result = mocker.Mock()
    mock_result.content = "Mocked Content"
    mock_result.paragraphs = [mocker.Mock(role="header", content="Mocked Paragraph")]
    mock_result.tables = [
        mocker.Mock(
            row_count=2,
            column_count=3,
            cells=[
                mocker.Mock(content="Cell 1", row_index=0, column_index=0, kind="data"),
                mocker.Mock(content="Cell 2", row_index=0, column_index=1, kind="data"),
            ],
        )
    ]
    mock_poller.result.return_value = mock_result
    mock_client.begin_analyze_document.return_value = mock_poller
    return mock_client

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
                           url='/api/ocr')

    mock_trace_context = mocker.Mock()

    # Act
    func_call = ocr_endpoint.build().get_user_function()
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
                           url='/api/ocr')
    mock_trace_context = mocker.Mock()
    # Act
    func_call = ocr_endpoint.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    # Assert
    assert response.status_code == 422
    
@pytest.mark.asyncio    
async def test_query_success(mocker, monkeypatch):
    
    # Arrange
    set_mock_env(monkeypatch)
    set_mock_logger_builder(mocker)
    mock_trace_context = mocker.Mock()
    
    # Creazione di un oggetto file mock
    mock_file = mocker.Mock()
    mock_file.filename = "test_file.txt"
    mock_file.read.return_value = b"Contenuto del file di test"
    
    req_body = { 
            "provider_id": "DOCUMENT_INTELLIGENCE",
            "optional": {
                "key1": "value1",
                "key2": "value2"
            }
    }

    req_body_json = json.dumps(req_body)

    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    delimiter = f'--{boundary}\r\n'
    close_delimiter = f'\r\n--{boundary}--\r\n'
    
    file_content = mock_file.read()
    file_part = (
        f'Content-Disposition: form-data; name="file"; filename="filetest.txt"\r\n'
        f'Content-Type: text/plain\r\n\r\n'
        f'{file_content.decode("utf-8")}\r\n'
    )
    
    json_part = (
        f'Content-Disposition: form-data; name="data"\r\n\r\n'
        f'{req_body_json}\r\n'
    )


    body = (
        f'{delimiter}'
        f'{json_part}'
        f'{delimiter}'
        f'{file_part}'
        f'{close_delimiter}'
    )
    
    body_bytes = body.encode('utf-8')
    
    req = func.HttpRequest(method='POST',
                           url='/api/ocr',
                           headers={
                               'Content-Type': f'multipart/form-data; boundary={boundary}',
                               'Content-Length': str(len(body_bytes)),
                               'caller-service': 'test-service' 
                            },
                            body=body_bytes
                           )
    
    mocker.patch(
        "services.document_intelligence.get_document_intelligence_client",
         return_value=mock_document_intelligence_client
    )
    
    analyze_layout_return_value = mocker.Mock()
    analyze_layout_return_value.content = "questo è il testo estratto",
    
    mocker.patch("services.document_intelligence.analyze_layout", return_value = analyze_layout_return_value)
    
    # Act
    func_call = ocr_endpoint.build().get_user_function()
    response = await func_call(req, mock_trace_context)
    # Assert
    assert response.status_code == 200