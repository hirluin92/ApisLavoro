import pytest
from unittest.mock import AsyncMock, patch
from services.document_intelligence import analyze_layout, get_document_intelligence_client
from models.configurations.document_intelligence import DocumentIntelligenceSettings
from azure.ai.documentintelligence.models import AnalyzeResult, AnalyzeDocumentRequest


@pytest.mark.asyncio
async def test_analyze_layout():
    # Arrange
    with patch('services.document_intelligence.get_document_intelligence_client') as mock_get_client, \
        patch('services.document_intelligence.DocumentIntelligenceSettings') as mock_settings:

        mock_settings.return_value = DocumentIntelligenceSettings(endpoint="fake_endpoint", key="fake_key", model="fake_model")

        mock_client = AsyncMock()
        mock_get_client.return_value = mock_client

        mock_poller = AsyncMock()
        mock_client.begin_analyze_document.return_value = mock_poller

        expected_result = AnalyzeResult()
        mock_poller.result.return_value = expected_result

        document = b"fake_document"
        output_format = "fake_format"

        # Act
        result = await analyze_layout(document, output_format)

        # Assert
        mock_get_client.assert_called_once_with("fake_endpoint", "fake_key")
        mock_client.begin_analyze_document.assert_called_once_with(
            analyze_request=AnalyzeDocumentRequest(bytes_source=document),
            model_id="fake_model",
            output_content_format=output_format
        )
        mock_poller.result.assert_called_once()
        assert result == expected_result
