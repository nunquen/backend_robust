import os

import pytest

from src.app.application import Application


@pytest.fixture(scope="function")
def application():

    config = {}

    config_file = os.getenv("APP_CONFIGURATION_FILE", "./config/functional-test.yaml")

    app = Application(config, config_file)
    app.init_sync()

    yield app

    app.shutdown_sync()
    Application.remove_instance()
