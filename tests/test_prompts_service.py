import copy
import json
import time
from unittest import mock
from unittest.mock import AsyncMock, MagicMock, patch
from exceptions.custom_validation_error import CustomValidationError
from exceptions.jinja2_rendering_error import Jinja2RenderingError
from logics.prompts_service import a_find_templates, a_get_prompt, a_get_prompts_from_sql, a_get_template_from_name, a_resolve_message, a_resolve_prompt_editor_response_body, a_resolve_template_service, get_cache_key, get_data_from_database, get_validation_messages, is_valid_uuid, cache_time
from models.apis.prompt_request import AggregatePromptRequestItem, PromptRequest
from models.apis.prompt_response import PromptEditorResponseBody, PromptMessage
from models.apis.template_resolve_response import TemplateResolveResponse
from models.configurations.mssql import MsSqlSettings
from models.services.mssql_openai_prompt_message import MsSqlLlmMessage
from services.logging import Logger
import pytest
from models.apis.prompt_request import AggregatePromptRequestItem, AggregatePromptRequestItemWithIndex, PromptRequest
from costants import event_type as event_types
from jinja2 import DictLoader, Environment
from logics.prompts_service import render_with_layout

@pytest.mark.asyncio
async def test_a_get_prompts_from_sql_cache_hit():
    logger = MagicMock(Logger)
    
    item = AggregatePromptRequestItem(id="123e4567-e89b-12d3-a456-426614174000", label="completion", version="1")
    request = [item]
    cache_key = get_cache_key(item.id, item.version)
    cached_response = PromptEditorResponseBody(
        version="1", id = "guid", llm_model="test_llm", prompt=[], parameters=[], model_parameters=[], label=None, validation_messages=[])
    resolveJinja = "false"
    with patch('logics.prompts_service.cache.get', new_callable=AsyncMock) as mock_cache_get:
        mock_cache_get.return_value = cached_response
        response = await a_get_prompts_from_sql(logger, request, resolveJinja)

    assert len(response) == 1
    assert response[0] == cached_response
    logger.info.assert_called_with('cache hit for ' + cache_key)


@pytest.mark.asyncio
async def test_a_get_prompts_from_sql_cache_miss():
    logger = MagicMock(Logger)
    
    item = AggregatePromptRequestItem(id="123e4567-e89b-12d3-a456-426614174000", label="completion", version="1")
    request = [item]
    cache_key = get_cache_key(item.id, item.version)
    cached_response = PromptEditorResponseBody(
        version="1", id = "guid", llm_model="test_llm", prompt=[], parameters=[], model_parameters=[], label=None, validation_messages=[])
    resolveJinja = "false"
    with patch('logics.prompts_service.cache.get', new_callable=AsyncMock) as mock_cache_get:
        mock_cache_get.return_value = None
        response = await a_get_prompts_from_sql(logger, request, resolveJinja)

    assert len(response) == 1
    assert response[0] == cached_response
    logger.info.assert_called_with('cache hit for ' + cache_key)


@pytest.mark.asyncio
async def test_a_get_prompt():
    logger = MagicMock(Logger)
    conn = MagicMock()
    prompt_id = "123e4567-e89b-12d3-a456-426614174000"
    prompt_version = "1"
    prompt_label = "completion"
    llm = "test_llm"
    messages = [MsSqlLlmMessage(role="user", content="Hello {name}")]
    parameters = {"param1": "value1"}

    with patch('logics.prompts_service.a_get_llm_by_prompt_id', return_value=llm), \
            patch('logics.prompts_service.a_get_prompt_messages_by_prompt_version', return_value=messages), \
            patch('logics.prompts_service.a_get_prompt_parameters_by_prompt_version', return_value=parameters):

        response = await a_get_prompt(conn, logger, 1,  prompt_label, prompt_id, prompt_version)

    assert response.llm_model == llm
    assert response.version == prompt_version
    assert len(response.prompt) == 1
    assert response.prompt[0].role == "user"
    assert response.prompt[0].content == "Hello {name}"
    assert response.parameters == ["name"]
    assert response.label == prompt_label


