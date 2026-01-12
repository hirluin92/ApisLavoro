from typing import Optional, Dict, Any

class CompletionResponse():
    answer: list[any]
    model_info: Optional[Dict[str, Any]] = None  # Informazioni sul model/version utilizzati
    
    
    