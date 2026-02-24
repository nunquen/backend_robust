from src.module.example.domain.user.repository import UserRepository
from src.module.example.domain.user.user import UserID, User


class InMemoryUserRepository(UserRepository):

    cache: dict[UserID, User]

    def __init__(self):
        self.cache = {}

    def create(self, user: User) -> User:
        self.cache[user.id] = user
        return self.cache[user.id]

    def update_password(self, user: User):
        self.cache[user.id] = user

    def find_by_id(self, user_id: UserID) -> User:
        return self.cache[user_id]
