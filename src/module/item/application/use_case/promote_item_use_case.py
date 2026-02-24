from dataclasses import dataclass

from src.module.common.application.use_case import UseCase, UseCaseRequest, UseCaseResponse
from src.module.item.domain.errors import ItemNotFoundError, InvalidItemStatusTransitionError
from src.module.item.domain.item import ItemID, ItemStatus
from src.module.item.domain.repository import ItemRepository


class PromoteItemRequest(UseCaseRequest):
    item_id: ItemID


class PromoteItemResponse(UseCaseResponse):
    item_id: ItemID
    previous_status: ItemStatus
    new_status: ItemStatus


@dataclass(frozen=True)
class PromoteItemUseCase(UseCase[PromoteItemRequest, PromoteItemResponse]):

    item_repository: ItemRepository

    async def execute(self, request: PromoteItemRequest) -> PromoteItemResponse:
        item = await self.item_repository.find_by_id(request.item_id)
        if item is None:
            raise ItemNotFoundError(f"Item {request.item_id} not found")

        next_status = item.next_status()
        if next_status is None:
            raise InvalidItemStatusTransitionError("Item is already in PROD and cannot be promoted")

        previous_status = item.type_enum_str
        item.transition_to(next_status)
        await self.item_repository.update(item)

        return PromoteItemResponse(
            item_id=item.id,
            previous_status=previous_status,
            new_status=next_status,
        )
