from functools import cache
from azure.core.credentials import AzureKeyCredential
from azure.ai.documentintelligence.aio import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeResult
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest
from tenacity import retry, stop_after_attempt, wait_exponential
from models.configurations.document_intelligence import DocumentIntelligenceSettings


@cache
def get_document_intelligence_client(endpoint, key) -> DocumentIntelligenceClient:
    document_intelligence_client = DocumentIntelligenceClient(
        endpoint=endpoint, credential=AzureKeyCredential(key)
    )
    return document_intelligence_client


@retry(
    wait=wait_exponential(multiplier=1, min=4, max=10),
    stop=stop_after_attempt(3),
    reraise=True,
)
async def analyze_layout(document: bytes, outputFormat: str):
    settings = DocumentIntelligenceSettings()

    document_intelligence_client = get_document_intelligence_client(
        settings.endpoint, settings.key
    )

    poller = await document_intelligence_client.begin_analyze_document(
        analyze_request=AnalyzeDocumentRequest(bytes_source=document),
        model_id=settings.model,
        output_content_format= outputFormat
    )

    result: AnalyzeResult = await poller.result()

    return result
