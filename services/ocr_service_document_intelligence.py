from logics.ocr_service_base import OCRServiceBase
from models.apis.ocr_request import OCRRequest
from models.apis.ocr_response import OCRResponse
from services.logging import Logger
import services.document_intelligence as document_intelligence


class OCRServiceDocumentIntelligence(OCRServiceBase):
    @staticmethod
    def model_id():
        return "DOCUMENT_INTELLIGENCE"

    async def execute(
        self, file_content: bytes, request: OCRRequest, logger: Logger
    ) -> OCRResponse:

        output_format = request.optional.get("output_format", "text")

        result = await document_intelligence.analyze_layout(
            document=file_content, outputFormat=output_format
        )

        response = OCRResponse()
        response.fulltext = result.content
        response.provider_output = result

        return response
