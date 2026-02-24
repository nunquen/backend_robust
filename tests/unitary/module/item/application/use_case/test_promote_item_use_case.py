import pytest
from uuid import uuid4
from datetime import datetime, timezone

from src.module.item.application.use_case.promote_item_use_case import (
    PromoteItemUseCase,
    PromoteItemRequest,
)
from src.module.item.domain.errors import ItemNotFoundError, InvalidItemStatusTransitionError
from src.module.item.domain.item import Item, ItemStatus


def _make_item(status: ItemStatus) -> Item:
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


class DummyRepository:
    def __init__(self, item):
        self.item = item
        self.updated = False

    async def find_by_id(self, _):
        return self.item

    async def update(self, _):
        self.updated = True


@pytest.mark.asyncio
async def test_promote_item_success():
    item = _make_item(ItemStatus.DRAFT)
    repo = DummyRepository(item)
    use_case = PromoteItemUseCase(item_repository=repo)

    response = await use_case(PromoteItemRequest(item_id=item.id))

    assert response.item_id == item.id
    assert response.previous_status == ItemStatus.DRAFT
    assert response.new_status == ItemStatus.LOCAL
    assert item.type_enum_str == ItemStatus.LOCAL
    assert repo.updated is True


@pytest.mark.asyncio
async def test_promote_item_not_found():
    repo = DummyRepository(item=None)
    use_case = PromoteItemUseCase(item_repository=repo)

    with pytest.raises(ItemNotFoundError):
        await use_case(PromoteItemRequest(item_id="missing"))


@pytest.mark.asyncio
async def test_promote_item_invalid_transition():
    item = _make_item(ItemStatus.PROD)
    repo = DummyRepository(item)
    use_case = PromoteItemUseCase(item_repository=repo)

    with pytest.raises(InvalidItemStatusTransitionError):
        await use_case(PromoteItemRequest(item_id=item.id))
