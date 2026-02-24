from dataclasses import dataclass, field
from typing import Final

from src.module.common.domain.rules import Rule, RuleError


class InvalidLengthRuleError(RuleError):
    pass


@dataclass(frozen=True)
class MinLengthPassword(Rule):

    MIN_LENGTH: Final[int] = field(default=8, init=False)

    plain_password: str

    def __call__(self):
        if len(self.plain_password) < self.MIN_LENGTH:
            raise InvalidLengthRuleError(f'Password must be at least {self.MIN_LENGTH} characters long.')
