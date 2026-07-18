"""CLI entry point for ingesting company FAQ documents into Chroma."""

from .chroma import get_chroma_client, load_company_documents, sync_documents


def main() -> None:
    documents = load_company_documents()
    summary = sync_documents(get_chroma_client(), documents)
    print(
        "Ingest abgeschlossen: "
        f"{summary.inserted} eingefügt, {summary.updated} aktualisiert, "
        f"{summary.deleted} gelöscht, {summary.unchanged} unverändert."
    )
