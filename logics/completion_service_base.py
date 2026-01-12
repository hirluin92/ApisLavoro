from abc import ABC, abstractmethod
from logging import Logger
from models.apis.completion_request import CompletionRequest
from models.apis.completion_response import CompletionResponse
from typing import Optional, Dict
import re

class CompletionServiceBase(ABC):
     
    @staticmethod
    @abstractmethod
    def model_id(cls):
        raise NotImplementedError()
    
    @abstractmethod
    async def a_execute(self, request: CompletionRequest, logger: Logger, secret: str, config: Optional[Dict[str, Optional[str]]] = None) -> CompletionResponse:
        pass
    
    def extract_sections(self, content):
        # Definire la regex per estrarre le sezioni
        pattern = re.compile(r'(\[System\]|\[User\])(.*?)(?=(?:\[System\]|\[User\])|$)', re.DOTALL)
    
        # Utilizzare findall per trovare tutte le corrispondenze
        matches = pattern.findall(content)
        
        # Creare una lista di dizionari con il tipo di sezione e il contenuto
        sections = [{'type': match[0][1:-1], 'content': match[1].strip()} for match in matches]
        
        return sections