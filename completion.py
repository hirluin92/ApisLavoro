from pydantic import ValidationError 
from logics.completion_service_factory import CompletionServiceFactory
from utils.http_problem import Problem 
import json
from models.apis.completion_request import CompletionRequest
from services.logging import LoggerBuilder
import azure.functions as func 
from costants import event_type as event_types
from utils.secret_key_manager import a_get_secret_key
from exceptions.custom_validation_error import CustomValidationError
from exceptions.jinja2_rendering_error import Jinja2RenderingError

bp = func.Blueprint() 

@bp.route(route="completion", auth_level=func.AuthLevel.ANONYMOUS, methods=['POST'])
async def a_completion(req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    with LoggerBuilder(__name__, context) as logger:
        logger.info('completion request')

        try:
            
            # Controllo per la chiave "caller-service" nell'header
            caller_service = req.headers.get('caller-service')
            if not caller_service:
                problem = Problem(400, "Bad Request", "Missing 'caller-service' header", None, None)
                return func.HttpResponse(json.dumps(problem.to_dict()), status_code=400, mimetype="application/problem+json")

            # Log dell'header "caller-service"
            logger.track_event("CallerServiceHeader", {"caller-service": caller_service})
            
            # Leggi header opzionale per specificare il deployment model (funzionalità locale)
            deployment_model_header = req.headers.get('deployment-model') or req.headers.get('model-version')
            if deployment_model_header:
                logger.info(f"📌 Deployment model from header: {deployment_model_header}")
            
            # Recupero secret da Key Vault (con fallback per test locali)
            try:
                secret = await a_get_secret_key(caller_service)
            except Exception as kv_error:
                # Fallback per test locali: usa la chiave OpenAI direttamente se disponibile
                import os
                openai_key = os.getenv("AZURE_OPENAI_COMPLETION_KEY") or os.getenv("AZURE_OPENAI_KEY")
                if openai_key:
                    logger.warning(f"Key Vault failed ({type(kv_error).__name__}: {kv_error}), using local OpenAI key from environment variables")
                    secret = openai_key
                else:
                    logger.exception(f"a_get_secret_key failed: {type(kv_error).__name__}: {kv_error}")
                    problem = Problem(500, "Internal server error", f"Cannot retrieve secret key: {str(kv_error)}. For local testing, set AZURE_OPENAI_COMPLETION_KEY in local.settings.json", None, None)
                    return func.HttpResponse(json.dumps(problem.to_dict()),
                                            status_code=500,
                                            mimetype="application/problem+json")

            # Parsing del body JSON con gestione errori esplicita
            # Prova prima req.get_json(), poi fallback a req.get_body() se necessario
            req_body = None
            try:
                # Metodo preferito: req.get_json() (più affidabile in Azure Functions)
                req_body = req.get_json()
                if req_body is None:
                    raise ValueError("Request body is empty")
            except (ValueError, TypeError, AttributeError) as json_error:
                # Se req.get_json() fallisce, prova con req.get_body() e parsing manuale
                logger.warning(f"req.get_json() failed ({type(json_error).__name__}: {json_error}), trying req.get_body()")
                try:
                    body_bytes = req.get_body()
                    if not body_bytes or len(body_bytes) == 0:
                        raise ValueError("Request body is empty")
                    
                    body_str = body_bytes.decode('utf-8')
                    if not body_str or body_str.strip() == '':
                        raise ValueError("Request body is empty")
                    
                    req_body = json.loads(body_str)
                except json.JSONDecodeError as decode_error:
                    logger.exception(f"JSON decode error from get_body(): {decode_error}")
                    raise ValueError(f"HTTP request does not contain valid JSON data: {decode_error}")
                except Exception as body_error:
                    logger.exception(f"Failed to parse body with get_body(): {type(body_error).__name__}: {body_error}")
                    raise ValueError(f"HTTP request does not contain valid JSON data: {body_error}")
            except Exception as parse_error:
                logger.exception(f"Unexpected error parsing body: {type(parse_error).__name__}: {parse_error}")
                raise ValueError(f"HTTP request does not contain valid JSON data: {parse_error}")

            # Validazione del modello
            try:
                request = CompletionRequest.model_validate(req_body)
            except ValidationError as validation_error:
                # Rilancia ValidationError per essere catturato dal blocco except ValidationError
                logger.exception(f"CompletionRequest validation failed: {validation_error.errors()}")
                raise
            except Exception as validation_error:
                logger.exception(f"CompletionRequest validation failed: {type(validation_error).__name__}: {validation_error}")
                raise
            
            # Se presente, sovrascrivi deployment_model con quello dell'header (funzionalità locale)
            if deployment_model_header:
                request.deployment_model = deployment_model_header
                logger.info(f"✅ Using deployment model from header: {deployment_model_header}")
            
            logger.track_event(event_types.completion_input_received_event,
                            {
                                "requestBody":  json.dumps(req_body, ensure_ascii = False).encode('utf-8'),
                                "callerService": caller_service
                            })
            
            service = CompletionServiceFactory.get_instance(request.llm_model_id)
            
            result = await service.a_execute(request, logger, secret = secret)

            if result:
                json_content = json.dumps(result, default=lambda x: x.__dict__, ensure_ascii = False).encode('utf-8')

                logger.track_event(event_types.completion_output_ready_event, 
                                    {
                                        "response":  json_content
                                    })
                
                return func.HttpResponse(json_content, mimetype="application/json")
        
        except ValidationError as e:
                problem = Problem(422, "Bad Request", e.errors(), None, None)
                return func.HttpResponse(json.dumps(problem.to_dict()),
                                        status_code=422,
                                            mimetype="application/problem+json")
        except CustomValidationError as e:
            # Gestione errori di validazione specifici (prompt non trovato, versione non trovata, ecc.)
            problem = Problem(400, "Validation error", e.message, None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                    status_code=400,
                                    mimetype="application/problem+json")
        except Jinja2RenderingError as e:
            # Gestione errori di rendering Jinja2
            instance = f"prompt request #{e.prompt_index + 1}"
            if e.prompt_label:
                instance += f" ({e.prompt_label})"
            problem = Problem(400, "Jinja2 rendering error", e.message, None, instance)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                    status_code=400,
                                    mimetype="application/problem+json")
        except ValueError as e:
            error_message = str(e)
            # Distingui tra errori di parsing JSON e altri ValueError
            if "HTTP request does not contain valid JSON data" in error_message or "Request body is empty" in error_message:
                status_code = 422
                problem = Problem(422, "HTTP request does not contain valid JSON data", error_message, None, None)
            else:
                # Altri ValueError (es. Key Vault, configurazione, ecc.)
                status_code = 500
                logger.exception(f"ValueError: {error_message}")
                problem = Problem(500, "Internal server error", error_message, None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                        status_code=status_code,
                                        mimetype="application/problem+json")
                          
        except Exception as e:
            logger.exception(f"Exception: {type(e).__name__}: {str(e)}")
            error_detail = str(e.args[0]) if e.args else str(e)
            problem = Problem(500, "Internal server error", error_detail, None, None)
            return func.HttpResponse(
                json.dumps(problem.to_dict()),
                status_code= 500,
                mimetype="application/problem+json")
