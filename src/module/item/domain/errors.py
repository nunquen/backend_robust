from src.module.common.domain.errors import DomainError


class ItemNotFoundError(DomainError):
    pass


class InvalidItemStatusTransitionError(DomainError):
    pass
