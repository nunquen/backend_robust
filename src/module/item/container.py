from dependency_injector import providers
from dependency_injector.containers import DeclarativeContainer

from src.module.item.application.http import build_router
from src.module.item.application.use_case.promote_item_use_case import PromoteItemUseCase
from src.module.item.infrastructure.repository.tortoise_item_repository import TortoiseItemRepository
from src.module.providers import RouteProvider, RepositoryProvider, UseCaseProvider


class ItemRepositoryContainer(DeclarativeContainer):

    item_repository = RepositoryProvider(
        TortoiseItemRepository,
    )


class ItemUseCaseContainer(DeclarativeContainer):
    repository = providers.DependenciesContainer()

    promote_item = UseCaseProvider(
        PromoteItemUseCase,
        item_repository=repository.item_repository,
    )


class ItemContainer(DeclarativeContainer):
    config = providers.Configuration()

    routes = RouteProvider(build_router)

    repositories = providers.Container(
        ItemRepositoryContainer,
    )

    use_cases = providers.Container(
        ItemUseCaseContainer,
        repository=repositories,
    )
