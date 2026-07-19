"""Structured, rotating file logging for server operations and quality review."""

from __future__ import annotations

import json
import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path
from typing import Any

from fastmcp.utilities.logging import get_logger

LOG_RETENTION_DAYS = 30


class JsonLineFormatter(logging.Formatter):
    """Format standard logging records as one JSON object per line."""

    def format(self, record: logging.LogRecord) -> str:
        """Preserve structured FastMCP messages and enrich ordinary messages."""
        message = record.getMessage()
        payload: Any
        try:
            payload = json.loads(message)
        except json.JSONDecodeError:
            payload = {"message": message}

        if not isinstance(payload, dict):
            payload = {"message": message}
        payload.setdefault("timestamp", self.formatTime(record, self.datefmt))
        payload.setdefault("level", record.levelname)
        payload.setdefault("logger", record.name)
        return json.dumps(payload, ensure_ascii=False, sort_keys=True)


class SecureTimedRotatingFileHandler(TimedRotatingFileHandler):
    """Daily file handler that makes active log files service-user readable only."""

    is_mcp_server_file_handler = True

    def _open(self) -> Any:
        stream = super()._open()
        Path(self.baseFilename).chmod(0o600)
        return stream


def configure_logging(log_directory: Path) -> tuple[logging.Logger, logging.Logger]:
    """Configure FastMCP operations and sensitive quality loggers.

    Args:
        log_directory: Directory holding persistent JSONL log files.

    Returns:
        The FastMCP operations logger and the dedicated quality logger.
    """
    log_directory.mkdir(parents=True, exist_ok=True)
    log_directory.chmod(0o700)

    operations_handler = _daily_handler(log_directory / "server.jsonl")
    quality_handler = _daily_handler(log_directory / "quality.jsonl")

    fastmcp_logger = logging.getLogger("fastmcp")
    _replace_file_handlers(fastmcp_logger, operations_handler)
    fastmcp_logger.setLevel(logging.INFO)
    operations_logger = get_logger("mcp_server.operations")

    quality_logger = logging.getLogger("mcp_server.quality")
    _replace_file_handlers(quality_logger, quality_handler)
    quality_logger.setLevel(logging.INFO)
    quality_logger.propagate = False

    for logger_name in ("uvicorn.access", "uvicorn.error"):
        _replace_file_handlers(logging.getLogger(logger_name), operations_handler)

    return operations_logger, quality_logger


def _daily_handler(path: Path) -> SecureTimedRotatingFileHandler:
    handler = SecureTimedRotatingFileHandler(
        path,
        when="midnight",
        interval=1,
        backupCount=LOG_RETENTION_DAYS - 1,
        encoding="utf-8",
        utc=True,
    )
    handler.setFormatter(JsonLineFormatter())
    return handler


def _replace_file_handlers(
    logger: logging.Logger, handler: SecureTimedRotatingFileHandler
) -> None:
    for existing_handler in logger.handlers[:]:
        if isinstance(existing_handler, SecureTimedRotatingFileHandler):
            logger.removeHandler(existing_handler)
            existing_handler.close()
    logger.addHandler(handler)
