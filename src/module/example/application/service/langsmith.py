import os
import logging
from typing import Optional

from langsmith import Client
from langchain_core.tracers.langchain import LangChainTracer

from src.config.langsmith import LangSmithSettings

logger = logging.getLogger(__name__)


class LangSmithManager:
    """Manages LangSmith integration and tracing."""

    def __init__(self, settings: Optional[LangSmithSettings]):
        self.settings = settings
        self.api_key = settings.api_key if settings else ""
        self.api_url = settings.api_url if settings else ""
        self.project = settings.project if settings else ""
        self.tracing_enabled = settings.tracing_enabled if settings else False
        self.tracing_sample_rate = settings.tracing_sample_rate if settings else 1.0
        self.tracing_tags = settings.tracing_tags if settings else []
        self.prompt_key = settings.prompt_key if settings else None

        self.is_configured = self.api_key != "" and self.api_url != "" and self.project != ""

        self._client: Optional[Client] = None
        self._tracer: Optional[LangChainTracer] = None

    def _validate_settings(self) -> bool:
        return self.is_configured

    @property
    def client(self) -> Optional[Client]:
        if not self._validate_settings():
            return None

        if self._client is None:
            self._client = Client(
                api_key=self.api_key,
                api_url=self.api_url,
            )
        return self._client

    @property
    def tracer(self) -> Optional[LangChainTracer]:
        if not self._validate_settings():
            return None

        if self._tracer is None:
            self._tracer = LangChainTracer(
                project_name=self.project,
                client=self.client,
                tags=self.tracing_tags,
            )
        return self._tracer

    def setup_environment(self) -> None:
        if not self._validate_settings():
            logger.warning("LangSmith is not properly configured. Skipping environment setup.")
            return

        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_ENDPOINT"] = self.api_url
        os.environ["LANGCHAIN_PROJECT"] = self.project or "default"

        if self.tracing_sample_rate < 1.0:
            os.environ["LANGCHAIN_SAMPLE_RATE"] = str(self.tracing_sample_rate)

    def is_enabled(self) -> bool:
        return self._validate_settings() and self.tracing_enabled
