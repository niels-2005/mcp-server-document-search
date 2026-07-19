"""Application-specific middleware with redacted audit logging."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from fastmcp.server.middleware import Middleware, MiddlewareContext


class AuditMiddleware(Middleware):
    """Write one quality-review record for each document-search invocation."""

    def __init__(self, quality_logger: Any) -> None:
        self._quality_logger = quality_logger

    async def on_call_tool(self, context: MiddlewareContext, call_next: Any) -> Any:
        """Record the query and answer while preserving errors as explicit outcomes."""
        record: dict[str, object] = {
            "event": "quality_review",
            "tool": context.message.name,
            "timestamp": context.timestamp.isoformat(),
            "query": context.message.arguments.get("query"),
        }
        fastmcp_context = context.fastmcp_context
        if fastmcp_context is not None and fastmcp_context.request_context:
            record["call_id"] = fastmcp_context.request_id

        try:
            result = await call_next(context)
        except Exception as exc:
            record.update(status="failed", answer=None, error=type(exc).__name__)
            self._emit(record)
            raise

        record["status"] = "error" if result.is_error else "completed"
        record["answer"] = None if result.is_error else _extract_text(result.content)
        if result.is_error:
            record["error"] = "ToolResultError"
        record["duration_ms"] = round(
            (datetime.now(context.timestamp.tzinfo) - context.timestamp).total_seconds()
            * 1000,
            2,
        )
        self._emit(record)
        return result

    def _emit(self, record: dict[str, object]) -> None:
        self._quality_logger.info(json.dumps(record, sort_keys=True))


def _extract_text(content: list[Any]) -> str | None:
    """Extract text blocks from a FastMCP tool result for quality review."""
    text_blocks = [block.text for block in content if hasattr(block, "text")]
    return "\n".join(text_blocks) or None
