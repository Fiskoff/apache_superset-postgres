import logging

from services.superset_client import SupersetAPIError, SupersetClient

logger = logging.getLogger(__name__)


class DashboardService:
    def __init__(self, client: SupersetClient) -> None:
        self._client = client

    def get_dashboard(self, dashboard_id: int) -> dict:
        """GET /api/v1/dashboard/{id}."""
        data = self._client._request("GET", f"/api/v1/dashboard/{dashboard_id}")
        result = data.get("result")
        if not result:
            raise SupersetAPIError(f"Пустой result для дашборда {dashboard_id}")
        logger.info("Получен дашборд id=%s, title=%r",
                    dashboard_id, result.get("dashboard_title"))
        return result

    def get_charts(self, dashboard_id: int) -> list[dict]:
        """GET /api/v1/dashboard/{id}/charts.

        """
        data = self._client._request(
            "GET", f"/api/v1/dashboard/{dashboard_id}/charts"
        )
        charts = [
            {"id": chart.get("id"), "slice_name": chart.get("slice_name")}
            for chart in data.get("result", [])
        ]
        logger.info("У дашборда id=%s найдено чартов: %d",
                    dashboard_id, len(charts))
        return charts