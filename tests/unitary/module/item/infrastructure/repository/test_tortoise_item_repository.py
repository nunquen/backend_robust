import pytest
from unittest.mock import AsyncMock

from src.module.item.domain.item import Item
from src.module.item.infrastructure.repository.tortoise_item_repository import TortoiseItemRepository


@pytest.mark.asyncio
async def test_create_and_update_calls_save():
    repo = TortoiseItemRepository()
    item = Item(name_str="name", description_str="description")
    item.save = AsyncMock()

    await repo.create(item)
    await repo.update(item)

    assert item.save.await_count == 2


@pytest.mark.asyncio
async def test_delete_calls_delete():
    repo = TortoiseItemRepository()
    item = Item(name_str="name", description_str="description")
    item.delete = AsyncMock()

    await repo.delete(item)

    item.delete.assert_awaited_once()


@pytest.mark.asyncio
async def test_find_by_id(monkeypatch):
    repo = TortoiseItemRepository()
    expected = Item(name_str="name", description_str="description")

    async def _get_or_none(*, item_id):
        assert item_id == "123"
        return expected

    monkeypatch.setattr(Item, "get_or_none", staticmethod(_get_or_none))

    result = await repo.find_by_id("123")

    assert result is expected


@pytest.mark.asyncio
async def test_list_items(monkeypatch):
    repo = TortoiseItemRepository()
    items = [Item(name_str="name", description_str="description"), Item(name_str="name2", description_str="description2")]

    class DummyQuery:
        def __init__(self, data):
            self._data = data

        def limit(self, _):
            return self

        async def offset(self, _):
            return self._data

    monkeypatch.setattr(Item, "all", staticmethod(lambda: DummyQuery(items)))

    result = await repo.list(limit=10, offset=5)

    assert result == items
