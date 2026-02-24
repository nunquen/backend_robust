from pydantic import ConfigDict, BaseModel, Field


class SentryConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    dns: str = Field(None)
    traces_sample_rate: float = 0.5
    profiles_sample_rate: float = 1.0
