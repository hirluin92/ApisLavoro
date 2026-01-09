import pytest
from services.mssql import a_get_current_version_by_prompt_id, a_get_llm_by_prompt_id, a_get_prompt_messages_by_prompt_version, a_get_prompt_parameters_by_prompt_version, get_parameter_value
from unittest.mock import AsyncMock, MagicMock
from services.mssql import a_get_all_prompt_templates_name_and_content


def test_get_parameter_value_float():
    assert get_parameter_value(1, "3.14") == 3.14


def test_get_parameter_value_string():
    assert get_parameter_value(2, "test") == "test"


def test_get_parameter_value_int():
    assert get_parameter_value(3, "42") == 42


def test_get_parameter_value_list():
    assert get_parameter_value(4, "a,b,c") == ["a", "b", "c"]


def test_get_parameter_value_invalid_type():
    with pytest.raises(ValueError):
        get_parameter_value(5, "invalid")


class GetAllPromptTemplatesSqlResult:
    def __init__(self, name, content):
        self.name = name
        self.content = content


@pytest.mark.asyncio
async def test_a_get_all_prompt_templates_name_and_content():
    # Mock the connection and cursor
    mock_conn = MagicMock()
    mock_cursor = AsyncMock()
    mock_conn.cursor.return_value.__aenter__.return_value = mock_cursor

    # Define the mock return value for fetchall
    mock_cursor.fetchall.return_value = [
        GetAllPromptTemplatesSqlResult(name="Template1", content="Content1"),
        GetAllPromptTemplatesSqlResult(name="Template2", content="Content2")
    ]

    # Call the function
    result = await a_get_all_prompt_templates_name_and_content(mock_conn)

    # Assert the result
    assert result["Template1"] == "Content1"
    assert result["Template2"] == "Content2"

    # Ensure the SQL query was executed
    mock_cursor.execute.assert_called_once_with(
        "SELECT name, content FROM PromptTemplates")


class GetPromptParametersByPromptVersionSqlResult:
    def __init__(self, type_id, value, code):
        self.TypeId = type_id
        self.LlmParameterValue = value
        self.Code = code


@pytest.mark.asyncio
async def test_a_get_prompt_parameters_by_prompt_version():
    # Mock the connection and cursor
    mock_conn = MagicMock()
    mock_cursor = AsyncMock()
    mock_conn.cursor.return_value.__aenter__.return_value = mock_cursor

    # Define the mock return value for fetchall
    mock_cursor.fetchall.return_value = [
        GetPromptParametersByPromptVersionSqlResult(2, "test", 1),
        GetPromptParametersByPromptVersionSqlResult(3, "10", 2)
    ]

    # Call the function
    result = await a_get_prompt_parameters_by_prompt_version(mock_conn, "id", "1.0")

    # Assert the result
    assert result[1] == "test"
    assert result[2] == 10

    # Ensure the SQL query was executed
    mock_cursor.execute.assert_called_once()


class GetPromptMessagesByPromptVersionSqlResult:
    def __init__(self, code, value):
        self.Code = code
        self.LlmSectionValue = value


@pytest.mark.asyncio
async def test_a_get_prompt_messages_by_prompt_version():
    # Mock the connection and cursor
    mock_conn = MagicMock()
    mock_cursor = AsyncMock()
    mock_conn.cursor.return_value.__aenter__.return_value = mock_cursor

    # Define the mock return value for fetchall
    mock_cursor.fetchall.return_value = [
        GetPromptMessagesByPromptVersionSqlResult(1, "test"),
        GetPromptMessagesByPromptVersionSqlResult(2, "test2")
    ]

    # Call the function
    result = await a_get_prompt_messages_by_prompt_version(mock_conn, "id", "1.0")

    # Assert the result
    assert result[0].role == 1
    assert result[0].content == "test"
    assert result[1].role == 2
    assert result[1].content == "test2"

    # Ensure the SQL query was executed
    mock_cursor.execute.assert_called_once()


@pytest.mark.asyncio
async def test_a_get_current_version_by_prompt_id():
    # Mock the connection and cursor
    mock_conn = MagicMock()
    mock_cursor = AsyncMock()
    mock_conn.cursor.return_value.__aenter__.return_value = mock_cursor

    # Define the mock return value for fetchall
    mock_cursor.fetchall.return_value = [
        ["1.0"]
    ]

    # Call the function
    result = await a_get_current_version_by_prompt_id(mock_conn, "id")

    # Assert the result
    assert result == "1.0"

    # Ensure the SQL query was executed
    mock_cursor.execute.assert_called_once()


@pytest.mark.asyncio
async def test_a_get_current_version_by_prompt_id_None():
    # Mock the connection and cursor
    mock_conn = MagicMock()
    mock_cursor = AsyncMock()
    mock_conn.cursor.return_value.__aenter__.return_value = mock_cursor

    # Define the mock return value for fetchall
    mock_cursor.fetchall.return_value = [
    ]

    # Call the function
    result = await a_get_current_version_by_prompt_id(mock_conn, "id")

    # Assert the result
    assert result is None

    # Ensure the SQL query was executed
    mock_cursor.execute.assert_called_once()


@pytest.mark.asyncio
async def test_a_get_llm_by_prompt_id_with_version_none():
    # Mock the connection and cursor
    mock_conn = MagicMock()
    mock_cursor = AsyncMock()
    mock_conn.cursor.return_value.__aenter__.return_value = mock_cursor

    # Define the mock return value for fetchall
    mock_cursor.fetchall.return_value = [
        [1]
    ]

    # Call the function
    result = await a_get_llm_by_prompt_id(mock_conn, "id", None)

    # Assert the result
    assert result == 1

    # Ensure the SQL query was executed
    mock_cursor.execute.assert_called_once()


@pytest.mark.asyncio
async def test_a_get_llm_by_prompt_id_with_version():
    # Mock the connection and cursor
    mock_conn = MagicMock()
    mock_cursor = AsyncMock()
    mock_conn.cursor.return_value.__aenter__.return_value = mock_cursor

    # Define the mock return value for fetchall
    mock_cursor.fetchall.return_value = [
        [1]
    ]

    # Call the function
    result = await a_get_llm_by_prompt_id(mock_conn, "id", "1.0")

    # Assert the result
    assert result == 1

    # Ensure the SQL query was executed
    mock_cursor.execute.assert_called_once()


@pytest.mark.asyncio
async def test_a_get_llm_by_prompt_id_with_version_and_result_none():
    # Mock the connection and cursor
    mock_conn = MagicMock()
    mock_cursor = AsyncMock()
    mock_conn.cursor.return_value.__aenter__.return_value = mock_cursor

    # Define the mock return value for fetchall
    mock_cursor.fetchall.return_value = [
    ]

    # Call the function
    result = await a_get_llm_by_prompt_id(mock_conn, "id", "1.0")

    # Assert the result
    assert result is None

    # Ensure the SQL query was executed
    mock_cursor.execute.assert_called_once()