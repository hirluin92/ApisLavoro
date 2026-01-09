from dataclasses import dataclass
from typing import Any, Optional
from pydantic import BaseModel
class PromptRequest(BaseModel):
    context: Optional[dict[str, Any]] = None


class AggregatePromptRequestItem(PromptRequest):
    id: str
    label: Optional[str] = None
    version: Optional[str] = None


@dataclass
class AggregatePromptRequestItemWithIndex:
    index: int
    request_item: AggregatePromptRequestItem