def test_is_valid_uuid():
    valid_uuid = "123e4567-e89b-12d3-a456-426614174000"
    invalid_uuid = "invalid-uuid"

    assert is_valid_uuid(valid_uuid) == True
    assert is_valid_uuid(invalid_uuid) == False


@pytest.mark.asyncio
async def test_a_resolve_template_service(mocker):
    #Arrange
    logger_mock = mocker.Mock()
    message_content_mock = mocker.Mock()
    context_mock = mocker.Mock()
    message = "template"
    with patch('logics.prompts_service.a_resolve_message', new_callable=AsyncMock) as mock_resolve_message:
        mock_resolve_message.return_value = message

        #Act
        result = await a_resolve_template_service(logger_mock, message_content_mock, context_mock)

    #Assert
    assert result.resolved_template == message


@pytest.mark.asyncio
async def test_a_get_template_from_name(mocker):
    #Arrange
    result_mock = {
    "ENRICHMENT_BASE": "enrichment_template",
    "ENRICHMENT_ANCESTOR": "enrichment_ancestor"}
    template_name = "ENRICHMENT_BASE"
    
    with patch('logics.prompts_service.a_get_all_prompt_templates_from_sql', new_callable=AsyncMock) as mock_get_templates:
        mock_get_templates.return_value = result_mock

        #Act
        result = await a_get_template_from_name(template_name)
    
        assert result == "enrichment_template"



@pytest.mark.asyncio
async def test_a_get_prompts_from_sql_resolve_jinja():
    logger = MagicMock(Logger)
    
    item = AggregatePromptRequestItem(id="123e4567-e89b-12d3-a456-426614174000", label="completion", version="1")
    request = [item]
    cache_key = get_cache_key(item.id, item.version)

    cached_response = PromptEditorResponseBody(
        version="1", id = "guid", llm_model="test_llm", prompt=[], parameters=[], model_parameters=[], label=None, validation_messages=[])
    resolved_response = PromptEditorResponseBody(
        version="1", id = "guid", llm_model="test_llm", prompt=[], parameters=[], model_parameters=[], label=None, validation_messages=[])
    resolveJinja = "true"
    with patch('logics.prompts_service.cache.get', new_callable=AsyncMock) as mock_cache_get, \
            patch('logics.prompts_service.a_resolve_prompt_editor_response_body', new_callable=AsyncMock) as mock_resolve_prompt:
        
        mock_cache_get.return_value = cached_response
        mock_resolve_prompt.return_value = resolved_response
        
        response = await a_get_prompts_from_sql(logger, request, resolveJinja)

    assert len(response) == 1
    assert response[0] == resolved_response
    logger.info.assert_called_with('cache hit for ' + cache_key)
@pytest.mark.asyncio
async def test_a_get_prompts_from_sql_cache_hit():
    logger = MagicMock(Logger)
    
    item = AggregatePromptRequestItem(id="123e4567-e89b-12d3-a456-426614174000", label="completion", version="1")
    request = [item]
    cache_key = get_cache_key(item.id, item.version)
    cached_response = PromptEditorResponseBody(
        version="1", id = "guid", llm_model="test_llm", prompt=[], parameters=[], model_parameters=[], label=None, validation_messages=[])
    resolveJinja = "false"
    with patch('logics.prompts_service.cache.get', new_callable=AsyncMock) as mock_cache_get:
        mock_cache_get.return_value = cached_response
        response = await a_get_prompts_from_sql(logger, request, resolveJinja)

    assert len(response) == 1
    assert response[0] == cached_response
    logger.info.assert_called_with('cache hit for ' + cache_key)


