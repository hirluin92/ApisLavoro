"""Service per il recupero semplificato di prompt da SQL"""

from typing import Any, Optional, List
from models.apis.prompt_request import AggregatePromptRequestItem
from models.apis.prompt_response import PromptEditorResponseBody
from services.logging import Logger
from logics.prompts_service import a_get_prompts_from_sql
from exceptions.custom_validation_error import CustomValidationError


async def a_get_prompt_by_id(
    prompt_id: str,
    logger: Logger,
    prompt_version: Optional[str] = None,
    context: Optional[dict[str, Any]] = None,
    resolve_jinja: bool = True
) -> PromptEditorResponseBody:
    """
    Recupera un singolo prompt da SQL.
    
    Wrapper semplice per a_get_prompts_from_sql che semplifica l'uso
    quando si deve recuperare un solo prompt.
    
    Args:
        prompt_id: ID del prompt da recuperare
        logger: Logger per tracciamento
        prompt_version: Versione del prompt (opzionale, usa latest se None)
        context: Context per risoluzione Jinja2 (opzionale)
        resolve_jinja: Se True, risolve i template Jinja2 (default: True)
    
    Returns:
        PromptEditorResponseBody: Il prompt recuperato
    
    Raises:
        CustomValidationError: Se il prompt non viene trovato o la risposta è vuota
        Jinja2RenderingError: Se c'è un errore nella risoluzione Jinja2
    """
    # Crea AggregatePromptRequestItem
    prompt_request = AggregatePromptRequestItem(
        id=prompt_id,
        version=prompt_version,
        label=None,  # Non necessario per il recupero
        context=context
    )
    
    # Converte resolve_jinja bool in stringa per a_get_prompts_from_sql
    resolve_jinja_str = 'true' if resolve_jinja else 'false'
    
    # Chiama a_get_prompts_from_sql con lista di 1 elemento
    response_list = await a_get_prompts_from_sql(
        logger=logger,
        request=[prompt_request],
        resolveJinja=resolve_jinja_str
    )
    
    # Verifica che la risposta non sia vuota
    if not response_list or len(response_list) == 0:
        raise CustomValidationError(
            0, None, f"Prompt '{prompt_id}' non trovato o risposta vuota"
        )
    
    # Ritorna il primo elemento (dovrebbe essere l'unico)
    if len(response_list) > 1:
        logger.warning(
            f"a_get_prompt_by_id: ricevuti {len(response_list)} prompt invece di 1. "
            f"Ritorno il primo (ID: {response_list[0].id})"
        )
    
    return response_list[0]


async def a_get_prompts_by_ids(
    prompt_requests: List[AggregatePromptRequestItem],
    logger: Logger,
    resolve_jinja: bool = True
) -> List[PromptEditorResponseBody]:
    """
    Recupera LISTA di prompt da SQL Database (batch ottimizzato).
    
    Wrapper per a_get_prompts_from_sql che mantiene efficienza batch.
    
    Args:
        prompt_requests: Lista di richieste prompt
        logger: Logger per tracing
        resolve_jinja: Se True, risolve template Jinja2
    
    Returns:
        Lista di prompt recuperati
        
    Raises:
        CustomValidationError: Se nessun prompt trovato
    """
    prompts = await a_get_prompts_from_sql(
        logger,
        prompt_requests,
        resolveJinja='true' if resolve_jinja else 'false'
    )
    
    if not prompts or len(prompts) == 0:
        raise CustomValidationError(0, None, "No prompts found for given IDs")
    
    return prompts

