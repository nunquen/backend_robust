from dependency_injector import providers
from dependency_injector.containers import DeclarativeContainer
from tortoise import Tortoise

from src.module.providers import ApplicationScoped
from .config import TortoiseDatabaseConfig


async def init_tortoise_resource(config: TortoiseDatabaseConfig):
    """Initialize Tortoise ORM."""
    if not config.enabled:
        yield
        return
    tortoise_config = config.to_tortoise_config()
    await Tortoise.init(config=tortoise_config)
    yield
    await Tortoise.close_connections()


class TortoiseContainer(DeclarativeContainer):
    config = providers.Configuration()

    database_config = ApplicationScoped(
        TortoiseDatabaseConfig.from_dict,
        data=config,
    )

    @staticmethod
    async def init_tortoise(config: TortoiseDatabaseConfig):
        if not config.enabled:
            return
        tortoise_config = config.to_tortoise_config()
        await Tortoise.init(config=tortoise_config)

    @staticmethod
    async def close_tortoise():
        await Tortoise.close_connections()
