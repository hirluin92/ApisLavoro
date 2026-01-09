from typing import List

from langchain_openai import AzureOpenAIEmbeddings
from logics.embedding_service_base import EmbeddingServiceBase
from models.configurations.openai import OpenAISettings
from services.logging import Logger


class EmbeddingServiceOpenAI(EmbeddingServiceBase):
    @staticmethod
    def model_id():\
        return "OPENAI"
    
    async def a_get_embedding(self, text: str, logger: Logger, secret: str) -> List[float]:
        """
        Generate an embedding from text
        """
        settings = OpenAISettings()
        
        try:
            embeddings = AzureOpenAIEmbeddings(azure_endpoint=settings.embedding_endpoint,
                                               azure_deployment=settings.embedding_deployment_model,
                                               api_key=secret,
                                               api_version=settings.api_version, 
                                               check_embedding_ctx_length=False)
            return await embeddings.aembed_query(text)
        except Exception as e:
            logger.error(f"Error: {e}")
            raise RuntimeError("Error during embedding generation")
