from logics.ocr_service_base import OCRServiceBase
import services
import services.completion_service_mistralai
import services.completion_service_openai
import services.ocr_service_document_intelligence 


class OCRServiceFactory:
    @staticmethod
    def get_instance(model_id: str) -> OCRServiceBase:

        model_id = model_id.upper()

        if model_id == services.ocr_service_document_intelligence.OCRServiceDocumentIntelligence().model_id():
            return services.ocr_service_document_intelligence.OCRServiceDocumentIntelligence()
        

        # Gestore di default        
        return services.ocr_service_document_intelligence.OCRServiceDocumentIntelligence()
    