from logics.embedding_service_base import EmbeddingServiceBase
import services
import services.completion_service_mistralai
import services.completion_service_openai
import services.embedding_service_openai 


class EmbeddingServiceFactory:
    @staticmethod
    def get_instance(model_id: str) -> EmbeddingServiceBase:

        model_id = model_id.upper()

        if model_id == services.embedding_service_openai.EmbeddingServiceOpenAI.model_id():
            return services.embedding_service_openai.EmbeddingServiceOpenAI()

        # Gestore di default        
        return services.embedding_service_openai.EmbeddingServiceOpenAI()
    