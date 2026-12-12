import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import settings, setup_logging
from services.superset_client import SupersetClient

logger = logging.getLogger(__name__)


def main() -> None:
    setup_logging()
    client = SupersetClient(settings.superset)
    client.login()
    logger.info("Проверка пройдена: токен получен")


if __name__ == "__main__":
    main()