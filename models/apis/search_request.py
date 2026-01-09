from typing import Dict
from pydantic import BaseModel

class SearchRequest(BaseModel):
    query_type: str
    query_text: str
    select_fields: str
    filter: str 
    top: int
    index: str
    provider_id: str
    extended_properties: Dict[str, str]
