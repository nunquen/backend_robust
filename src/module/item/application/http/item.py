from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.app import application
from src.module.item.application.use_case.promote_item_use_case import (
    PromoteItemRequest,
    PromoteItemResponse,
    PromoteItemUseCase,
)
from src.module.item.domain.errors import ItemNotFoundError, InvalidItemStatusTransitionError
from src.module.item.domain.item import Item, ItemStatus

router = APIRouter(prefix="/item", tags=["item"])


class ItemStatusHistoryDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    status: ItemStatus
    changed_at: datetime

    @classmethod
    def from_domain(cls, entry: dict) -> "ItemStatusHistoryDTO":
        return cls(
            status=ItemStatus(entry["status"]),
            changed_at=entry["changed_at"],
        )


class ItemResponseDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    item_id: str
    name_str: str
    description_str: str
    image_url: Optional[str]
    type_enum_str: ItemStatus
    status_history: list[ItemStatusHistoryDTO]
    created_at_dt: datetime
    updated_at_dt: Optional[datetime]

    @classmethod
    def from_domain(cls, item: Item) -> "ItemResponseDTO":
        history = item.status_history or []
        return cls(
            item_id=item.id,
            name_str=item.name_str,
            description_str=item.description_str,
            image_url=item.image_url,
            type_enum_str=item.type_enum_str,
            status_history=[ItemStatusHistoryDTO.from_domain(entry) for entry in history],
            created_at_dt=item.created_at_dt,
            updated_at_dt=item.updated_at_dt,
        )


class CreateItemRequestDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    name_str: str = Field(min_length=1, max_length=200)
    description_str: str = Field(min_length=1, max_length=2000)
    image_url: Optional[str] = Field(default=None, max_length=2000)
    type_enum_str: ItemStatus = Field(default=ItemStatus.DRAFT)

    @field_validator("type_enum_str")
    @classmethod
    def validate_initial_status(cls, value: ItemStatus) -> ItemStatus:
        if value not in (ItemStatus.DRAFT, ItemStatus.LOCAL):
            raise ValueError("New items must start in DRAFT or LOCAL")
        return value


class UpdateItemRequestDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    name_str: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description_str: Optional[str] = Field(default=None, min_length=1, max_length=2000)
    image_url: Optional[str] = Field(default=None, max_length=2000)


class PromoteItemResponseDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    item_id: str
    previous_status: ItemStatus
    new_status: ItemStatus

    @classmethod
    def from_domain(cls, response: PromoteItemResponse) -> "PromoteItemResponseDTO":
        return cls(
            item_id=response.item_id,
            previous_status=response.previous_status,
            new_status=response.new_status,
        )


@router.post("")
async def create_item(new_item: CreateItemRequestDTO) -> ItemResponseDTO:
    item = Item(
        name_str=new_item.name_str,
        description_str=new_item.description_str,
        image_url=new_item.image_url,
        type_enum_str=new_item.type_enum_str,
    )
    item.append_status_history(new_item.type_enum_str, touch_updated=False)
    await item.save()
    return ItemResponseDTO.from_domain(item)


@router.get("")
async def list_items(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[ItemResponseDTO]:
    items = await Item.all().limit(limit).offset(offset)
    return [ItemResponseDTO.from_domain(item) for item in items]


@router.get("/{item_id}")
async def get_item(item_id: str) -> ItemResponseDTO:
    item = await Item.get_or_none(item_id=item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return ItemResponseDTO.from_domain(item)


@router.put("/{item_id}")
async def update_item(item_id: str, update: UpdateItemRequestDTO) -> ItemResponseDTO:
    item = await Item.get_or_none(item_id=item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")

    payload = update.model_dump(exclude_unset=True)
    if not payload:
        raise HTTPException(status_code=400, detail="No fields provided for update")

    if "name_str" in payload:
        item.name_str = payload["name_str"]
    if "description_str" in payload:
        item.description_str = payload["description_str"]
    if "image_url" in payload:
        item.image_url = payload["image_url"]

    item.updated_at_dt = datetime.now(timezone.utc)
    await item.save()

    return ItemResponseDTO.from_domain(item)


@router.delete("/{item_id}", status_code=204)
async def delete_item(item_id: str):
    item = await Item.get_or_none(item_id=item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    await item.delete()


@router.post("/{item_id}/promote")
async def promote_item(item_id: str) -> PromoteItemResponseDTO:
    app = application()
    use_case = app.find_use_case(PromoteItemUseCase)

    try:
        response = await use_case(PromoteItemRequest(item_id=item_id))
    except ItemNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InvalidItemStatusTransitionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return PromoteItemResponseDTO.from_domain(response)
