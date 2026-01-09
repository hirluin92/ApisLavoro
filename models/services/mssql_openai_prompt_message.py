from dataclasses import dataclass

@dataclass
class MsSqlLlmMessage():
    role: str
    content: str