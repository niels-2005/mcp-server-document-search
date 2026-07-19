"""Validated runtime configuration for the MCP server."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

DEFAULT_ALLOWED_HOSTS = ("127.0.0.1", "localhost")


@dataclass(frozen=True)
class ServerSettings:
    """Configuration required to run the HTTP MCP service."""

    host: str
    port: int
    auth_token: str
    chroma_directory: Path
    openai_api_key: str
    cache_directory: Path
    log_directory: Path
    allowed_hosts: tuple[str, ...] = DEFAULT_ALLOWED_HOSTS


def load_settings() -> ServerSettings:
    """Load and validate environment-backed server configuration."""
    load_dotenv()
    auth_token = _required_value("MCP_AUTH_TOKEN")
    openai_api_key = _required_value("OPENAI_API_KEY")

    return ServerSettings(
        host=os.getenv("MCP_HOST", "127.0.0.1"),
        port=_integer_value("MCP_PORT", 8000, minimum=1, maximum=65_535),
        auth_token=auth_token,
        chroma_directory=Path(os.getenv("MCP_CHROMA_DIR", ".data/mcp-server/chroma")),
        openai_api_key=openai_api_key,
        cache_directory=Path(os.getenv("MCP_CACHE_DIR", ".cache/mcp-server")),
        log_directory=Path(os.getenv("MCP_LOG_DIR", "logs")),
        allowed_hosts=_host_values(),
    )


def _required_value(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} ist nicht gesetzt.")
    return value


def _integer_value(name: str, default: int, *, minimum: int, maximum: int) -> int:
    raw_value = os.getenv(name, str(default))
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise RuntimeError(f"{name} muss eine ganze Zahl sein.") from exc
    if not minimum <= value <= maximum:
        raise RuntimeError(f"{name} muss zwischen {minimum} und {maximum} liegen.")
    return value


def _host_values() -> tuple[str, ...]:
    """Load the Host headers FastMCP accepts for HTTP MCP requests."""
    raw_value = os.getenv("MCP_ALLOWED_HOSTS")
    if raw_value is None:
        return DEFAULT_ALLOWED_HOSTS

    hosts = tuple(host.strip() for host in raw_value.split(",") if host.strip())
    if not hosts:
        raise RuntimeError("MCP_ALLOWED_HOSTS muss mindestens einen Host enthalten.")
    return hosts
