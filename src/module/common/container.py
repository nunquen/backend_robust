from dependency_injector import providers
from dependency_injector.containers import DeclarativeContainer

from src.module.common.application.http import build_router
from src.module.common.infrastructure.tortoise.container import TortoiseContainer, init_tortoise_resource
from src.module.providers import RouteProvider


class CommonContainer(DeclarativeContainer):
    config = providers.Configuration()

    tortoise = providers.Container(
        TortoiseContainer,
        config=config.tortoise,
    )

    tortoise_init = providers.Resource(
        init_tortoise_resource,
        config=tortoise.database_config,
    )

    routes = RouteProvider(build_router)
