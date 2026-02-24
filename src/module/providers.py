from dependency_injector import providers


class ApplicationScoped(providers.Singleton):
    pass


class RequestScoped(providers.ContextLocalSingleton):
    pass


class RouteProvider(ApplicationScoped):
    pass


class SubscriberProvider(ApplicationScoped):
    pass


class UseCaseProvider(providers.Factory):
    pass


class RepositoryProvider(providers.Factory):
    pass


class ServiceProvider(providers.Factory):
    pass
