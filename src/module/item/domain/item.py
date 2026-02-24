from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Optional, TypedDict
from uuid import uuid4

from tortoise import fields
from tortoise.models import Model

ItemID = str


class ItemStatus(str, Enum):
    DRAFT = "DRAFT"
    LOCAL = "LOCAL"
    STAGE = "STAGE"
    PROD = "PROD"


class ItemStatusHistoryEntry(TypedDict):
    status: str
    changed_at: str


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class Item(Model):
    """Item domain entity using Tortoise ORM."""

    item_id = fields.UUIDField(pk=True, default=uuid4)
    name_str = fields.TextField()
    description_str = fields.TextField()
    image_url = fields.TextField(null=True)
    type_enum_str = fields.CharEnumField(ItemStatus, default=ItemStatus.DRAFT)
    status_history = fields.JSONField(default=list)
    created_at_dt = fields.DatetimeField(auto_now_add=True)
    updated_at_dt = fields.DatetimeField(null=True)

    class Meta:
        table = "app_item"
        ordering = ["-created_at_dt"]

    @property
    def id(self) -> ItemID:
        return str(self.item_id)

    def append_status_history(self, status: ItemStatus, *, touch_updated: bool = True):
        history = list(self.status_history or [])
        history.append(
            {
                "status": status.value,
                "changed_at": _utc_now_iso(),
            }
        )
        self.status_history = history
        if touch_updated:
            self.updated_at_dt = datetime.now(timezone.utc)

    def next_status(self) -> Optional[ItemStatus]:
        order = [ItemStatus.DRAFT, ItemStatus.LOCAL, ItemStatus.STAGE, ItemStatus.PROD]
        try:
            idx = order.index(self.type_enum_str)
        except ValueError:
            return None
        if idx >= len(order) - 1:
            return None
        return order[idx + 1]

    def transition_to(self, new_status: ItemStatus):
        self.type_enum_str = new_status
        self.append_status_history(new_status, touch_updated=True)