@pytest.mark.asyncio
async def test_a_get_prompts_from_sql_cache_miss():
    logger = MagicMock(Logger)
    
    item = AggregatePromptRequestItem(id="123e4567-e89b-12d3-a456-426614174000", label="completion", version="1")
    request = [item]
    cache_key = get_cache_key(item.id, item.version)
    cached_response = PromptEditorResponseBody(
        version="1", id = "guid", llm_model="test_llm", prompt=[], parameters=[], model_parameters=[], label=None, validation_messages=[])
    resolveJinja = "false"
    with patch('logics.prompts_service.cache.get', new_callable=AsyncMock) as mock_cache_get, \
            patch('logics.prompts_service.extract_prompt_from_database', new_callable=AsyncMock) as mock_extract_prompt:
        mock_cache_get.return_value = None
        mock_extract_prompt.return_value = None
        response = await a_get_prompts_from_sql(logger, request, resolveJinja)

    assert len(response) == 1
    logger.info.assert_called_with('cache miss for ' + cache_key)


@pytest.mark.asyncio
async def test_a_get_prompts_from_sql_resolve_jinja():
    logger = MagicMock(Logger)
    
    item = AggregatePromptRequestItem(id="123e4567-e89b-12d3-a456-426614174000", label="completion", version="1")
    request = [item]
    cache_key = get_cache_key(item.id, item.version)

    cached_response = PromptEditorResponseBody(
        version="1", id = "guid", llm_model="test_llm", prompt=[], parameters=[], model_parameters=[], label=None, validation_messages=[])
    resolved_response = PromptEditorResponseBody(
        version="1", id = "guid", llm_model="test_llm", prompt=[], parameters=[], model_parameters=[], label=None, validation_messages=[])
    resolveJinja = "true"
    with patch('logics.prompts_service.cache.get', new_callable=AsyncMock) as mock_cache_get, \
            patch('logics.prompts_service.a_resolve_prompt_editor_response_body', new_callable=AsyncMock) as mock_resolve_prompt:
        
        mock_cache_get.return_value = cached_response
        mock_resolve_prompt.return_value = resolved_response
        
        response = await a_get_prompts_from_sql(logger, request, resolveJinja)

    assert len(response) == 1
    assert response[0] == resolved_response
    logger.info.assert_called_with('cache hit for ' + cache_key)


@pytest.mark.asyncio
async def test_a_get_prompts_from_sql_missed_items():
    logger = MagicMock(Logger)
    
    item1 = AggregatePromptRequestItem(id="123e4567-e89b-12d3-a456-426614174000", label="completion", version="1")
    item2 = AggregatePromptRequestItem(id="123e4567-e89b-12d3-a456-426614174001", label="completion", version="1")
    request = [item1, item2]
    cache_key1 = get_cache_key(item1.id, item1.version)
    cache_key2 = get_cache_key(item2.id, item2.version)
    cached_response = PromptEditorResponseBody(
        version="1", id = "guid", llm_model="test_llm", prompt=[], parameters=[], model_parameters=[], label=None, validation_messages=[])
    resolveJinja = "false"
    with patch('logics.prompts_service.cache.get', new_callable=AsyncMock) as mock_cache_get, \
            patch('logics.prompts_service.extract_prompt_from_database', new_callable=AsyncMock) as mock_extract_prompt:
        mock_cache_get.return_value = None
        mock_extract_prompt.return_value = None
        response = await a_get_prompts_from_sql(logger, request, resolveJinja)

    assert len(response) == 2
    logger.info.assert_any_call('cache miss for ' + cache_key2)

    
@pytest.mark.asyncio
async def test_get_data_from_database_valid_uuid():
    logger = MagicMock(Logger)
    conn = MagicMock()
    index = 0
    s = time.time()
    missed_items = [AggregatePromptRequestItemWithIndex(index, AggregatePromptRequestItem(id="123e4567-e89b-12d3-a456-426614174000", label="completion", version="1"))]
    promptBody = PromptEditorResponseBody(
        version="1", id="guid", llm_model="test_llm", prompt=[], parameters=[], model_parameters=[], label=None, validation_messages=[])

    with patch('logics.prompts_service.a_get_prompt', new_callable=AsyncMock) as mock_get_prompt, \
            patch('logics.prompts_service.cache.set', new_callable=AsyncMock) as mock_cache_set:
        mock_get_prompt.return_value = promptBody
        await get_data_from_database(logger, missed_items, index, s, conn)

    mock_get_prompt.assert_called_once_with(conn, logger, index, "completion", "123e4567-e89b-12d3-a456-426614174000", "1")
    mock_cache_set.assert_called_once_with(get_cache_key("123e4567-e89b-12d3-a456-426614174000", "1"), promptBody, ttl=cache_time)
    logger.track_event.assert_called_with(event_types.sql_connection_time, {"time": mock.ANY})


