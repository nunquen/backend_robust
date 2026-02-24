import os
import logging
from typing import Type, TypeVar

import asyncio
from fastapi import FastAPI

from src.app.container import MainContainer
from src.app.utils import Singleton
from src.module.providers import UseCaseProvider

logger = logging.getLogger(__name__)


class Application(metaclass=Singleton):

    container: MainContainer

    @classmethod
    def remove_instance(cls):
        Singleton.remove_instance(cls)

    def __init__(self, config=None, config_path=None):
        if config is None:
            config = {}

        if config_path is None:
            config_path = os.environ.get("APP_CONFIGURATION_FILE", default="./config/development.yaml")

        self.container = MainContainer()
        self.container.config.from_yaml(config_path, required=True)
        self.container.config.from_dict(config)

        if self.container.config.debug():
            self.container.check_dependencies()

        self._init_langsmith()

    def _init_langsmith(self):
        """Initialize LangSmith tracing if configured."""
        try:
            if hasattr(self.container, 'langsmith_manager'):
                langsmith_manager = self.container.langsmith_manager()
                if langsmith_manager.is_enabled():
                    langsmith_manager.setup_environment()
                    logger.info("LangSmith environment variables configured")
        except Exception as e:
            logger.error(f"Failed to initialize LangSmith: {e}", exc_info=True)

    async def init(self):
        await self.container.init_resources()

    async def shutdown(self):
        await self.container.shutdown_resources()

    def init_sync(self):
        """Synchronous initialization for tests."""
        if not hasattr(self, "_sync_loop") or self._sync_loop is None:
            self._sync_loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._sync_loop)

        self.container.init_resources()
        # Flush async resource initialization
        self._sync_loop.run_until_complete(asyncio.sleep(0))

    def shutdown_sync(self):
        """Synchronous shutdown for tests."""
        if hasattr(self, "_sync_loop") and self._sync_loop is not None:
            self.container.shutdown_resources()
            self._sync_loop.run_until_complete(asyncio.sleep(0))
            self._sync_loop.close()
            self._sync_loop = None
            asyncio.set_event_loop(None)
        else:
            self.container.shutdown_resources()

    def fastapi(self, lifespan=None) -> FastAPI:
        return self.container.fastapi(lifespan=lifespan)

    def find_use_case(self, uc_type: Type["UseCaseT"]) -> "UseCaseT":
        providers = list(self.container.traverse(types=[UseCaseProvider]))

        for provider in providers:
            if provider.cls == uc_type:
                return provider()

        raise KeyError(f"No UseCase found for {uc_type}")


UseCaseT = TypeVar("UseCaseT")
