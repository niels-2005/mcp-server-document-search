"""Internal company-document MCP server."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from typing import Any, cast

import uvicorn
from dotenv import load_dotenv
from fastmcp import Context, FastMCP
from fastmcp.server.auth import StaticTokenVerifier
from fastmcp.server.lifespan import lifespan
from fastmcp.server.middleware.caching import (
    CallToolSettings,
    ResponseCachingMiddleware,
)
from fastmcp.server.middleware.error_handling import ErrorHandlingMiddleware
from fastmcp.server.middleware.logging import StructuredLoggingMiddleware
from fastmcp.server.middleware.rate_limiting import RateLimitingMiddleware
from fastmcp.server.middleware.response_limiting import ResponseLimitingMiddleware
from fastmcp.server.middleware.timing import DetailedTimingMiddleware
from fastmcp.utilities.logging import get_logger
from starlette.requests import Request
from starlette.responses import JSONResponse

from .cache import create_cache_store
from .chroma import DocumentSearchService, get_chroma_client, get_embedding_function
from .logging_config import configure_logging
from .middleware import AuditMiddleware
from .settings import ServerSettings, load_settings

CACHE_TTL_SECONDS = 24 * 60 * 60


@dataclass(frozen=True)
class HttpServerConfig:
    """Legacy HTTP listener configuration used by the public helper."""

    host: str
    port: int
    auth_token: str


def get_http_server_config() -> HttpServerConfig:
    """Load HTTP configuration while preserving the public compatibility helper."""
    load_dotenv()
    auth_token = os.getenv("MCP_AUTH_TOKEN")
    if not auth_token:
        raise RuntimeError("MCP_AUTH_TOKEN ist nicht gesetzt.")
    try:
        port = int(os.getenv("MCP_PORT", "8000"))
    except ValueError as exc:
        raise RuntimeError("MCP_PORT muss eine ganze Zahl sein.") from exc
    return HttpServerConfig(
        host=os.getenv("MCP_HOST", "127.0.0.1"),
        port=port,
        auth_token=auth_token,
    )


class ReadinessProbe:
    """Provide the current Chroma readiness state to ASGI health handlers."""

    def __init__(self, client_factory: Callable[[], Any]) -> None:
        self._client_factory = client_factory
        self._client: Any | None = None

    async def is_ready(self) -> bool:
        """Return whether Chroma currently answers heartbeat requests."""
        try:
            await asyncio.to_thread(self._heartbeat)
        except OSError:
            self._client = None
            return False
        return True

    def client(self) -> Any:
        """Return the successfully checked Chroma client."""
        if self._client is None:
            raise RuntimeError("Chroma-Client wurde noch nicht initialisiert.")
        return self._client

    def _heartbeat(self) -> None:
        if self._client is None:
            self._client = self._client_factory()
        self._client.heartbeat()


def _client_identifier(context: Any) -> str:
    """Use the source IP for the internal-network rate-limit bucket."""
    request_context = context.fastmcp_context
    if request_context is None or not request_context.request_context:
        return "unknown"
    request = request_context.request_context.request
    if request is None or request.client is None:
        return "unknown"
    return request.client.host


def create_mcp(
    settings: ServerSettings, quality_logger: Any
) -> tuple[FastMCP, ReadinessProbe]:
    """Build a configured MCP server and its local Chroma readiness probe."""
    readiness = ReadinessProbe(
        lambda: get_chroma_client(path=settings.chroma_directory)
    )

    @lifespan
    async def server_lifespan(_: FastMCP) -> AsyncIterator[dict[str, object]]:
        if not await readiness.is_ready():
            raise RuntimeError("Chroma-Datenverzeichnis ist nicht verfügbar.")
        yield {
            "search_service": DocumentSearchService(
                client=readiness.client(),
                embedding_function=get_embedding_function(
                    api_key=settings.openai_api_key
                ),
            )
        }

    mcp = FastMCP("Company Documents Server", lifespan=server_lifespan)
    mcp.auth = StaticTokenVerifier(
        tokens={
            settings.auth_token: {
                "sub": "internal-company-client",
                "client_id": "internal-company-client",
            }
        }
    )
    mcp.add_middleware(ErrorHandlingMiddleware(transform_errors=True))
    mcp.add_middleware(
        RateLimitingMiddleware(
            max_requests_per_second=10.0,
            burst_capacity=20,
            get_client_id=_client_identifier,
        )
    )
    mcp.add_middleware(
        ResponseCachingMiddleware(
            cache_storage=create_cache_store(settings.cache_directory),
            call_tool_settings=CallToolSettings(
                ttl=CACHE_TTL_SECONDS,
                included_tools=["search_company_document"],
            ),
        )
    )
    mcp.add_middleware(ResponseLimitingMiddleware(max_size=100_000))
    mcp.add_middleware(DetailedTimingMiddleware())
    mcp.add_middleware(
        StructuredLoggingMiddleware(
            logger=get_logger("mcp_server.operations"), include_payloads=False
        )
    )
    mcp.add_middleware(AuditMiddleware(quality_logger))

    @mcp.tool(annotations={"readOnlyHint": True})
    async def search_company_document(query: str, ctx: Context) -> str:
        """Find the best matching internal company-document answer for a question."""
        service = cast(DocumentSearchService, ctx.lifespan_context["search_service"])
        return await service.search(query)

    return mcp, readiness


def create_app(settings: ServerSettings | None = None) -> Any:
    """Create the ASGI application with MCP and unauthenticated health routes."""
    resolved_settings = settings or load_settings()
    _, quality_logger = configure_logging(resolved_settings.log_directory)
    mcp, readiness = create_mcp(resolved_settings, quality_logger)
    app = mcp.http_app(path="/mcp", allowed_hosts=list(resolved_settings.allowed_hosts))

    async def healthz(_: Request) -> JSONResponse:
        return JSONResponse({"status": "ok"})

    async def readyz(_: Request) -> JSONResponse:
        if await readiness.is_ready():
            return JSONResponse({"status": "ready"})
        return JSONResponse({"status": "not_ready"}, status_code=503)

    app.add_route("/healthz", healthz, methods=["GET"])
    app.add_route("/readyz", readyz, methods=["GET"])
    return app


def main() -> None:
    """Run the internal HTTP MCP service."""
    settings = load_settings()
    uvicorn.run(create_app(settings), host=settings.host, port=settings.port)
