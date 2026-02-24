from dependency_injector import providers
from dependency_injector.containers import DeclarativeContainer

from src.config.langsmith import LangSmithSettings
from src.module.example.application.http import build_router
from src.module.example.application.service.langsmith import LangSmithManager
from src.module.example.application.use_case.create_user_use_case import CreateUserUseCase
from src.module.example.infrastructure.repository.in_memory.user_repository import InMemoryUserRepository
from src.module.providers import RouteProvider, UseCaseProvider, RepositoryProvider


class ExampleInMemoryRepositoryContainer(DeclarativeContainer):

    user_repository = RepositoryProvider(
        InMemoryUserRepository,
    )


class ExampleUseCaseContainer(DeclarativeContainer):
    repository = providers.DependenciesContainer()

    create_user = UseCaseProvider(
        CreateUserUseCase,
        user_repository=repository.user_repository,
    )


class ExampleContainer(DeclarativeContainer):
    config = providers.Configuration()

    routes = RouteProvider(build_router)

    langsmith_config = providers.Singleton(
        LangSmithSettings.from_dict,
        data=config.langsmith,
    )

    langsmith_manager = providers.Singleton(
        LangSmithManager,
        settings=langsmith_config,
    )

    repositories = providers.Container(
        ExampleInMemoryRepositoryContainer,
    )

    use_cases = providers.Container(
        ExampleUseCaseContainer,
        repository=repositories,
    )
