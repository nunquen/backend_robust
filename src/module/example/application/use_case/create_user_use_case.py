from dataclasses import dataclass

from pydantic import Field

from src.module.common.application.use_case import UseCase, UseCaseRequest, UseCaseResponse
from src.module.example.domain.user.repository import UserRepository
from src.module.example.domain.user.user import UserID, User
from src.module.example.domain.user.values import Address


class CreateUserRequest(UseCaseRequest):
    name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(...)
    password: str = Field(...)
    address: Address


class CreateUserResponse(UseCaseResponse):
    user_id: UserID


@dataclass(frozen=True)
class CreateUserUseCase(UseCase[CreateUserRequest, CreateUserResponse]):

    user_repository: UserRepository

    async def execute(self, request: CreateUserRequest) -> CreateUserResponse:

        user = await User.create_user(
            name=request.name,
            email=request.email,
            plain_pwd=request.password,
            address=request.address,
        )

        persisted_user = self.user_repository.create(user)

        return CreateUserResponse(user_id=persisted_user.id)
