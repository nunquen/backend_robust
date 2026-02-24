from dependency_injector import providers
from dependency_injector.containers import DeclarativeContainer

from src.app.fast_api import build_fastapi, build_router
from src.app.logger import configure_logger
from src.app.sentry import sentry_init
from src.app.utils import find_providers
from src.config.app import AppConfig
from src.config.sentry import SentryConfig
from src.module.container import ModuleContainer
from src.module.providers import RouteProvider, ApplicationScoped


class _SentryContainer(DeclarativeContainer):
    config = providers.Configuration()
    app_config = providers.Dependency(AppConfig)

    sentry_config = providers.Factory(SentryConfig, dns=config.dns)

    sentry = providers.Resource(
        sentry_init,
        config_factory=sentry_config.provider,
        app_config=app_config,
    )


class MainContainer(DeclarativeContainer):
    config = providers.Configuration()

    __self__ = providers.Self()

    logger = providers.Resource(
        configure_logger,
        log_level=config.log_level,
    )

    app_config = ApplicationScoped(
        AppConfig,
        name=config.name,
        profiles=config.profiles,
        debug=config.debug,
    )

    sentry_container = providers.Container(
        _SentryContainer,
        config=config.sentry,
        app_config=app_config,
    )

    module_container = providers.Container(
        ModuleContainer,
        config=config.module,
    )

    # Expose LangSmith manager at top level for easy access
    langsmith_manager = module_container.example_container.langsmith_manager

    fastapi = ApplicationScoped(
        build_fastapi,
        router=providers.Factory(
            build_router,
            providers.Factory(find_providers, __self__, RouteProvider),
        ),
        app_config=app_config,
    )
