from src.module.common.infrastructure.tortoise.config import TortoiseDatabaseConfig


def test_from_dict_defaults(monkeypatch):
    monkeypatch.delenv("POSTGRES_HOST", raising=False)
    monkeypatch.delenv("POSTGRES_DB_PORT", raising=False)
    monkeypatch.delenv("POSTGRES_USER", raising=False)
    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)
    monkeypatch.delenv("POSTGRES_DB", raising=False)

    config = TortoiseDatabaseConfig.from_dict({})

    assert config.url == "postgres://app_user:app_password@localhost:5432/app"
    assert config.enabled is True


def test_from_dict_env_override(monkeypatch):
    monkeypatch.setenv("POSTGRES_HOST", "db.internal")
    monkeypatch.setenv("POSTGRES_DB_PORT", "5433")
    monkeypatch.setenv("POSTGRES_USER", "test_user")
    monkeypatch.setenv("POSTGRES_PASSWORD", "test_password")
    monkeypatch.setenv("POSTGRES_DB", "test_db")

    config = TortoiseDatabaseConfig.from_dict({"enabled": False})

    assert config.url == "postgres://test_user:test_password@db.internal:5433/test_db"
    assert config.enabled is False


def test_url_extractors():
    config = TortoiseDatabaseConfig(
        url="postgres://user:pass@host.example:5440/dbname",
        pool_size=2,
        max_overflow=1,
        enable_echo=False,
        enabled=True,
    )

    assert config._extract_host() == "host.example"
    assert config._extract_port() == 5440
    assert config._extract_user() == "user"
    assert config._extract_password() == "pass"
    assert config._extract_database() == "dbname"


def test_to_tortoise_config_structure():
    config = TortoiseDatabaseConfig(url="postgres://user:pass@host:5432/dbname")
    tortoise_config = config.to_tortoise_config()

    assert tortoise_config["connections"]["default"]["credentials"]["host"] == "host"
    assert tortoise_config["connections"]["default"]["credentials"]["database"] == "dbname"
    assert "src.module.common.infrastructure.tortoise.models" in tortoise_config["apps"]["models"]["models"]
