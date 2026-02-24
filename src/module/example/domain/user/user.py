from typing import Optional
from uuid import uuid4

from tortoise.models import Model
from tortoise import fields

from src.module.example.domain.user.password_rules import MinLengthPassword
from src.module.example.domain.user.values import Address

UserID = str


class User(Model):
    """User domain entity using Tortoise ORM."""

    user_id = fields.UUIDField(pk=True, default=uuid4)
    name = fields.TextField()
    email = fields.CharField(max_length=255, unique=True)
    address_str = fields.TextField()
    hashed_pwd = fields.BinaryField(null=True)
    enabled_bool = fields.BooleanField(default=True)
    created_at_dt = fields.DatetimeField(auto_now_add=True)
    updated_at_dt = fields.DatetimeField(auto_now=True)

    class Meta:
        table = 'app_user'
        ordering = ['-created_at_dt']

    @classmethod
    async def create_user(cls, *, name: str, email: str, plain_pwd: str, address: Address) -> 'User':
        user = cls(
            user_id=uuid4(),
            name=name,
            email=email,
            address_str=address.model_dump_json(),
        )
        await user.set_pwd(plain_pwd)
        return user

    @property
    def id(self) -> UserID:
        return str(self.user_id)

    @property
    def name_prop(self) -> str:
        return self.name

    @property
    def address(self) -> Address:
        return Address.model_validate_json(self.address_str)

    @address.setter
    def address(self, value: Address):
        self.address_str = value.model_dump_json()
        self._update()

    @property
    def email_prop(self) -> str:
        return self.email

    @email_prop.setter
    def email_prop(self, email_value: str):
        self.email = email_value
        self._update()

    @property
    def hashed_pwd_prop(self) -> Optional[bytes]:
        return self.hashed_pwd

    async def set_pwd(self, plain_pwd: str):
        MinLengthPassword.spark(plain_password=plain_pwd)
        self.hashed_pwd = plain_pwd.encode()
        self._update()

    async def match_pwd(self, plain_pwd: str) -> bool:
        return False

    def _update(self):
        from datetime import datetime

        self.updated_at_dt = datetime.now()
