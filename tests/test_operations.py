from __future__ import annotations

import asyncio
import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastmcp.client import Client
from fastmcp.tools.tool import ToolResult
from mcp.types import LATEST_PROTOCOL_VERSION
from starlette.testclient import TestClient

from mcp_server import ReadinessProbe, create_app, create_mcp
from mcp_server.cache import invalidate_cache
from mcp_server.chroma import DocumentSearchService
from mcp_server.logging_config import (
    LOG_RETENTION_DAYS,
    _daily_handler,
    configure_logging,
)
from mcp_server.middleware import AuditMiddleware
from mcp_server.settings import ServerSettings, load_settings


class HealthyChromaClient:
    def heartbeat(self) -> int:
        return 1


def test_cache_invalidation_removes_persisted_entries(tmp_path: Path) -> None:
    cache_directory = tmp_path / "cache"
    cache_directory.mkdir()
    (cache_directory / "entry.json").write_text("cached", encoding="utf-8")

    invalidate_cache(cache_directory)

    assert not cache_directory.exists()


def test_document_search_retries_transient_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    service = DocumentSearchService(HealthyChromaClient(), object())
    attempts = 0

    async def run_in_thread(*args: object) -> str:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise ConnectionError("temporary")
        return "Antwort"

    async def skip_sleep(_: float) -> None:
        return None

    monkeypatch.setattr("mcp_server.chroma._run_in_thread", run_in_thread)
    monkeypatch.setattr("mcp_server.chroma._sleep", skip_sleep)

    assert asyncio.run(service.search("Frage")) == "Antwort"
    assert attempts == 2


def test_application_exposes_health_endpoints(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def get_healthy_client(**_: object) -> HealthyChromaClient:
        return HealthyChromaClient()

    monkeypatch.setattr("mcp_server.get_chroma_client", get_healthy_client)
    monkeypatch.setattr("mcp_server.get_embedding_function", lambda **_: object())
    settings = ServerSettings(
        host="127.0.0.1",
        port=8000,
        auth_token="test-token",
        chroma_directory=tmp_path / "chroma",
        openai_api_key="test-key",
        cache_directory=tmp_path / "cache",
        log_directory=tmp_path / "logs",
    )

    with TestClient(create_app(settings)) as client:
        assert client.get("/healthz").json() == {"status": "ok"}
        assert client.get("/readyz").json() == {"status": "ready"}


def test_readiness_probe_reports_unavailable_chroma() -> None:
    class UnhealthyChromaClient:
        def heartbeat(self) -> int:
            raise OSError("unavailable")

    readiness = ReadinessProbe(UnhealthyChromaClient)

    assert asyncio.run(readiness.is_ready()) is False


@pytest.mark.parametrize("token", [None, "wrong-token"])
def test_mcp_endpoint_rejects_missing_or_invalid_bearer_token(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, token: str | None
) -> None:
    def get_healthy_client(**_: object) -> HealthyChromaClient:
        return HealthyChromaClient()

    monkeypatch.setattr("mcp_server.get_chroma_client", get_healthy_client)
    monkeypatch.setattr("mcp_server.get_embedding_function", lambda **_: object())
    settings = ServerSettings(
        host="127.0.0.1",
        port=8000,
        auth_token="test-token",
        chroma_directory=tmp_path / "chroma",
        openai_api_key="test-key",
        cache_directory=tmp_path / "cache",
        log_directory=tmp_path / "logs",
        allowed_hosts=("testserver",),
    )
    headers = {} if token is None else {"Authorization": f"Bearer {token}"}

    with TestClient(create_app(settings)) as client:
        response = client.post("/mcp", headers=headers, json={})

    assert response.status_code == 401


def test_mcp_endpoint_accepts_valid_bearer_token(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(
        "mcp_server.get_chroma_client", lambda **_: HealthyChromaClient()
    )
    monkeypatch.setattr("mcp_server.get_embedding_function", lambda **_: object())
    settings = ServerSettings(
        host="127.0.0.1",
        port=8000,
        auth_token="test-token",
        chroma_directory=tmp_path / "chroma",
        openai_api_key="test-key",
        cache_directory=tmp_path / "cache",
        log_directory=tmp_path / "logs",
        allowed_hosts=("testserver",),
    )
    initialize_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": LATEST_PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "pytest", "version": "1.0"},
        },
    }

    with TestClient(create_app(settings)) as client:
        response = client.post(
            "/mcp",
            headers={
                "Accept": "application/json, text/event-stream",
                "Authorization": "Bearer test-token",
            },
            json=initialize_request,
        )

    assert response.status_code == 200


