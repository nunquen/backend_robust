"""
Tortoise ORM models registry.

Import all domain models so Tortoise can discover them.
"""

from src.module.example.domain.user.user import User
from src.module.item.domain.item import Item

__all__ = [
    'User',
    'Item',
]
