from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv
from fastmcp import FastMCP
from fastmcp.server.auth import StaticTokenVerifier

from .chroma import search_company_documents

mcp = FastMCP("Company Documents Server")


@dataclass(frozen=True)
class HttpServerConfig:
    host: str
    port: int
    auth_token: str


def get_http_server_config() -> HttpServerConfig:
    """Load the local HTTP server configuration from environment variables."""
    load_dotenv()
    auth_token = os.getenv("MCP_AUTH_TOKEN")
    if not auth_token:
        raise RuntimeError("MCP_AUTH_TOKEN ist nicht gesetzt.")

    try:
        port = int(os.getenv("MCP_PORT", "8000"))
    except ValueError as exc:
        raise RuntimeError("MCP_PORT muss eine ganze Zahl sein.") from exc

    return HttpServerConfig(
        host=os.getenv("MCP_HOST", "127.0.0.1"), port=port, auth_token=auth_token
    )


@mcp.tool(annotations={"readOnlyHint": True})
def search_company_document(query: str) -> str:
    """Find the best matching internal company-document answer for a question."""
    return search_company_documents(query)


def main() -> None:
    config = get_http_server_config()
    mcp.auth = StaticTokenVerifier(
        tokens={
            config.auth_token: {
                "sub": "local-developer",
                "client_id": "local-cli",
            }
        }
    )
    mcp.run(transport="http", host=config.host, port=config.port)
