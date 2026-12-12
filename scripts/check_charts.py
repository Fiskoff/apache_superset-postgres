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
    charts = service.get_charts(dashboard["id"])

    for chart in charts:
        logger.info("Чарт: id=%s, название=%r",
                    chart["id"], chart["slice_name"])


if __name__ == "__main__":
    main()