@pytest.mark.asyncio
async def test_get_data_from_database_invalid_uuid():
    logger = MagicMock(Logger)
    conn = MagicMock()
    index = 0
    s = time.time()
    missed_items = [AggregatePromptRequestItemWithIndex(index, AggregatePromptRequestItem(id="invalid-uuid", label="completion", version="1"))]

    with pytest.raises(CustomValidationError) as exc_info:
        await get_data_from_database(logger, missed_items, index, s, conn)

    logger.track_event.assert_called_with(event_types.sql_connection_time, {"time": mock.ANY})


@pytest.mark.asyncio
async def test_get_data_from_database_custom_validation_error():
    logger = MagicMock(Logger)
    conn = MagicMock()
    index = 0
    s = time.time()
    missed_items = [AggregatePromptRequestItemWithIndex(index, AggregatePromptRequestItem(id="123e4567-e89b-12d3-a456-426614174000", label="completion", version="1"))]

    with patch('logics.prompts_service.a_get_prompt', new_callable=AsyncMock) as mock_get_prompt:
        mock_get_prompt.side_effect = CustomValidationError(index, "completion", "Prompt not found")
        with pytest.raises(CustomValidationError) as exc_info:
            await get_data_from_database(logger, missed_items, index, s, conn)

    logger.track_event.assert_called_with(event_types.sql_connection_time, {"time": mock.ANY})

    
@pytest.mark.asyncio
async def test_a_resolve_prompt_editor_response_body():
    logger = MagicMock(Logger)
    context = {"name": "John"}
    retrievedPrompt = PromptEditorResponseBody(
        version="1", id="guid", llm_model="test_llm", prompt=[PromptMessage(role="user", content="Hello {name}")], 
        parameters=[], model_parameters=[], label="completion", validation_messages=[]
    )
    resolved_content = "Hello John"
    resolvedPrompt = copy.deepcopy(retrievedPrompt)
    resolvedPrompt.prompt[0].content = resolved_content
    resolvedPrompt.parameters = ["name"]

    with patch('logics.prompts_service.a_resolve_message', new_callable=AsyncMock) as mock_resolve_message, \
            patch('logics.prompts_service.get_placeholders', return_value=["name"]):
        mock_resolve_message.return_value = resolved_content

        response = await a_resolve_prompt_editor_response_body(logger, retrievedPrompt, context)

    assert response.prompt[0].content == resolved_content
    assert response.parameters == ["name"]


@pytest.mark.asyncio
async def test_a_resolve_prompt_editor_response_body_with_validation_messages():
    logger = MagicMock(Logger)
    context = {"name": "John"}
    retrievedPrompt = PromptEditorResponseBody(
        version="1", id="guid", llm_model="test_llm", prompt=[PromptMessage(role="user", content="Hello {name}")], 
        parameters=[], model_parameters=[], label="completion", validation_messages=[]
    )
    resolved_content = "Hello John"
    validation_messages = ["Validation error"]
    resolvedPrompt = copy.deepcopy(retrievedPrompt)
    resolvedPrompt.prompt[0].content = resolved_content
    resolvedPrompt.parameters = ["name"]
    resolvedPrompt.validation_messages = validation_messages

    with patch('logics.prompts_service.a_resolve_message', new_callable=AsyncMock) as mock_resolve_message, \
            patch('logics.prompts_service.get_placeholders', return_value=["name"]):
        mock_resolve_message.return_value = resolved_content

        response = await a_resolve_prompt_editor_response_body(logger, retrievedPrompt, context)

    assert response.prompt[0].content == resolved_content
    assert response.parameters == ["name"]
