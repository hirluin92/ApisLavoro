import json
from pydantic import ValidationError
from logics.search_service_factory import SearchServiceFactory
from models.apis.search_request import SearchRequest
from services.logging import LoggerBuilder
import azure.functions as func
from utils.http_problem import Problem 
from costants import event_type as event_types
import aiohttp

from utils.secret_key_manager import a_get_secret_key

bp = func.Blueprint() 

@bp.route(route="search", auth_level=func.AuthLevel.ANONYMOUS, methods=['POST'])
async def a_search(req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    with LoggerBuilder(__name__, context) as logger:
        logger.info('search request')

        try:
            # Controllo per la chiave "caller-service" nell'header
            caller_service = req.headers.get('caller-service')
            if not caller_service:
                problem = Problem(400, "Bad Request", "Missing 'caller-service' header", None, None)
                return func.HttpResponse(json.dumps(problem.to_dict()), status_code=400, mimetype="application/problem+json")

            # Log dell'header "caller-service"
            logger.track_event("CallerServiceHeader", {"caller-service": caller_service})
            
            secret = await a_get_secret_key(caller_service + "-Embedding")
            
            # Validazione del modello
            req_body = req.get_json()
            request = SearchRequest.model_validate(req_body)
            
            logger.track_event(event_types.search_input_received_event,
                            {
                                "requestBody":  json.dumps(req_body, ensure_ascii = False).encode('utf-8'),
                                "callerService": caller_service
                            })        
            async with aiohttp.ClientSession(raise_for_status=False) as session:
                service = SearchServiceFactory.get_instance(request.provider_id)
                result = await service.a_execute(request, logger, session, secret = secret)

                if result:
                    json_content = json.dumps(result, default=lambda x: x.__dict__, ensure_ascii = False).encode('utf-8')
                    
                    # Traccio la richiesta e la risposta
                    logger.track_event(event_types.search_output_ready_event, 
                                        {
                                            "response":  json_content,
                                            "callerService": caller_service
                                        })      
                    
                    return func.HttpResponse(json_content, mimetype="application/json")
        
        except ValidationError as e:
                problem = Problem(422, "Bad Request", e.errors(), None, None)
                return func.HttpResponse(json.dumps(problem.to_dict()),
                                        status_code=422,
                                            mimetype="application/problem+json")
        except ValueError as e:
            problem = Problem(422, "HTTP request does not contain valid JSON data", None, None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                        status_code=422,
                                        mimetype="application/problem+json")
        except Exception as e:
            print("EXCEPTION: ", e)
            logger.exception(str(e.args[0]))
            problem = Problem(500, "Internal server error", e.args[0])
            return func.HttpResponse(
                json.dumps(problem.to_dict()),
                status_code= 500,
                mimetype="application/problem+json")  