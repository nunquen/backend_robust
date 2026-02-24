from typing import Callable

import sentry_sdk

from src.config.app import AppConfig
from src.config.sentry import SentryConfig


def sentry_init(config_factory: Callable[[], SentryConfig], app_config: AppConfig):

    if app_config.contains_profile('sentry'):
        config = config_factory()

        sentry_sdk.init(
            dsn=config.dns,
            traces_sample_rate=config.traces_sample_rate,
            profiles_sample_rate=config.profiles_sample_rate,
        )

    yield
