from typing import Dict
from pydantic import BaseModel

class OCRRequest(BaseModel):
    provider_id: str
    optional: Dict[str, str]
