from typing import List

from aiohttp import ClientSession
from logics.embedding_service_factory import EmbeddingServiceFactory
from logics.search_service_base import SearchServiceBase
from models.apis.search_request import SearchRequest
from models.apis.search_response import SearchResponse
from services.azure_search import a_query as a_azuresearch_query
from costants import event_type as event_types
from services.logging import Logger

class SearchServiceAzureNoEmbedding(SearchServiceBase):

    @staticmethod
    def model_id():
        return "AZURESEARCH_NE"

    async def a_execute(self, request: SearchRequest, logger: Logger, session: ClientSession, secret: str) -> SearchResponse:

        # Ottieni il servizio di embedding basato sull'ID del provider
        embedding_provider_id = request.extended_properties["embedding_model_id"]
        embedding_service = EmbeddingServiceFactory.get_instance(embedding_provider_id)

        embedding: List[float] = None
        if request.query_type == "vector" or request.query_type == "hybrid":
            logger.track_event(event_types.embedding_input_received_event, dict())
            embedding = await embedding_service.a_get_embedding(request.query_text, logger= logger, secret= secret)
            logger.track_event(event_types.embedding_output_ready_event, dict())

        results = await a_azuresearch_query(
            embedding=embedding, 
            request = request,
            logger=logger,
            session= session
        )

        response = SearchResponse()
        response.result = results

        return response
