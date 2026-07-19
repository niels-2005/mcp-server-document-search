"""CLI entry point for ingesting company FAQ documents into Chroma."""

import os
from pathlib import Path

from dotenv import load_dotenv

from .cache import invalidate_cache
from .chroma import get_chroma_client, load_company_documents, sync_documents


def main() -> None:
    load_dotenv()
    documents = load_company_documents()
    summary = sync_documents(get_chroma_client(), documents)
    invalidate_cache(Path(os.getenv("MCP_CACHE_DIR", ".cache/mcp-server")))
    print(
        "Ingest abgeschlossen: "
        f"{summary.inserted} eingefügt, {summary.updated} aktualisiert, "
        f"{summary.deleted} gelöscht, {summary.unchanged} unverändert."
    )
