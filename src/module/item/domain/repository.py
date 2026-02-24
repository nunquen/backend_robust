from abc import abstractmethod

from src.module.common.domain.repository import Repository
from src.module.item.domain.item import Item, ItemID


class ItemRepository(Repository):

    @abstractmethod
    async def create(self, item: Item) -> Item: ...

    @abstractmethod
    async def update(self, item: Item) -> Item: ...

    @abstractmethod
    async def delete(self, item: Item): ...

    @abstractmethod
    async def find_by_id(self, item_id: ItemID) -> Item | None: ...

    @abstractmethod
    async def list(self, *, limit: int = 100, offset: int = 0) -> list[Item]: ...