@pytest.mark.asyncio
async def test_a_resolve_message_success():
    logger = MagicMock(Logger)
    prompt_index = 0
    prompt_label = "completion"
    context = {"name": "John"}
    validation_messages = []
    index = 0
    message_content = "Hello {name}"

    templates = ["base_template"]
    data_for_jinja = {
        "templates.base_template": "Base template content",
        "message #1": message_content
    }
    resolved_prompt = "Hello John"

    with patch('logics.prompts_service.a_find_templates', new_callable=AsyncMock) as mock_find_templates, \
            patch('logics.prompts_service.a_get_template_from_name', new_callable=AsyncMock) as mock_get_template_from_name, \
            patch('logics.prompts_service.get_validation_messages', return_value=[]), \
            patch('logics.prompts_service.render_with_layout', return_value=(None, resolved_prompt)):

        mock_find_templates.return_value = templates
        mock_get_template_from_name.return_value = "Base template content"

        response = await a_resolve_message(logger, prompt_index, prompt_label, context, validation_messages, index, message_content)

    assert response == resolved_prompt
    mock_find_templates.assert_called_once_with(message_content)
    mock_get_template_from_name.assert_called_once_with("base_template")
    logger.warning.assert_not_called()


@pytest.mark.asyncio
async def test_a_resolve_message_with_validation_errors():
    logger = MagicMock(Logger)
    prompt_index = 0
    prompt_label = "completion"
    context = {"name": "John"}
    validation_messages = []
    index = 0
    message_content = "Hello {name}"

    templates = ["base_template"]
    data_for_jinja = {
        "templates.base_template": "Base template content",
        "message #1": message_content
    }
    resolved_prompt = "Hello John"
    validation_error = ["Validation error"]

    with patch('logics.prompts_service.a_find_templates', new_callable=AsyncMock) as mock_find_templates, \
            patch('logics.prompts_service.a_get_template_from_name', new_callable=AsyncMock) as mock_get_template_from_name, \
            patch('logics.prompts_service.get_validation_messages', return_value=validation_error), \
            patch('logics.prompts_service.render_with_layout', return_value=(None, resolved_prompt)):

        mock_find_templates.return_value = templates
        mock_get_template_from_name.return_value = "Base template content"

        response = await a_resolve_message(logger, prompt_index, prompt_label, context, validation_messages, index, message_content)

    assert response == resolved_prompt
    mock_find_templates.assert_called_once_with(message_content)
    mock_get_template_from_name.assert_called_once_with("base_template")
    logger.warning.assert_not_called()


@pytest.mark.asyncio
async def test_a_resolve_message_rendering_error():
    logger = MagicMock(Logger)
    prompt_index = 0
    prompt_label = "completion"
    context = {"name": "John"}
    validation_messages = []
    index = 0
    message_content = "Hello {name}"

    templates = ["base_template"]
    data_for_jinja = {
        "templates.base_template": "Base template content",
        "message #1": message_content
    }

    with patch('logics.prompts_service.a_find_templates', new_callable=AsyncMock) as mock_find_templates, \
            patch('logics.prompts_service.a_get_template_from_name', new_callable=AsyncMock) as mock_get_template_from_name, \
            patch('logics.prompts_service.get_validation_messages', return_value=[]), \
            patch('logics.prompts_service.render_with_layout', side_effect=Exception("Rendering error")):

        mock_find_templates.return_value = templates
        mock_get_template_from_name.return_value = "Base template content"

        with pytest.raises(Jinja2RenderingError) as exc_info:
            await a_resolve_message(logger, prompt_index, prompt_label, context, validation_messages, index, message_content)

    assert str(exc_info.value) == "Rendering error"
    mock_find_templates.assert_called_once_with(message_content)
    mock_get_template_from_name.assert_called_once_with("base_template")
    logger.warning.assert_called_once_with(f'error while rendering prompt {prompt_index} with jinja2: Rendering error')


def test_get_validation_messages_no_errors():
    key = "template"
    value = "This is a valid line\nAnother valid line"
    
    with patch('logics.prompts_service.validate_line', return_value=[]) as mock_validate_line:
        result = get_validation_messages(key, value)
    
    assert result == []
    mock_validate_line.assert_any_call(key, "This is a valid line", 1)
    mock_validate_line.assert_any_call(key, "Another valid line", 2)


