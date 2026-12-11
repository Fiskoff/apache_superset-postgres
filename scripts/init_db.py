import logging
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import settings, setup_logging

logger = logging.getLogger(__name__)

SQL_FILE = settings.base_dir / "scripts-sql" / "demo_data.sql"


def main() -> None:
    setup_logging()
    logger.info("Заливаю %s в контейнер %s", SQL_FILE.name, settings.db.container)

    sql = SQL_FILE.read_text(encoding="utf-8")
    cmd = [
        "docker",
        "exec",
        "-i",
        settings.db.container,
        "psql",
        "-U",
        settings.db.user,
        "-d",
        settings.db.maintenance_db,
        "-v",
        "ON_ERROR_STOP=1",
    ]
    result = subprocess.run(cmd, input=sql.encode("utf-8"), capture_output=True)

    for line in result.stdout.decode("utf-8", errors="replace").splitlines():
        logger.info("psql: %s", line)
    if result.returncode != 0:
        for line in result.stderr.decode("utf-8", errors="replace").splitlines():
            logger.error("psql: %s", line)
        raise SystemExit(1)

    logger.info("Готово: демо-данные залиты.")


if __name__ == "__main__":
    main()
