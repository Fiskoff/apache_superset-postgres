import logging

from services.superset_client import SupersetAPIError, SupersetClient

logger = logging.getLogger(__name__)


class ChartService:
    def __init__(self, client: SupersetClient) -> None:
        self._client = client

    def update_title(self, chart_id: int, new_title: str) -> dict:
        data = self._client._request(
            "PUT",
            f"/api/v1/chart/{chart_id}",
            json={"slice_name": new_title},
        )
        result = data.get("result")
        if not result:
            raise SupersetAPIError(f"Пустой result для чарта {chart_id}")
        logger.info("Чарт id=%s переименован в %r",
                    chart_id, result.get("slice_name"))
        return result