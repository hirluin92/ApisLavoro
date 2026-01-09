import azure.functions as func
from logics.ocr_service_factory import OCRServiceFactory
from models.apis.ocr_request import OCRRequest
from utils.http_problem import Problem
from services.logging import LoggerBuilder
import json
from pydantic import ValidationError
from costants import event_type as event_types


bp = func.Blueprint()

@bp.route(route="ocr", auth_level=func.AuthLevel.ANONYMOUS, methods=['POST'])
async def a_ocr(req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    with LoggerBuilder(__name__, context) as logger:
        logger.info('OCR request')

        try:
            # Controllo per la chiave "caller-service" nell'header
            caller_service = req.headers.get('caller-service')
            if not caller_service:
                problem = Problem(400, "Bad Request", "Missing 'caller-service' header", None, None)
                return func.HttpResponse(json.dumps(problem.to_dict()), status_code=400, mimetype="application/problem+json")

            # Log dell'header "caller-service"
            logger.track_event("CallerServiceHeader", {"caller-service": caller_service})
            
            # Chiamo un metodo asincrono da un metodo sincrono (non utilizzata su OCR)
            # secret = asyncio.run(a_get_secret_key(caller_service, logger))
            
            
            # Verifica che la richiesta abbia un file
            if not req.files:
                raise ValueError("No file found in the request")

            # Ottieni il file e i dati JSON dalla richiesta
            json_data = req.form.get('data')
            
            file = req.files['file']
            # file_name = file.filename
            # content_type = file.content_type

            # Verifica che i dati JSON siano presenti
            if not json_data:
                raise ValueError("No JSON data found in the request")

            # Convalida e deserializza i dati JSON
            req_body = json.loads(json_data)
            ocr_request = OCRRequest.model_validate(req_body)

            logger.track_event(event_types.ocr_input_received_event,
                            {
                                "requestBody":  json.dumps(req_body, ensure_ascii = False).encode('utf-8'),
                                "callerService": caller_service
                            })
            
            # Converto il contenuto del file
            file_base64 = file.stream.read()

            # Ottieni il servizio OCR basato sull'ID del provider
            service = OCRServiceFactory.get_instance(ocr_request.provider_id)
            result = await service.execute(file_base64, ocr_request, logger)

            if result:
                json_content = json.dumps(result, default=lambda x: x.__dict__, ensure_ascii = False).encode('utf-8')
                
                logger.track_event(event_types.ocr_output_ready_event, 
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
            problem = Problem(422, str(e), None, None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                    status_code=422,
                                    mimetype="application/problem+json")
        except Exception as e:
            logger.exception(e.args[0])
            problem = Problem(500, "Internal server error", e.args[0], None, None)
            return func.HttpResponse(
                json.dumps(problem.to_dict()),
                status_code=500,
                mimetype="application/problem+json")



