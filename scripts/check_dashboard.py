import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import settings, setup_logging
from services.dashboard_service import DashboardService
from services.superset_client import SupersetClient

logger = logging.getLogger(__name__)


def main() -> None:
    setup_logging()
    client = SupersetClient(settings.superset)
    client.login()

    service = DashboardService(client)
    dashboard = service.get_dashboard(1)
    logger.info("Объект дашборда получен: id=%s, title=%r, published=%s",
                dashboard.get("id"),
                dashboard.get("dashboard_title"),
                dashboard.get("published"))


if __name__ == "__main__":
    main()