async def test_fastmcp_client_lists_and_calls_document_search_tool(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    async def search(_: object, query: str) -> str:
        assert query == "Wie beantrage ich Urlaub?"
        return "Im HR-Portal."

    monkeypatch.setattr(
        "mcp_server.get_chroma_client", lambda **_: HealthyChromaClient()
    )
    monkeypatch.setattr("mcp_server.get_embedding_function", lambda **_: object())
    monkeypatch.setattr("mcp_server.DocumentSearchService.search", search)
    settings = ServerSettings(
        host="127.0.0.1",
        port=8000,
        auth_token="test-token",
        chroma_directory=tmp_path / "chroma",
        openai_api_key="test-key",
        cache_directory=tmp_path / "cache",
        log_directory=tmp_path / "logs",
    )
    mcp, _ = create_mcp(settings, logging.getLogger("test.quality"))

    async with Client(mcp) as client:
        tools = await client.list_tools()
        result = await client.call_tool(
            "search_company_document", {"query": "Wie beantrage ich Urlaub?"}
        )

    assert [tool.name for tool in tools] == ["search_company_document"]
    assert result.data == "Im HR-Portal."


def test_load_settings_requires_openai_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("mcp_server.settings.load_dotenv", lambda: False)
    monkeypatch.setenv("MCP_AUTH_TOKEN", "test-token")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        load_settings()


def test_load_settings_uses_chroma_directory(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("mcp_server.settings.load_dotenv", lambda: False)
    monkeypatch.setenv("MCP_AUTH_TOKEN", "test-token")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("MCP_CHROMA_DIR", "/var/lib/mcp-server/chroma")

    settings = load_settings()

    assert settings.chroma_directory == Path("/var/lib/mcp-server/chroma")


def test_load_settings_reads_allowed_hosts(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("mcp_server.settings.load_dotenv", lambda: False)
    monkeypatch.setenv("MCP_AUTH_TOKEN", "test-token")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("MCP_ALLOWED_HOSTS", "localhost, 192.168.1.10 ")

    settings = load_settings()

    assert settings.allowed_hosts == ("localhost", "192.168.1.10")


def test_load_settings_rejects_empty_allowed_hosts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("mcp_server.settings.load_dotenv", lambda: False)
    monkeypatch.setenv("MCP_AUTH_TOKEN", "test-token")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("MCP_ALLOWED_HOSTS", " , ")

    with pytest.raises(RuntimeError, match="MCP_ALLOWED_HOSTS"):
        load_settings()


def test_configure_logging_writes_separate_jsonl_files(tmp_path: Path) -> None:
    operations_logger, quality_logger = configure_logging(tmp_path)
    operations_logger.info('{"event": "operation"}')
    quality_logger.info('{"event": "quality", "query": "Frage"}')

    operation_record = json.loads((tmp_path / "server.jsonl").read_text())
    quality_record = json.loads((tmp_path / "quality.jsonl").read_text())

    assert operation_record["event"] == "operation"
    assert "query" not in operation_record
    assert quality_record["query"] == "Frage"


def test_daily_log_handler_keeps_thirty_calendar_days(tmp_path: Path) -> None:
    handler = _daily_handler(tmp_path / "server.jsonl")

    assert handler.backupCount == LOG_RETENTION_DAYS - 1
    handler.close()


def test_audit_middleware_logs_query_and_answer(tmp_path: Path) -> None:
    _, quality_logger = configure_logging(tmp_path)
    middleware = AuditMiddleware(quality_logger)
    context = SimpleNamespace(
        message=SimpleNamespace(
            name="search_company_document", arguments={"query": "Frage"}
        ),
        timestamp=datetime.now(UTC),
        fastmcp_context=None,
    )

    async def return_answer(_: object) -> ToolResult:
        return ToolResult(content="Antwort")

    asyncio.run(middleware.on_call_tool(context, return_answer))

    record = json.loads((tmp_path / "quality.jsonl").read_text())
    assert record["query"] == "Frage"
    assert record["answer"] == "Antwort"
    assert record["status"] == "completed"


def test_audit_middleware_logs_failed_query_without_answer(tmp_path: Path) -> None:
    _, quality_logger = configure_logging(tmp_path)
    middleware = AuditMiddleware(quality_logger)
    context = SimpleNamespace(
        message=SimpleNamespace(
            name="search_company_document", arguments={"query": "Frage"}
        ),
        timestamp=datetime.now(UTC),
        fastmcp_context=None,
    )

    async def fail(_: object) -> ToolResult:
        raise TimeoutError("temporary")

    with pytest.raises(TimeoutError):
        asyncio.run(middleware.on_call_tool(context, fail))

    record = json.loads((tmp_path / "quality.jsonl").read_text())
    assert record["query"] == "Frage"
    assert record["answer"] is None
    assert record["error"] == "TimeoutError"
