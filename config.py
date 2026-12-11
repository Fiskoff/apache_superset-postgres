import logging.config
import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:

    def load_dotenv(*args, **kwargs):
        return False


load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


@dataclass(frozen=True)
class SupersetSettings:
    url: str = os.environ.get("SUPERSET_URL", "http://localhost:8088")
    user: str = os.environ.get("SUPERSET_USER", "admin")
    password: str = os.environ.get("SUPERSET_PASSWORD", "admin")
    timeout: int = int(os.environ.get("SUPERSET_TIMEOUT", "30"))

    db_name: str = "coal_demo"
    db_uri: str = "postgresql+psycopg2://superset:superset@db:5432/coal_demo"
    dataset_table: str = "truck_models_facts_and_plans"
    dashboard_title: str = "Эффективность (demo)"


@dataclass(frozen=True)
class DbSettings:
    container: str = "superset_postgres"
    user: str = "superset"
    maintenance_db: str = "superset"


@dataclass(frozen=True)
class LogSettings:
    level: str = os.environ.get("LOG_LEVEL", "DEBUG")
    file: Path = BASE_DIR / "logs" / "app.log"
    max_bytes: int = 10 * 1024 * 1024
    backup_count: int = 5


@dataclass(frozen=True)
class Settings:
    superset: SupersetSettings = SupersetSettings()
    db: DbSettings = DbSettings()
    log: LogSettings = LogSettings()
    base_dir: Path = BASE_DIR


settings = Settings()


def setup_logging() -> None:
    cfg = settings.log
    cfg.file.parent.mkdir(parents=True, exist_ok=True)

    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
                    "datefmt": "%Y-%m-%d %H:%M:%S",
                },
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                    "level": cfg.level,
                    "stream": "ext://sys.stdout",
                },
                "file": {
                    "class": "logging.handlers.RotatingFileHandler",
                    "formatter": "default",
                    "level": cfg.level,
                    "filename": str(cfg.file),
                    "maxBytes": cfg.max_bytes,
                    "backupCount": cfg.backup_count,
                    "encoding": "utf-8",
                },
            },
            "root": {
                "level": cfg.level,
                "handlers": ["console", "file"],
            },
        }
    )


LOG_LEVEL = "DEBUG"
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": LOG_FORMAT,
            "datefmt": "%Y-%m-%d %H:%M:%S",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "default",
            "level": "DEBUG",
            "stream": "ext://sys.stdout",
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "formatter": "default",
            "level": "DEBUG",
            "filename": "/app/logs/superset.log",
            "maxBytes": 10 * 1024 * 1024,
            "backupCount": 5,
            "encoding": "utf-8",
        },
    },
    "root": {
        "level": "INFO",
        "handlers": ["console", "file"],
    },
    "loggers": {
        "superset": {
            "level": "DEBUG",
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "sqlalchemy.engine": {
            "level": "INFO",
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "werkzeug": {
            "level": "INFO",
            "handlers": ["console", "file"],
            "propagate": False,
        },
        "urllib3": {"level": "WARNING"},
        "alembic": {"level": "INFO"},
    },
}
