import sys
from loguru import logger
from app.core.config import settings


def setup_logging() -> None:
    logger.remove()
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )
    logger.add(sys.stderr, format=log_format, level="DEBUG" if settings.DEBUG else "INFO", colorize=True)
    logger.add(
        "logs/nutrition_api_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="30 days",
        compression="zip",
        format=log_format,
        level="INFO",
        encoding="utf-8",
    )
    logger.info(f"✅ Logging initialized | app={settings.APP_NAME} | debug={settings.DEBUG}")
