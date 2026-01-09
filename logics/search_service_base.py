from abc import ABC, abstractmethod
from logging import Logger
import os
from models.apis.search_request import SearchRequest
from models.apis.search_response import SearchResponse
from aiohttp import ClientSession

class SearchServiceBase(ABC):

    @staticmethod
    @abstractmethod
    def model_id(cls):
        raise NotImplementedError()

    @abstractmethod
    def a_execute(self, request: SearchRequest, logger: Logger, session: ClientSession, secret: str) -> SearchResponse:
        pass
