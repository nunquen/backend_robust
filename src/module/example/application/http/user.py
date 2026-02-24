from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from src.app import application
from src.module.example.application.use_case.create_user_use_case import CreateUserUseCase, CreateUserRequest
from src.module.example.domain.user.values import Address

router = APIRouter(prefix="/user", tags=["user"])


class AddressDTO(BaseModel):
    """Shared DTO for address data."""

    model_config = ConfigDict(frozen=True)

    street: str
    city: str
    postal_code: str

    def to_domain(self) -> Address:
        return Address(
            street=self.street,
            city=self.city,
            postal_code=self.postal_code,
        )


class CreateUserRequestDTO(BaseModel):
    """Request DTO for user creation."""

    model_config = ConfigDict(frozen=True)

    name: str = Field(max_length=100, title="User name", description="the name of the user, must be unique")
    email: str = Field(...)
    password: str = Field(min_length=8, max_length=100)
    address: AddressDTO


class CreateUserResponseDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    user_id: str


@router.post('')
async def create_user(new_user: CreateUserRequestDTO):
    app = application()

    use_case = app.find_use_case(CreateUserUseCase)
    request = CreateUserRequest(
        name=new_user.name,
        email=new_user.email,
        password=new_user.password,
        address=new_user.address.to_domain(),
    )

    response = await use_case(request)

    return CreateUserResponseDTO(user_id=response.user_id)
