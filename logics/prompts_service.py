import copy
import re
from typing import Any, Dict, Optional
import uuid
import os
import time
from aioodbc import create_pool
from jinja2 import DictLoader, Environment
from exceptions.custom_validation_error import CustomValidationError
from exceptions.jinja2_rendering_error import Jinja2RenderingError
from models.apis.prompt_request import AggregatePromptRequestItem, AggregatePromptRequestItemWithIndex, PromptRequest
from models.apis.prompt_response import PromptEditorResponseBody, PromptMessage
from models.apis.template_resolve_response import TemplateResolveResponse
from models.services.mssql_openai_prompt_message import MsSqlLlmMessage
from services.logging import Logger
from services.mssql import a_get_all_prompt_templates_name_and_content, a_get_current_version_by_prompt_id, a_get_llm_by_prompt_id, a_get_prompt_messages_by_prompt_version, a_get_prompt_parameters_by_prompt_version
from utils.settings import get_mssql_settings
from costants import event_type as event_types
from aiocache import SimpleMemoryCache
from jinjaninja.core import validate_line

cache = SimpleMemoryCache()
cache_time = float(os.getenv("PROMPT_CACHE_TIME", "1200"))


async def a_get_prompts_from_sql(logger: Logger, request: list[AggregatePromptRequestItem], resolveJinja: str):
    response: list[PromptEditorResponseBody] = []
    missed_items: list[AggregatePromptRequestItemWithIndex] = []
    for index, prompt_request in enumerate(request):
        key = get_cache_key(prompt_request.id, prompt_request.version)
        item = await cache.get(key)
        if item:
            logger.info('cache hit for ' + key)
        else:
            logger.info('cache miss for ' + key)
            missed_items.append(
                AggregatePromptRequestItemWithIndex(index, prompt_request))
    if len(missed_items) > 0:
        await extract_prompt_from_database(logger, missed_items, index)
    for prompt_request in request:
        key = get_cache_key(prompt_request.id, prompt_request.version)
        item = await cache.get(key)
        if resolveJinja == 'true':
            resolvedPrompt = await a_resolve_prompt_editor_response_body(logger, item, prompt_request.context)
            response.append(resolvedPrompt)
        else:
            response.append(item)
    return response


async def extract_prompt_from_database(logger, missed_items, index):
    settings = get_mssql_settings()
    s=time.time()
    async with create_pool(dsn=settings.connection_string, minsize=1) as pool:
        async with pool.acquire() as conn:
            await get_data_from_database(logger, missed_items, index, s, conn)


async def get_data_from_database(logger, missed_items, index, s, conn):
    e=time.time()
    logger.track_event(event_types.sql_connection_time,
                                {
                                    "time":  e-s,
                                })
    for prompt_request in missed_items:
        if not is_valid_uuid(prompt_request.request_item.id):
            err = CustomValidationError(index, prompt_request.request_item.label,
                                                    "'" + prompt_request.request_item.id + "' is not a valid prompt ID.")
            raise err
        try:
            promptBody = await a_get_prompt(conn, logger, index, prompt_request.request_item.label, prompt_request.request_item.id, prompt_request.request_item.version)
            await cache.set(get_cache_key(prompt_request.request_item.id, prompt_request.request_item.version), promptBody, ttl=cache_time)
        except CustomValidationError as e:
            raise e


def get_cache_key(prompt_id, prompt_version):
    return prompt_id + "-" + (prompt_version if prompt_version else "latest")


async def a_get_prompt(conn, logger: Logger, prompt_index: int, prompt_label: str, prompt_id: str, prompt_version: str):
    logger.info("prompt_id: " + (prompt_id if prompt_id else "NONE") +
                " - version: " + (prompt_version if prompt_version else "NONE"))
    logger.info("label: " + (prompt_label if prompt_label else "NONE"))
    logger.track_event(event_types.prompt_input_received_event,
                       {
                           "promptId":  prompt_id,
                           "promptVersion":  prompt_version if prompt_version is not None else "latest",
                           "label":  prompt_label,
                       })

    # Recupero LLM del prompt, questo è il primo punto dove verifico se il prompt e la version esiste

    llm: Optional[str] = await a_get_llm_by_prompt_id(conn, prompt_id, prompt_version)
    if not llm:
        prompt_error = " with version '" + prompt_version + "'" if prompt_version else ""
        raise CustomValidationError(prompt_index, prompt_label,
                                    f"Prompt '{prompt_id}'{prompt_error} not found")

    if not prompt_version:
        prompt_version = await a_retrieve_current_prompt_version(conn, prompt_id, logger)
        if not prompt_version:
            prompt_error = (" with version '" +
                            str(prompt_version) + "'") if prompt_version else ""
            raise CustomValidationError(prompt_index, prompt_label,
                                        f"Current version for prompt '{prompt_id}'{prompt_error} not found")

    messages: list[MsSqlLlmMessage] = await a_get_prompt_messages_by_prompt_version(conn, prompt_id, prompt_version)
    prompt_messages: list[PromptMessage] = [
        PromptMessage(m.role, m.content) for m in messages]
    parameters: Dict[str, Any] = await a_get_prompt_parameters_by_prompt_version(conn, prompt_id, prompt_version)
    validation_messages: list[str] = []
    placeholders: list[str] = get_placeholders(prompt_messages)
    result = PromptEditorResponseBody(
        prompt_id,
        prompt_label,
        prompt_version,
        llm,
        prompt_messages,
        placeholders,
        parameters,
        validation_messages
    )
    return result


