from dependency_injector import providers
from dependency_injector.containers import DeclarativeContainer

from src.module.common.container import CommonContainer
from src.module.example.container import ExampleContainer
from src.module.item.container import ItemContainer


class ModuleContainer(DeclarativeContainer):
    config = providers.Configuration()

    common_container = providers.Container(
        CommonContainer,
        config=config.common,
    )

    example_container = providers.Container(
        ExampleContainer,
        config=config.example,
    )

    item_container = providers.Container(
        ItemContainer,
        config=config.item,
    )
