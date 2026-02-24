from abc import abstractmethod

from src.module.common.domain.repository import Repository
from src.module.example.domain.user.user import UserID, User


class UserRepository(Repository):

    @abstractmethod
    def create(self, user: User) -> User: ...

    @abstractmethod
    def update_password(self, user: User): ...

    @abstractmethod
    def find_by_id(self, user_id: UserID) -> User: ...
