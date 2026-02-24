import os
from typing import Dict, Any

from pydantic import ConfigDict, BaseModel


class TortoiseDatabaseConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    @classmethod
    def from_dict(cls, data: dict) -> "TortoiseDatabaseConfig":
        if data is None:
            data = {}

        if os.getenv('POSTGRES_HOST'):
            host = os.getenv('POSTGRES_HOST')
            port = os.getenv('POSTGRES_DB_PORT', '5432')
            user = os.getenv('POSTGRES_USER', 'app_user')
            password = os.getenv('POSTGRES_PASSWORD', 'app_password')
            db = os.getenv('POSTGRES_DB', 'app')
            url = f"postgres://{user}:{password}@{host}:{port}/{db}"
            data = {**data, 'url': url}
        elif 'url' not in data:
            data['url'] = 'postgres://app_user:app_password@localhost:5432/app'

        return cls(**data)

    url: str
    pool_size: int = 10
    max_overflow: int = 5
    enable_echo: bool = False
    enabled: bool = True

    def to_tortoise_config(self) -> Dict[str, Any]:
        return {
            'connections': {
                'default': {
                    'engine': 'tortoise.backends.asyncpg',
                    'credentials': {
                        'host': self._extract_host(),
                        'port': self._extract_port(),
                        'user': self._extract_user(),
                        'password': self._extract_password(),
                        'database': self._extract_database(),
                    },
                    'pool_size': self.pool_size,
                    'max_overflow': self.max_overflow,
                }
            },
            'apps': {
                'models': {
                    'models': ['src.module.common.infrastructure.tortoise.models'],
                    'default_connection': 'default',
                }
            },
            'use_tz': True,
            'timezone': 'UTC',
        }

    def _extract_host(self) -> str:
        if '://' in self.url:
            url_part = self.url.split('://')[1]
            if '@' in url_part:
                host_part = url_part.split('@')[1]
                if ':' in host_part:
                    return host_part.split(':')[0]
                if '/' in host_part:
                    return host_part.split('/')[0]
        return 'localhost'

    def _extract_port(self) -> int:
        if '://' in self.url:
            url_part = self.url.split('://')[1]
            if '@' in url_part:
                host_part = url_part.split('@')[1]
                if ':' in host_part and '/' in host_part:
                    port_str = host_part.split(':')[1].split('/')[0]
                    return int(port_str)
        return 5432

    def _extract_user(self) -> str:
        if '://' in self.url:
            url_part = self.url.split('://')[1]
            if '@' in url_part:
                user_part = url_part.split('@')[0]
                if ':' in user_part:
                    return user_part.split(':')[0]
                return user_part
        return 'app_user'

    def _extract_password(self) -> str:
        if '://' in self.url:
            url_part = self.url.split('://')[1]
            if '@' in url_part:
                user_part = url_part.split('@')[0]
                if ':' in user_part:
                    return user_part.split(':')[1]
        return 'app_password'

    def _extract_database(self) -> str:
        if '://' in self.url:
            url_part = self.url.split('://')[1]
            if '/' in url_part:
                return url_part.split('/')[-1]
        return 'app'


TORTOISE_ORM = {
    'connections': {
        'default': {
            'engine': 'tortoise.backends.asyncpg',
            'credentials': {
                'host': os.getenv('POSTGRES_HOST', 'localhost'),
                'port': int(os.getenv('POSTGRES_DB_PORT', '5432')),
                'user': os.getenv('POSTGRES_USER', 'app_user'),
                'password': os.getenv('POSTGRES_PASSWORD', 'app_password'),
                'database': os.getenv('POSTGRES_DB', 'app'),
            },
        }
    },
    'apps': {
        'models': {
            'models': ['src.module.common.infrastructure.tortoise.models', 'aerich.models'],
            'default_connection': 'default',
        }
    },
    'use_tz': True,
    'timezone': 'UTC',
}