def test_get_validation_messages_with_errors():
    key = "template"
    value = "This is an invalid line\nAnother invalid line"
    errors = ["Error in line 1", "Error in line 2"]
    
    with patch('logics.prompts_service.validate_line', side_effect=[["Error in line 1"], ["Error in line 2"]]) as mock_validate_line:
        result = get_validation_messages(key, value)
    
    assert result == errors
    mock_validate_line.assert_any_call(key, "This is an invalid line", 1)
    mock_validate_line.assert_any_call(key, "Another invalid line", 2)


def test_get_validation_messages_mixed():
    key = "template"
    value = "This is a valid line\nThis is an invalid line"
    errors = ["Error in line 2"]
    
    with patch('logics.prompts_service.validate_line', side_effect=[[], ["Error in line 2"]]) as mock_validate_line:
        result = get_validation_messages(key, value)
    
    assert result == errors
    mock_validate_line.assert_any_call(key, "This is a valid line", 1)
    mock_validate_line.assert_any_call(key, "This is an invalid line", 2)

    
@pytest.mark.asyncio
async def test_a_find_templates_no_templates():
    prompt_or_template = "This is a prompt without templates"
    
    result = await a_find_templates(prompt_or_template)
    
    assert result == []


@pytest.mark.asyncio
async def test_a_find_templates_single_template():
    prompt_or_template = 'extends "templates.base_template"'
    template_name = "base_template"
    template_content = "Base template content"
    
    with patch('logics.prompts_service.a_get_template_from_name', new_callable=AsyncMock) as mock_get_template:
        mock_get_template.return_value = template_content
        
        result = await a_find_templates(prompt_or_template)
    
    assert result == [template_name]
    mock_get_template.assert_called_once_with(template_name)


@pytest.mark.asyncio
async def test_a_find_templates_nested_templates():
    prompt_or_template = 'extends "templates.base_template"'
    base_template_name = "base_template"
    base_template_content = 'extends "templates.sub_template"'
    sub_template_name = "sub_template"
    sub_template_content = "Sub template content"
    
    with patch('logics.prompts_service.a_get_template_from_name', new_callable=AsyncMock) as mock_get_template:
        mock_get_template.side_effect = [base_template_content, sub_template_content]
        
        result = await a_find_templates(prompt_or_template)
    
    assert result == [sub_template_name, base_template_name]
    mock_get_template.assert_any_call(base_template_name)
    mock_get_template.assert_any_call(sub_template_name)


@pytest.mark.asyncio
async def test_a_find_templates_multiple_templates():
    prompt_or_template = 'extends "templates.template1" extends "templates.template2"'
    template1_name = "template1"
    template1_content = "Template 1 content"
    template2_name = "template2"
    template2_content = "Template 2 content"
    
    with patch('logics.prompts_service.a_get_template_from_name', new_callable=AsyncMock) as mock_get_template:
        mock_get_template.side_effect = [template1_content, template2_content]
        
        result = await a_find_templates(prompt_or_template)
    
    assert result == [template1_name, template2_name]
    mock_get_template.assert_any_call(template1_name)
    mock_get_template.assert_any_call(template2_name)
def test_render_with_layout_no_context():
    templates = {
        "child": "Hello, {{ name }}!"
    }
    child_name = "child"
    context = None

    env, result = render_with_layout(templates, child_name, context)

    assert result == "Hello, !"

def test_render_with_layout_with_context():
    templates = {
        "child": "Hello, {{ name }}!"
    }
    child_name = "child"
    context = {"name": "John"}

    env, result = render_with_layout(templates, child_name, context)

    assert result == "Hello, John!"

def test_render_with_layout_multiple_templates():
    templates = {
        "base": "Base template",
        "child": "{% extends 'base' %} Child template"
    }
    child_name = "child"
    context = {}

    env, result = render_with_layout(templates, child_name, context)


def test_render_with_layout_missing_template():
    templates = {
        "child": "Hello, {{ name }}!"
    }
    child_name = "missing_template"
    context = {"name": "John"}

    with pytest.raises(Exception):
        env, result = render_with_layout(templates, child_name, context)












