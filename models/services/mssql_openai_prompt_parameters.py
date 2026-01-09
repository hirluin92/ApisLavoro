from dataclasses import dataclass


@dataclass
class MsSqlOpenAIPromptParameters:
    temperature: float
    top_p: float
    max_response: int
    stop_sequence: list[str]
