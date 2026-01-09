from typing import Any, Dict, Optional
import aioodbc
from models.services.mssql_openai_prompt_message import MsSqlLlmMessage


async def a_get_llm_by_prompt_id(conn: aioodbc.Connection, prompt_id: str, prompt_version) -> Optional[str]:
    # Prompt version is not required to retrieve the LLM code, it is used just to check that the prompt and the version exists

    if prompt_version:
        sql_query = f"""
        SELECT Llms.Code
        FROM Prompts JOIN 
        PromptVersions ON Prompts.Id = PromptVersions.PromptId JOIN
        Llms ON Prompts.LlmId = Llms.Id
        WHERE Prompts.Id = '{prompt_id}'
        AND PromptVersions.Version = '{prompt_version}'
        """
    else:
        sql_query = f"""
        SELECT Llms.Code
        FROM Prompts JOIN 
        PromptVersions ON Prompts.Id = PromptVersions.PromptId JOIN
        Llms ON Prompts.LlmId = Llms.Id
        WHERE Prompts.Id = '{prompt_id}'
        AND PromptVersions.IsCurrentVersion = 1
        """
    
    async with conn.cursor() as cursor:
        await cursor.execute(sql_query)
        records = await cursor.fetchall()
        if len(records) > 0:
            return records[0][0]
        return None


async def a_get_current_version_by_prompt_id(conn: aioodbc.Connection, prompt_id: str) -> Optional[str]:
    sql_query = f"""
    SELECT Version
    FROM Prompts JOIN 
        PromptVersions ON Prompts.Id = PromptVersions.PromptId
    WHERE Prompts.Id = '{prompt_id}'
    AND PromptVersions.IsCurrentVersion = 1
    """

    async with conn.cursor() as cursor:
        await cursor.execute(sql_query)
        records = await cursor.fetchall()
        if len(records) > 0:
            return records[0][0]
        return None


async def a_get_prompt_messages_by_prompt_version(conn: aioodbc.Connection, prompt_id: str, prompt_version: str) -> list[MsSqlLlmMessage]:
    sql_query = f"""
    SELECT LlmSections.Code, PromptSections.LlmSectionValue, PromptSections.Sorting
    FROM PromptVersions JOIN
    PromptSections ON PromptVersions.Id = PromptSections.PromptVersionId JOIN
    LlmSections ON PromptSections.LlmSectionId = LlmSections.Id
    WHERE PromptVersions.PromptId = '{prompt_id}'
    AND PromptVersions.Version = '{prompt_version}'
    ORDER BY PromptSections.Sorting
    """

    messages_to_return: list[MsSqlLlmMessage] = []
    async with conn.cursor() as cursor:
        await cursor.execute(sql_query)
        records = await cursor.fetchall()
        for r in records:
            messages_to_return.append(
                MsSqlLlmMessage(r.Code, r.LlmSectionValue))

    return messages_to_return


async def a_get_prompt_parameters_by_prompt_version(conn: aioodbc.Connection, prompt_id: str, prompt_version: str) -> Dict[str, Any]:
    sql_query = f"""
    SELECT LlmParameters.Code, PromptParameters.LlmParameterValue, LlmParameters.TypeId
    FROM PromptVersions JOIN
    PromptParameters ON PromptVersions.Id = PromptParameters.PromptVersionId JOIN
    LlmParameters ON PromptParameters.LlmParameterId = LlmParameters.Id
    WHERE PromptVersions.PromptId = '{prompt_id}'
    AND PromptVersions.Version = '{prompt_version}'
    ORDER BY LlmParameters.Sorting
    """

    parameters: Dict[str, Any] = {}
    async with conn.cursor() as cursor:
        await cursor.execute(sql_query)
        records = await cursor.fetchall()
        for r in records:
            parameters[r.Code] = get_parameter_value(
                r.TypeId, r.LlmParameterValue)

    return parameters

async def a_get_all_prompt_templates_name_and_content(conn: aioodbc.Connection) -> Dict[str, Any]:
    sql_query= "SELECT name, content FROM PromptTemplates"
    templates_dict = {}
    async with conn.cursor() as cursor:
        await cursor.execute(sql_query)
        records = await cursor.fetchall()
        for r in records:
            templates_dict[r.name] = r.content

    return templates_dict

def get_parameter_value(type: str, value: str):
    if type == 1:  # float
        return float(value)
    elif type == 2:  # string
        return value
    elif type == 3:  # int
        return int(value)
    elif type == 4:  # list
        return value.split(',')

    raise ValueError(f"Invalid type: {type}")