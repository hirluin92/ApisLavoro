"""This module contains the Azure Functions for the prompt service"""

import json
from unittest.mock import AsyncMock
import azure.functions as func
from pydantic import TypeAdapter, ValidationError
from exceptions.custom_validation_error import CustomValidationError
from exceptions.jinja2_rendering_error import Jinja2RenderingError
from logics.prompts_service import is_valid_uuid, a_resolve_template_service
from models.apis.prompt_request import AggregatePromptRequestItem, PromptRequest
from services.prompt_service import a_get_prompt_by_id, a_get_prompts_by_ids
from models.apis.template_resolve_request import TemplateResolveRequest
from utils.http_problem import Problem
from services.logging import LoggerBuilder
from costants import event_type as event_types

bp = func.Blueprint()


@bp.route(route="prompts/{prompt_id}", auth_level=func.AuthLevel.ANONYMOUS, methods=['POST'])
async def a_prompt_with_latest_version(
        req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    """Get the latest version of a prompt"""
    with LoggerBuilder(__name__, context) as logger:
        logger.info('prompts request')

        prompt_id = req.route_params.get('prompt_id')
        if not is_valid_uuid(prompt_id):
            problem = Problem(400, "Bad Request",
                              "Invalid prompt ID", None, None)
            return func.HttpResponse(
                json.dumps(problem.to_dict()), status_code=400, mimetype="application/problem+json")
        prompt_version = None
        resolveJinja = req.params.get('resolveJinja', 'true').lower()

        # Validazione del modello
        req_body = req.get_json()
        try:
            request = TypeAdapter(
                PromptRequest).validate_python(req_body)
        except ValidationError as e:
            problem = Problem(422, "Bad Request", e.errors(), None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                     status_code=422,
                                     mimetype="application/problem+json")
        try:
            prompt = await a_get_prompt_by_id(
                prompt_id=prompt_id,
                logger=logger,
                prompt_version=prompt_version,
                context=request.context or {},
                resolve_jinja=(resolveJinja == 'true')
            )
            response = [prompt]  # Converti in lista per compatibilità HTTP response
            json_content = json.dumps(response, cls=CustomEncoder, ensure_ascii = False).encode('utf-8')
            logger.info('json content built')

            # Traccio la richiesta e la risposta
            logger.track_event(event_types.prompt_output_ready_event,
                               {
                                   "response":  json_content.decode('utf-8') if isinstance(json_content, bytes) else json_content,
                               })

            logger.info('event tracked')
            return func.HttpResponse(json_content,
                                     status_code=200,
                                     mimetype="application/json")

        except Jinja2RenderingError as e:
            instance = f"prompt request #{e.prompt_index + 1}"
            if e.prompt_label:
                instance += f" ({e.prompt_label})"
            problem = Problem(
                400, "Jinja2 rendering error", e.message, None, instance)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                     status_code=400,
                                     mimetype="application/problem+json")

        except CustomValidationError as e:
            problem = Problem(
                400, "Validation error", e.message, None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                     status_code=400,
                                     mimetype="application/problem+json")
        except Exception as e:
            # Log dettagliato per debugging
            import traceback
            error_trace = traceback.format_exc()
            if len(e.args) > 0:
                logger.exception(f"Exception: {type(e).__name__}: {e.args}")
                error_detail = str(e.args[0]) if e.args[0] else str(e)
            else:
                logger.exception(f"Exception: {type(e).__name__}: {str(e)}")
                error_detail = str(e)
            
            # Aggiungi tipo eccezione al dettaglio
            error_detail = f"{type(e).__name__}: {error_detail}"

            problem = Problem(500, "Internal server error",
                              error_detail, None, None)
            return func.HttpResponse(
                json.dumps(problem.to_dict()),
                status_code=500,
                mimetype="application/problem+json")

@bp.route(route="prompts/{prompt_id}/{prompt_version}",
          auth_level=func.AuthLevel.ANONYMOUS, methods=['POST'])
