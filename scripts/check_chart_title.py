import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import settings, setup_logging
from services.chart_service import ChartService
from services.dashboard_service import DashboardService
from services.superset_client import SupersetClient

logger = logging.getLogger(__name__)


def main() -> None:
    setup_logging()
    client = SupersetClient(settings.superset)
    client.login()

    dashboards = DashboardService(client)
    charts_service = ChartService(client)

    dashboard = dashboards.get_dashboard(1)
    charts = dashboards.get_charts(dashboard["id"])
    if not charts:
        raise SystemExit("У дашборда нет чартов, переименовывать нечего")

    chart = charts[0]
    old_title = chart["slice_name"]
    new_title = f"{old_title} [test]"
    logger.info("Переименовываю чарт id=%s: %r -> %r",
                chart["id"], old_title, new_title)
    updated = charts_service.update_title(chart["id"], new_title)
    logger.info("Подтверждение от сервера: название=%r",
                updated.get("slice_name"))


if __name__ == "__main__":
    main()