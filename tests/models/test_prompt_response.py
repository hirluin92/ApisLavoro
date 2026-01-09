import pytest
import json

from models.apis.prompt_response import OpenAIModelParameters, PromptEditorResponseBody, PromptMessage

def test_prompt_message_initialization():
    role = "user"
    content = "Hello, world!"
    prompt_message = PromptMessage(role, content)
    assert prompt_message.role == role
    assert prompt_message.content == content

def test_openai_model_parameters_initialization():
    top_p = 0.9
    temperature = 0.7
    max_length = 150
    stop_sequence = "END"
    params = OpenAIModelParameters(top_p, temperature, max_length, stop_sequence)
    assert params.top_p == top_p
    assert params.temperature == temperature
    assert params.max_length == max_length
    assert params.stop_sequence == stop_sequence

def test_prompt_editor_response_body_initialization():
    id= "guid"
    version = "1.0"
    llm_model = "OPENAI"
    validation_message = []
    prompt = [PromptMessage("user", "Hello"), PromptMessage("assistant", "Hi")]
    parameters = ["param1", "param2"]
    model_parameters = OpenAIModelParameters(0.9, 0.7, 150, "END")
    label = "completion"

    response_body = PromptEditorResponseBody(id, label, version, llm_model, prompt, parameters, model_parameters, validation_message)
    
    assert response_body.version == version
    assert response_body.llm_model == llm_model
    assert response_body.prompt == prompt
    assert response_body.parameters == parameters
    assert response_body.model_parameters == model_parameters

def test_toJSON_method():
    id = "guid"
    version = "1.0"
    llm_model = "OPENAI"
    prompt = [PromptMessage("user", "Hello"), PromptMessage("assistant", "Hi")]
    parameters = ["param1", "param2"]
    model_parameters = OpenAIModelParameters(0.9, 0.7, 150, "END")
    label = "completion"
    validation_message = []

    response_body = PromptEditorResponseBody(id, label, version, llm_model, prompt, parameters, model_parameters, validation_message)
    json_content = response_body.toJSON()
    parsed_json = json.loads(json_content)

    assert parsed_json['version'] == version
    assert parsed_json['llm_model'] == llm_model
    assert parsed_json['parameters'] == parameters
    assert parsed_json['model_parameters']['top_p'] == model_parameters.top_p

def test_from_dict_method():
    data = {
        "id": "guid",
        "version": "1.0",
        "llm_model": "OPENAI",
        "prompt": [{"role": "user", "content": "Hello"}, {"role": "assistant", "content": "Hi"}],
        "parameters": ["param1", "param2"],
        "model_parameters": {
            "top_p": 0.9,
            "temperature": 0.7,
            "max_length": 150,
            "stop_sequence": "END"
        },
        "label":"label",
        "validation_messages": []
    }

    response_body = PromptEditorResponseBody.from_dict(data)
    assert response_body.version == data['version']
    assert response_body.llm_model == data['llm_model']
    assert len(response_body.prompt) == 2
    assert response_body.parameters == data['parameters']
    assert response_body.model_parameters.top_p == data['model_parameters']['top_p']
    assert response_body.model_parameters.temperature == data['model_parameters']['temperature']
    assert response_body.label == data['label']