async def a_prompt_with_version(req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    """Get a specific version of a prompt"""
    with LoggerBuilder(__name__, context) as logger:
        logger.info('prompts request')

        prompt_id = req.route_params.get('prompt_id')
        if not is_valid_uuid(prompt_id):
            problem = Problem(400, "Bad Request",
                              "Invalid prompt ID", None, None)
            return func.HttpResponse(
                json.dumps(problem.to_dict()),
                status_code=400,
                mimetype="application/problem+json")

        prompt_version = req.route_params.get('prompt_version')
        resolveJinja = req.params.get('resolveJinja', 'true').lower()

        # Validazione del modello
        req_body = req.get_json()
        try:
            request = TypeAdapter(
                PromptRequest).validate_python(req_body)
        except ValidationError as e:
            problem = Problem(422, "Bad Request", e.errors(), None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                     status_code=422,
                                     mimetype="application/problem+json")

        logger.info("parameters retrieved")
        try:
            prompt = await a_get_prompt_by_id(
                prompt_id=prompt_id,
                logger=logger,
                prompt_version=prompt_version,
                context=request.context or {},
                resolve_jinja=(resolveJinja == 'true')
            )
            response = [prompt]  # Converti in lista per compatibilità HTTP response
            json_content = json.dumps(response, cls=CustomEncoder, ensure_ascii = False).encode('utf-8')
            logger.info('json content built')

            # Traccio la richiesta e la risposta
            logger.track_event(event_types.prompt_output_ready_event,
                               {
                                   "response":  json_content.decode('utf-8') if isinstance(json_content, bytes) else json_content,
                               })

            logger.info('event tracked')
            return func.HttpResponse(json_content,
                                     status_code=200,
                                     mimetype="application/json")

        except Jinja2RenderingError as e:
            instance = f"prompt request #{e.prompt_index + 1}"
            if e.prompt_label:
                instance += f" ({e.prompt_label})"
            problem = Problem(
                400, "Jinja2 rendering error", e.message, None, instance)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                     status_code=400,
                                     mimetype="application/problem+json")

        except CustomValidationError as e:
            problem = Problem(
                400, "Validation error", e.message, None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                     status_code=400,
                                     mimetype="application/problem+json")
        except Exception as e:
            # Log dettagliato per debugging
            import traceback
            error_trace = traceback.format_exc()
            if len(e.args) > 0:
                logger.exception(f"Exception: {type(e).__name__}: {e.args}")
                error_detail = str(e.args[0]) if e.args[0] else str(e)
            else:
                logger.exception(f"Exception: {type(e).__name__}: {str(e)}")
                error_detail = str(e)
            
            # Aggiungi tipo eccezione al dettaglio
            error_detail = f"{type(e).__name__}: {error_detail}"

            problem = Problem(500, "Internal server error",
                              error_detail, None, None)
            return func.HttpResponse(
                json.dumps(problem.to_dict()),
                status_code=500,
                mimetype="application/problem+json")



