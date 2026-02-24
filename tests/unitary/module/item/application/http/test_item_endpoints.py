from datetime import datetime, timezone
from uuid import uuid4

import pytest
from unittest.mock import AsyncMock
from fastapi import HTTPException
from pydantic import ValidationError

from src.module.item.application.http import item as item_http
from src.module.item.application.use_case.promote_item_use_case import PromoteItemResponse
from src.module.item.domain.errors import ItemNotFoundError, InvalidItemStatusTransitionError
from src.module.item.domain.item import Item, ItemStatus


def _make_item(status: ItemStatus = ItemStatus.DRAFT) -> Item:
    item = Item(
        item_id=uuid4(),
        name_str="name",
        description_str="description",
        image_url=None,
        type_enum_str=status,
    )
    item.created_at_dt = datetime.now(timezone.utc)
    item.status_history = []
    return item


@pytest.mark.asyncio
async def test_create_item_success(monkeypatch):
    async def _save(self):
        if self.created_at_dt is None:
            self.created_at_dt = datetime.now(timezone.utc)

    monkeypatch.setattr(Item, "save", _save)

    payload = item_http.CreateItemRequestDTO(
        name_str="item",
        description_str="desc",
        image_url=None,
        type_enum_str=ItemStatus.DRAFT,
    )

    response = await item_http.create_item(payload)

    assert response.name_str == "item"
    assert response.type_enum_str == ItemStatus.DRAFT
    assert len(response.status_history) == 1
    assert response.status_history[0].status == ItemStatus.DRAFT


def test_create_item_invalid_status():
    with pytest.raises(ValidationError):
        item_http.CreateItemRequestDTO(
            name_str="item",
            description_str="desc",
            image_url=None,
            type_enum_str=ItemStatus.STAGE,
        )


@pytest.mark.asyncio
async def test_list_items(monkeypatch):
    items = [_make_item(), _make_item(ItemStatus.LOCAL)]

    class DummyQuery:
        def __init__(self, data):
            self._data = data

        def limit(self, _):
            return self

        async def offset(self, _):
            return self._data

    monkeypatch.setattr(Item, "all", staticmethod(lambda: DummyQuery(items)))

    response = await item_http.list_items(limit=2, offset=0)

    assert len(response) == 2
    assert response[0].type_enum_str == ItemStatus.DRAFT


@pytest.mark.asyncio
async def test_get_item_not_found(monkeypatch):
    async def _get_or_none(*, item_id):
        return None

    monkeypatch.setattr(Item, "get_or_none", staticmethod(_get_or_none))

    with pytest.raises(HTTPException) as exc:
        await item_http.get_item("missing")

    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_update_item_no_fields(monkeypatch):
    item = _make_item()

    async def _get_or_none(*, item_id):
        return item

    monkeypatch.setattr(Item, "get_or_none", staticmethod(_get_or_none))

    with pytest.raises(HTTPException) as exc:
        await item_http.update_item(item.id, item_http.UpdateItemRequestDTO())

    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_update_item_success(monkeypatch):
    item = _make_item()

    async def _get_or_none(*, item_id):
        return item

    async def _save(self):
        return None

    monkeypatch.setattr(Item, "get_or_none", staticmethod(_get_or_none))
    monkeypatch.setattr(Item, "save", _save)

    payload = item_http.UpdateItemRequestDTO(
        name_str="new-name",
        description_str="new-desc",
        image_url="http://img",
    )

    response = await item_http.update_item(item.id, payload)

    assert response.name_str == "new-name"
    assert response.description_str == "new-desc"
    assert response.image_url == "http://img"
    assert response.updated_at_dt is not None


@pytest.mark.asyncio
async def test_delete_item_not_found(monkeypatch):
    async def _get_or_none(*, item_id):
        return None

    monkeypatch.setattr(Item, "get_or_none", staticmethod(_get_or_none))

    with pytest.raises(HTTPException) as exc:
        await item_http.delete_item("missing")

    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_delete_item_success(monkeypatch):
    item = _make_item()
    item.delete = AsyncMock()

    async def _get_or_none(*, item_id):
        return item

    monkeypatch.setattr(Item, "get_or_none", staticmethod(_get_or_none))

    await item_http.delete_item(item.id)

    item.delete.assert_awaited_once()


@pytest.mark.asyncio
async def test_promote_item_success(monkeypatch):
    class DummyUseCase:
        async def __call__(self, _):
            return PromoteItemResponse(
                item_id="123",
                previous_status=ItemStatus.DRAFT,
                new_status=ItemStatus.LOCAL,
            )

    class DummyApp:
        def find_use_case(self, _):
            return DummyUseCase()

    monkeypatch.setattr(item_http, "application", lambda: DummyApp())

    response = await item_http.promote_item("123")

    assert response.item_id == "123"
    assert response.previous_status == ItemStatus.DRAFT
    assert response.new_status == ItemStatus.LOCAL


@pytest.mark.asyncio
async def test_promote_item_errors(monkeypatch):
    class NotFoundUseCase:
        async def __call__(self, _):
            raise ItemNotFoundError("not found")

    class InvalidUseCase:
        async def __call__(self, _):
            raise InvalidItemStatusTransitionError("invalid")

    class DummyApp:
        def __init__(self, uc):
            self._uc = uc

        def find_use_case(self, _):
            return self._uc

    monkeypatch.setattr(item_http, "application", lambda: DummyApp(NotFoundUseCase()))

    with pytest.raises(HTTPException) as exc:
        await item_http.promote_item("missing")

    assert exc.value.status_code == 404

    monkeypatch.setattr(item_http, "application", lambda: DummyApp(InvalidUseCase()))

    with pytest.raises(HTTPException) as exc:
        await item_http.promote_item("invalid")

    assert exc.value.status_code == 400
