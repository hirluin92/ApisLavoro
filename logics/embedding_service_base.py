from abc import ABC, abstractmethod
from logging import Logger
import os
from typing import List

class EmbeddingServiceBase(ABC):

    @staticmethod
    @abstractmethod
    def model_id(cls):
        raise NotImplementedError()

    @abstractmethod
    def a_get_embedding(self, text: str, logger: Logger, secret: str) -> List[float]:
        pass
