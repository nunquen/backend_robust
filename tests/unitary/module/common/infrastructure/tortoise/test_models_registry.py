from src.module.common.infrastructure.tortoise import models


def test_models_registry_exports():
    assert "User" in models.__all__
    assert "Item" in models.__all__