@bp.route(route="prompts", auth_level=func.AuthLevel.ANONYMOUS, methods=['POST'])
async def a_prompts(req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    """Get a list of prompts"""
    with LoggerBuilder(__name__, context) as logger:
        logger.info('prompts request')
        
        # Validazione del modello
        resolveJinja = req.params.get('resolveJinja', 'true').lower()
            
        req_body = req.get_json()
        logger.info(f'request: {str(req_body)}')
        
        try:
            request = TypeAdapter(
                list[AggregatePromptRequestItem]).validate_python(req_body)

        except ValidationError as e:
            if len(e.args) > 0:
                logger.exception(e.args)
                
            problem = Problem(422, "Bad Request", e.errors(), None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                     status_code=422,
                                     mimetype="application/problem+json")
        labels = [item.label for item in request if item.label is not None]
        if len(labels) != len(set(labels)):
            message: str = ("Duplicate labels are not allowed and they"
                            "must be specified on all the prompt requests or none.")
            problem = Problem(400, "Validation error",
                              message,
                              None, None)
            return func.HttpResponse(
                json.dumps(problem.to_dict()),
                status_code=400,
                mimetype="application/problem+json")

        # Retrieve prompts from sql
        try:
            response = await a_get_prompts_by_ids(
                prompt_requests=request,
                logger=logger,
                resolve_jinja=(resolveJinja == 'true')
            )
            json_content = json.dumps(response, cls=CustomEncoder, ensure_ascii = False).encode('utf-8')

            # Traccio la richiesta e la risposta
            logger.track_event(event_types.prompt_output_ready_event,
                               {
                                   "response":  json_content.decode('utf-8') if isinstance(json_content, bytes) else json_content,
                               })

            return func.HttpResponse(json_content,
                                     status_code=200,
                                     mimetype="application/json")
        except CustomValidationError as e:
            if len(e.args) > 0:
                logger.exception(e.args)
                
            problem = Problem(
                400, "Validation error", e.message, None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                     status_code=400,
                                     mimetype="application/problem+json")

        except Exception as e:
            # Log dettagliato per debugging
            import traceback
            error_trace = traceback.format_exc()
            if len(e.args) > 0:
                logger.exception(f"Exception: {type(e).__name__}: {e.args}")
                error_detail = str(e.args[0]) if e.args[0] else str(e)
            else:
                logger.exception(f"Exception: {type(e).__name__}: {str(e)}")
                error_detail = str(e)
            
            # Aggiungi tipo eccezione al dettaglio
            error_detail = f"{type(e).__name__}: {error_detail}"

            problem = Problem(500, "Internal server error",
                              error_detail, None, None)
            return func.HttpResponse(
                json.dumps(problem.to_dict()),
                status_code=500,
                mimetype="application/problem+json")



@bp.route(route="template/resolve", auth_level=func.AuthLevel.ANONYMOUS, methods=['POST'])
async def a_resolve_template(req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    with LoggerBuilder(__name__, context) as logger:
        logger.info('template resolve request')

        # Validazione del modello
        req_body = req.get_json()
        try:
            # aggiunto log
            logger.track_event(event_types.log_jinja,
                               {
                                   "response":  json.dumps(req_body)
                               })
            request = TypeAdapter(
                TemplateResolveRequest).validate_python(req_body)

        except ValidationError as e:
            problem = Problem(422, "Bad Request", e.errors(), None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                     status_code=422,
                                     mimetype="application/problem+json")
        try:
            response = await a_resolve_template_service(logger, request.template, request.context)
            json_content = json.dumps(response, cls=CustomEncoder, ensure_ascii = False).encode('utf-8')

            # Traccio la richiesta e la risposta
            logger.track_event(event_types.template_resolve_output_ready_event,
                               {
                                   "response":  json_content,
                               })

            return func.HttpResponse(json_content,
                                     status_code=200,
                                     mimetype="application/json")

        except Jinja2RenderingError as e:
            problem = Problem(
                400, "Jinja2 rendering error", e.message, None, None)
            return func.HttpResponse(json.dumps(problem.to_dict()),
                                     status_code=400,
                                     mimetype="application/problem+json")

        except Exception as e:
            # Log dettagliato per debugging
            import traceback
            error_trace = traceback.format_exc()
            if len(e.args) > 0:
                logger.exception(f"Exception: {type(e).__name__}: {e.args}")
                error_detail = str(e.args[0]) if e.args[0] else str(e)
            else:
                logger.exception(f"Exception: {type(e).__name__}: {str(e)}")
                error_detail = str(e)
            
            # Aggiungi tipo eccezione al dettaglio
            error_detail = f"{type(e).__name__}: {error_detail}"

            problem = Problem(500, "Internal server error",
                              error_detail, None, None)
            return func.HttpResponse(
                json.dumps(problem.to_dict()),
                status_code=500,
                mimetype="application/problem+json")

class CustomEncoder(json.JSONEncoder):
    """Custom JSON encoder to handle custom objects"""

    def default(self, o):
        if isinstance(o, AsyncMock):
            # Convert the AsyncMock object to its return value
            return o.return_value
        # Gestisci dict e None prima di controllare __dict__
        if isinstance(o, dict):
            return o
        if o is None:
            return None
        # Gestisci liste (potrebbero contenere oggetti custom)
        if isinstance(o, (list, tuple)):
            return list(o)
        if hasattr(o, '__dict__'):
            # Serializza __dict__ ricorsivamente
            result = {}
            for key, value in o.__dict__.items():
                try:
                    # Prova a serializzare il valore ricorsivamente
                    if isinstance(value, (dict, list, tuple, str, int, float, bool, type(None))):
                        result[key] = value
                    elif hasattr(value, '__dict__'):
                        result[key] = value.__dict__
                    else:
                        result[key] = str(value)
                except Exception:
                    result[key] = str(value)
            return result
        return super().default(o)

