from abc import ABC, abstractmethod
from logging import Logger
import os
from models.apis.ocr_request import OCRRequest
from models.apis.ocr_response import OCRResponse


class OCRServiceBase(ABC):

    @staticmethod
    @abstractmethod
    def model_id(cls):
        raise NotImplementedError()

    @abstractmethod
    def execute(self, file: bytes, request: OCRRequest, logger: Logger) -> OCRResponse:
        pass
