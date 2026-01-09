from logics.search_service_base import SearchServiceBase
import services
import services.search_service_azure_no_emb 


class SearchServiceFactory:
    @staticmethod
    def get_instance(provider_id: str) -> SearchServiceBase:

        provider_id = provider_id.upper()

        if provider_id == services.search_service_azure_no_emb.SearchServiceAzureNoEmbedding().model_id():
            return services.search_service_azure_no_emb.SearchServiceAzureNoEmbedding()
        

        # Gestore di default        
        return services.search_service_azure_no_emb.SearchServiceAzureNoEmbedding()
    