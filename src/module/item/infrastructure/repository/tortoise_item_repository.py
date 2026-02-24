from src.module.item.domain.item import Item, ItemID
from src.module.item.domain.repository import ItemRepository


class TortoiseItemRepository(ItemRepository):

    async def create(self, item: Item) -> Item:
        await item.save()
        return item

    async def update(self, item: Item) -> Item:
        await item.save()
        return item

    async def delete(self, item: Item):
        await item.delete()

    async def find_by_id(self, item_id: ItemID) -> Item | None:
        return await Item.get_or_none(item_id=item_id)

    async def list(self, *, limit: int = 100, offset: int = 0) -> list[Item]:
        return await Item.all().limit(limit).offset(offset)
