import os
import logging
from typing import Optional
from pydantic import BaseModel, ConfigDict

logger = logging.getLogger(__name__)


class LangSmithSettings(BaseModel):
    """LangSmith configuration settings."""

    model_config = ConfigDict(frozen=True)

    api_key: Optional[str] = None
    api_url: str = ""
    project: Optional[str] = None
    tracing_enabled: bool = True
    tracing_sample_rate: float = 1.0
    tracing_tags: list[str] = []
    prompt_key: Optional[str] = None

    @property
    def is_configured(self) -> bool:
        return self.api_key is not None and self.tracing_enabled

    @classmethod
    def from_dict(cls, data: dict | None) -> "LangSmithSettings":
        if data is None:
            data = {}

        if not isinstance(data, dict):
            try:
                data = dict(data)
            except (TypeError, ValueError):
                data = {}

        if os.getenv("LANGSMITH_API_KEY"):
            data["api_key"] = os.getenv("LANGSMITH_API_KEY")
            logger.info("Overrode api_key from LANGSMITH_API_KEY environment variable")

        return cls(**data)
