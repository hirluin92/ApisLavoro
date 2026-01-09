import json
from aiohttp import ClientSession
#from tenacity import retry, stop_after_attempt, wait_exponential
from models.apis.search_request import SearchRequest
from models.apis.search_response import SearchResponse
from models.configurations.search import SearchSettings
from costants import query_type
from services.logging import Logger
from azure.identity import DefaultAzureCredential

async def a_query(embedding: list[float], request: SearchRequest, logger: Logger, session: ClientSession) -> SearchResponse:
    settings = SearchSettings()
    headers = {"Content-Type": "application/json"}

    if settings.authentication_method == "APIKey":
        headers['api-key'] = settings.key
    else:
        credential = DefaultAzureCredential()
        token = credential.get_token("https://search.azure.com/.default").token 
        headers['Authorization'] = f"Bearer {token}"

    params = {"api-version": settings.api_version}

    payload = {
        "search": request.query_text,
    }

    if len(request.filter) > 0:
        payload["filter"] = request.filter

    if len(request.select_fields) > 0:
        payload["select"] = request.select_fields

    if request.top > 0:
        payload["top"] = request.top

    # Parametro obbligatorio
    semanticConfiguration = request.extended_properties["semantic_configuration"]

    # Parametro opzionale
    semanticK = "5"
    if (request.extended_properties and "semanticK" in request.extended_properties):
        semanticK = request.extended_properties["semanticK"]    
    
    # Parametro opzionale
    payload["searchMode"] = "all"
    if (request.extended_properties and "searchMode" in request.extended_properties):
        payload["searchMode"] = request.extended_properties["searchMode"]    

    # Parametro opzionale
    ignore_reranker_score = False
    if (request.extended_properties and 
        "ignore_reranker_score" in request.extended_properties and 
        request.extended_properties.get("ignore_reranker_score", False) == "true"):
        ignore_reranker_score = True

    # Parametro obbligatorio se la ricerca è vettoriale
    vectorQueries_fields = ""
    if (request.extended_properties and "vector_queries_fields" in request.extended_properties):
        vectorQueries_fields = request.extended_properties["vector_queries_fields"]    
        
    if (request.query_type == "fulltext"):
        payload["queryType"] = query_type.simple_query_type
    else:        
        payload["queryType"] = query_type.semantic_query_type
        payload["semanticConfiguration"] = semanticConfiguration    
        payload["vectorQueries"] = [
            {
                "vector": embedding,
                "fields": vectorQueries_fields,
                "kind": "vector",
                "k": semanticK,
            }
        ]
    
    if(ignore_reranker_score):
        del payload["queryType"]
        del payload["semanticConfiguration"] #cancella query_type e semanticConfiguration

    data = json.dumps(payload)
    
    # rimuovo il vettore degli embedding nel payload, per poter salvare la richiesta 
    payload["vectorQueries"][0]["vector"] = "Omitted for logs"
    
    endpoint: str = settings.endpoint + "/indexes/" + request.index + "/docs/search"

    
    async with session.post(endpoint,
                            data=data,
                            headers= headers,
                            params = params) as result:
        payload = await result.json()

        if not (result.status>=200 and result.status<300):
            raise Exception(payload)

        response = SearchResponse()
        response = payload

        return response

    
