import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from services.embedding_service_openai import EmbeddingServiceOpenAI
from services.logging import Logger


@pytest.mark.asyncio
async def test_a_get_embedding_success():
    text = "test text"
    secret = "test_secret"
    logger = MagicMock(Logger)

    mock_embeddings = AsyncMock()
    mock_embeddings.aembed_query.return_value = [0.1, 0.2, 0.3]

    with patch('services.embedding_service_openai.AzureOpenAIEmbeddings', return_value=mock_embeddings), \
            patch('services.embedding_service_openai.OpenAISettings', return_value=MagicMock()):
        service = EmbeddingServiceOpenAI()
        result = await service.a_get_embedding(text, logger, secret)

        assert result == [0.1, 0.2, 0.3]
        mock_embeddings.aembed_query.assert_called_once_with(text)


@pytest.mark.asyncio
async def test_a_get_embedding_failure():
    text = "test text"
    secret = "test_secret"
    logger = MagicMock(Logger)

    mock_embeddings = AsyncMock()
    mock_embeddings.aembed_query.side_effect = Exception("Test exception")

    with patch('services.embedding_service_openai.AzureOpenAIEmbeddings', return_value=mock_embeddings), \
            patch('services.embedding_service_openai.OpenAISettings', return_value=MagicMock()):
        service = EmbeddingServiceOpenAI()

        with pytest.raises(RuntimeError, match="Error during embedding generation"):
            await service.a_get_embedding(text, logger, secret)

        mock_embeddings.aembed_query.assert_called_once_with(text)
