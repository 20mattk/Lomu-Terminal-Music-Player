import logging
from logging.handlers import RotatingFileHandler
from lomu.config.settings_config import LOG_DIR, LOG_FILE


LOG_FORMAT: str = (
    "%(asctime)s.%(msecs)03d "
    "(level=%(levelname)s) "
    "(module=%(module)s) "
    "%(message)s"
)
DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"


def setup_logging() -> None:
    logger = logging.getLogger("lomu")

    if logger.handlers:
        return

    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    file_handler = RotatingFileHandler(LOG_FILE, backupCount=2, delay=True)
    if LOG_FILE.exists() and LOG_FILE.stat().st_size > 0:
        file_handler.doRollover()

    file_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

    logger.addHandler(file_handler)
