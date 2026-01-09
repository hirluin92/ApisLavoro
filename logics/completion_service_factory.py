from logics.completion_service_base import CompletionServiceBase
import services
import services.completion_service_mistralai
import services.completion_service_openai 


class CompletionServiceFactory:
    @staticmethod
    def get_instance(model_id: str) -> CompletionServiceBase:

        model_id = model_id.upper()

        if model_id == services.completion_service_openai.CompletionServiceOpenAI.model_id():
            return services.completion_service_openai.CompletionServiceOpenAI()
        
        if model_id == services.completion_service_mistralai.CompletionServiceMistralAI.model_id():
            return services.completion_service_mistralai.CompletionServiceMistralAI()

        # Gestore di default        
        return services.completion_service_openai.CompletionServiceOpenAI()
    