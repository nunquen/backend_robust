from datetime import datetime, timezone
from uuid import uuid4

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


def test_item_id_property():
    item = _make_item()

    assert isinstance(item.id, str)


def test_append_status_history_sets_updated_at():
    item = _make_item()

    assert item.updated_at_dt is None

    item.append_status_history(ItemStatus.DRAFT)

    assert len(item.status_history) == 1
    assert item.status_history[0]["status"] == ItemStatus.DRAFT.value
    assert item.updated_at_dt is not None


def test_append_status_history_no_touch():
    item = _make_item()

    item.append_status_history(ItemStatus.DRAFT, touch_updated=False)

    assert len(item.status_history) == 1
    assert item.updated_at_dt is None


def test_next_status_progression():
    item = _make_item(ItemStatus.DRAFT)

    assert item.next_status() == ItemStatus.LOCAL

    item.type_enum_str = ItemStatus.PROD

    assert item.next_status() is None


def test_transition_to_updates_status_and_history():
    item = _make_item(ItemStatus.DRAFT)

    item.transition_to(ItemStatus.LOCAL)

    assert item.type_enum_str == ItemStatus.LOCAL
    assert item.status_history[-1]["status"] == ItemStatus.LOCAL.value
