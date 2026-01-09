from pydantic import BaseModel
from typing import Dict, Optional

class CompletionRequest(BaseModel):
    prompt_id: str
    version: Optional[str] = None
    placeholder_values: Dict[str, str] = {}
    llm_model_id: str
    deployment_model: Optional[str] = None  # Permette al consumer di specificare il modello via header
    optional: dict = {}
