import uuid
from dataclasses import dataclass

import pytest
from dependency_injector.containers import DeclarativeContainer

from src.module.common.application.use_case import UseCase
from src.module.providers import UseCaseProvider, RequestScoped, ApplicationScoped


@dataclass
class TestContextUseCase(UseCase[int, int]):

    session_id: int

    async def execute(self, request: int = None) -> int:
        return self.session_id


def session_maker():
    return lambda: uuid.uuid4().int


class ContextTestContainer(DeclarativeContainer):

    session_maker = ApplicationScoped(session_maker)

    session = RequestScoped(session_maker.provided.call())

    use_case_one = UseCaseProvider(
        TestContextUseCase,
        session_id=session,
    )

    use_case_two = UseCaseProvider(
        TestContextUseCase,
        session_id=session,
    )


@pytest.fixture(scope="function")
def container():
    return ContextTestContainer()
