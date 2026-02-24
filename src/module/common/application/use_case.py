from abc import abstractmethod
from datetime import datetime
from logging import getLogger
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

_logger = getLogger(__name__)


class UseCaseRequest(BaseModel):
    model_config = ConfigDict(frozen=True)


class UseCaseResponse(BaseModel):
    model_config = ConfigDict(frozen=True)


RequestT = TypeVar("RequestT", bound=UseCaseRequest)
ResponseT = TypeVar("ResponseT", bound=UseCaseResponse)


class UseCase(Generic[RequestT, ResponseT]):

    async def __call__(self, request: RequestT) -> ResponseT:
        start = datetime.now()

        _logger.debug("Execute UseCase[%s] with %s", self.__class__.__name__, request)

        result = await self.execute(request)

        _logger.debug(
            "Finish UseCase[%s] on time {%s} with %s", self.__class__.__name__, datetime.now() - start, result
        )

        return result

    @abstractmethod
    async def execute(self, request: RequestT) -> ResponseT:
        """
        Implements the UseCase Logic
        """