async def a_resolve_prompt_editor_response_body(logger: Logger, retrievedPrompt: PromptEditorResponseBody, context: Dict[str, Any]):
    resolvedPrompt = copy.deepcopy(retrievedPrompt)
    label = resolvedPrompt.label 
    prompt_messages = resolvedPrompt.prompt
    validation_messages = []
    for index, message in enumerate(prompt_messages):
        message.content = await a_resolve_message(
            logger, 0, label, context, validation_messages, index, message.content)
    resolvedPrompt.parameters = get_placeholders(prompt_messages)
    return resolvedPrompt


async def a_resolve_template_service(logger: Logger, message_content: str, context: Dict[str, Any]):
    """Resolve a template with jinja2 templates"""
    validation_messages = []
    resolved_message = await a_resolve_message(
        logger, 0, None, context, validation_messages, 0, message_content)
    parameters = get_placeholders_from_message(resolved_message)
    return TemplateResolveResponse(resolved_message, parameters, validation_messages)


async def a_resolve_message(logger: Logger, prompt_index: int, prompt_label: str, context: Dict[str, Any], validation_messages: list[str], index: int, message_content: str):
    """Resolve a message with jinja2 templates"""
    templates = await a_find_templates(message_content)
    data_for_jinja: Dict[str, str] = {}
    for template in templates:
        data_for_jinja["templates." +
                       template] = await a_get_template_from_name(template)
    child_name = f'message #{index + 1}'
    data_for_jinja[child_name] = message_content
    for key, value in data_for_jinja.items():
        validation_messages += get_validation_messages(key, value)
    try:
        env, resolved_prompt = render_with_layout(
            data_for_jinja, child_name, context)
    except Exception as e:
        logger.warning(
            f'error while rendering prompt {prompt_index} with jinja2: {e.args[0]}')
        raise Jinja2RenderingError(prompt_index, prompt_label, e.args[0])
    return resolved_prompt


async def a_get_all_prompt_templates_from_sql():
    settings = get_mssql_settings()
    async with create_pool(dsn=settings.connection_string, minsize=1) as pool:
        async with pool.acquire() as conn:
            result = await a_get_all_prompt_templates_name_and_content(conn)
    return result


def get_validation_messages(key, value: str) -> list[str]:
    template_errors = []
    for i, line in enumerate(value.split("\n")):
        template_errors += validate_line(key, line, i + 1)
    return template_errors


async def a_get_template_from_name(template_name: str):
    all_templates = await a_get_all_prompt_templates_from_sql()
    if template_name not in all_templates:
        raise ValueError(f"Template {template_name} not found")
    return all_templates[template_name]


async def a_find_templates(prompt_or_template: str) -> list[str]:
    templates = re.findall(
        "(?<=extends\s\"templates.)([^\"]+)", prompt_or_template)
    templates_to_resolve = []
    for template_name in templates:
        sub_templates = await a_find_templates(await a_get_template_from_name(template_name))
        templates_to_resolve.extend(sub_templates)
    templates_to_resolve.extend(templates)
    return templates_to_resolve


def render_with_layout(templates: Dict, child_name: str, context: Dict[str, Any]):
    if not context:
        context = {}
    loader = DictLoader(templates)
    env = Environment(loader=loader, autoescape=True)
    return env, env.get_template(child_name).render(context)


async def a_retrieve_current_prompt_version(conn, prompt_id, logger):
    logger.track_event(event_types.prompt_current_version_retrieval_event,
                       {
                           "promptId":  prompt_id,
                       })
    return await a_get_current_version_by_prompt_id(conn, prompt_id)


def get_placeholders(messages: list[PromptMessage]) -> list[str]:
    placeholders = []
    for message in messages:
        placeholders += get_placeholders_from_message(message.content)
    return list(set(placeholders))


def get_placeholders_from_message(message: str):
    return re.findall(r'\{(.*?)\}', message)


def is_valid_uuid(uuid_to_test, version=4):
    try:
        # check for validity of Uuid
        uuid.UUID(uuid_to_test, version=version)
        return True
    except ValueError:
        return False
